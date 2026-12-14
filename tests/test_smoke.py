#!/usr/bin/env python3
"""ppt_eye.py 冒烟回归测试（合成素材，不依赖平台案例、不依赖 soffice）。

用法：
    python3 -B -m unittest discover -s tests -v
    # 或在任意目录：
    python3 -B tests/test_smoke.py

覆盖：
1. env-check 输出结构、tool_version、中文字体探测
2. deep-inspect 读出主题色/版式/占位符/既有样页
3. extract-pdf-figures 导出位图；矢量页按 --vec-page-dpi 落整页兜底图
4. render-and-see：无备注页判 fail；补齐备注后 notes_coverage=1.0；无渲染器时 status=partial 且不伪报几何眼
5. validate：契约字段齐全 + 输出目录缺成稿/预览时判 invalid
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "scripts" / "ppt_eye.py"


def run(*args: str) -> dict:
    proc = subprocess.run(
        [sys.executable, "-B", str(CLI), *args],
        capture_output=True, text=True, encoding="utf-8",
    )
    if proc.returncode != 0:
        raise AssertionError(f"CLI 非零退出 {proc.returncode}: {proc.stderr[:800]}")
    return json.loads(proc.stdout)


def build_fixtures(tmp: Path) -> tuple[Path, Path]:
    """生成合成素材：带占位符的 16:9 模板 + 含位图页与矢量页的 PDF。"""
    from PIL import Image, ImageDraw
    from pptx import Presentation
    from pptx.util import Inches

    img_path = tmp / "fig1.png"
    img = Image.new("RGB", (400, 300), "white")
    draw = ImageDraw.Draw(img)
    draw.rectangle([20, 20, 380, 280], outline="blue", width=4)
    img.save(img_path)

    tpl = tmp / "tpl.pptx"
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    s1 = prs.slides.add_slide(prs.slide_layouts[0])
    s1.shapes.title.text = "Synthetic Deck"
    s1.placeholders[1].text = "Synthetic subtitle"  # 副标题占位符必须填，否则会被计为空占位符
    s2 = prs.slides.add_slide(prs.slide_layouts[1])
    s2.shapes.title.text = "Synthetic content page"
    s2.placeholders[1].text = "point A"
    prs.save(tpl)

    pdf_path = tmp / "paper.pdf"
    import fitz

    doc = fitz.open()
    p1 = doc.new_page()
    p1.insert_image(fitz.Rect(50, 50, 350, 300), filename=str(img_path))
    p2 = doc.new_page()  # 纯矢量页，无位图 XObject
    p2.draw_rect(fitz.Rect(60, 60, 520, 420), color=(1, 0, 0), width=3)
    p2.insert_text((70, 90), "vector figure", fontsize=14)
    doc.save(str(pdf_path))
    doc.close()
    return tpl, pdf_path


class PptEyeSmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmpdir = tempfile.TemporaryDirectory()
        cls.tmp = Path(cls._tmpdir.name)
        cls.tpl, cls.pdf = build_fixtures(cls.tmp)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmpdir.cleanup()

    def test_env_check(self) -> None:
        out = run("env-check")
        self.assertEqual(out["command"], "env-check")
        self.assertTrue(out["tool_version"].startswith("6."))
        self.assertIn("pptx", out["python_libs"])
        self.assertTrue(out["python_libs"]["pptx"]["available"], "python-pptx 是硬依赖")
        self.assertIsInstance(out["cjk_fonts"], list)
        self.assertIn("cli_tools", out)

    def test_deep_inspect(self) -> None:
        out = run("deep-inspect", "--pptx", str(self.tpl))
        self.assertEqual(out["command"], "deep-inspect")
        self.assertAlmostEqual(out["slide_width_in"], 13.333, places=2)
        self.assertIn("colors", out["theme"])
        self.assertGreaterEqual(len(out["layouts"]), 2)
        self.assertEqual(out["template_existing_slides"]["slide_count"], 2)
        self.assertIn("keep_out_zones", out)

    def test_extract_pdf_figures_with_vector_fallback(self) -> None:
        out_dir = self.tmp / "figs"
        out = run("extract-pdf-figures", "--pdf", str(self.pdf), "--out-dir", str(out_dir), "--vec-page-dpi", "100")
        self.assertEqual(out["command"], "extract-pdf-figures")
        kinds = {f["kind"] for f in out["figures"]}
        self.assertIn("embedded_bitmap", kinds)
        self.assertIn("page_render_fallback", kinds, "纯矢量页应走整页栅格化兜底")
        self.assertEqual(out["vector_fallback_pages"], [2])
        for f in out["figures"]:
            self.assertTrue(Path(f["file"]).is_file())

    def test_render_and_see_flags_missing_notes(self) -> None:
        out = run("render-and-see", "--pptx", str(self.tpl), "--out-dir", str(self.tmp / "p0"), "--template", str(self.tpl))
        self.assertEqual(out["command"], "render-and-see")
        self.assertEqual(out["content_slides"], 1)
        self.assertEqual(out["notes_coverage"], 0.0)
        self.assertEqual(out["notes_missing_slides"], [2])
        self.assertFalse(out["passed"], "内容页缺备注必须判 fail")
        self.assertTrue(any("content_slides_missing_speaker_notes" in i for i in out["issues"]))
        self.assertEqual(out["status"], "partial")
        self.assertIsNone(out["pdf_geometry_eye"], "无渲染器时不得伪造几何眼结果")

    def test_render_and_see_passes_with_notes_and_ea_font(self) -> None:
        from pptx import Presentation
        from pptx.util import Inches, Pt
        from pptx.oxml import parse_xml

        deck = self.tmp / "deck.pptx"
        prs = Presentation(str(self.tpl))
        for sl in list(prs.slides)[1:]:
            box = sl.shapes.add_textbox(Inches(0.8), Inches(4.6), Inches(6), Inches(1))
            run_ = box.text_frame.paragraphs[0].add_run()
            run_.text, run_.font.size, run_.font.name = "转化率提高 24.3%（Fig. 2B）", Pt(14), "Microsoft YaHei"
            run_._r.get_or_add_rPr().append(parse_xml(
                '<a:ea xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" typeface="Microsoft YaHei"/>'
            ))
            sl.notes_slide.notes_text_frame.text = "过渡：先给结论，再指回 Fig. 2B 的误差棒。"
        prs.save(deck)

        out = run("render-and-see", "--pptx", str(deck), "--out-dir", str(self.tmp / "p1"), "--template", str(self.tpl))
        self.assertEqual(out["notes_coverage"], 1.0)
        self.assertEqual(out["notes_missing_slides"], [])
        self.assertTrue(out["ea_font_ok"])
        self.assertEqual(out["unused_placeholders"], 0)
        self.assertTrue(out["passed"], out["issues"])

    def test_validate_contract_and_outputs(self) -> None:
        case = self.tmp / "case.json"
        case.write_text(json.dumps({"case_id": "demo-1", "output_contract": {"required_fields": ["case_id", "slides", "status"]}}), encoding="utf-8")
        bad = self.tmp / "out_bad"
        bad.mkdir(exist_ok=True)
        res_bad = bad / "result.json"
        res_bad.write_text(json.dumps({"case_id": "demo-1", "slides": []}), encoding="utf-8")
        out = run("validate", "--result", str(res_bad), "--case", str(case), "--output-dir", str(bad))
        self.assertFalse(out["valid"])
        self.assertIn("status", out["missing_contract_keys"])
        self.assertIn("no_editable_deck_in_output_dir", out["issues"])
        self.assertIn("no_rendered_preview_pdf_or_png_in_output_dir", out["issues"])

        good = self.tmp / "out_good"
        good.mkdir(exist_ok=True)
        res_good = good / "result.json"
        res_good.write_text(json.dumps({"case_id": "demo-1", "slides": [], "status": "complete"}), encoding="utf-8")
        (good / "deck.pptx").write_bytes(self.tpl.read_bytes())
        (good / "deck.pdf").write_bytes(b"%PDF-1.4 synthetic preview")
        out_ok = run("validate", "--result", str(res_good), "--case", str(case), "--output-dir", str(good))
        self.assertTrue(out_ok["valid"], out_ok["issues"])
        self.assertEqual(out_ok["status"], "ok")
        self.assertEqual(sorted(out_ok["previews"]), ["deck.pdf"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
