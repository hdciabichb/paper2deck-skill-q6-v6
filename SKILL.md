---
name: paper-to-academic-ppt
description: >
  中文高密度自包含“论文转学术 PPT”Skill（v6.0）。把连续论文正文重构为面向指定听众、时长、
  页数约束的 Assertion-Evidence 结论式可讲幻灯片；严格区分前人工作与本文贡献、示意图与
  实测结果；通过纯 CLI ppt_eye.py 实现真实论文 PDF 抽图（extract-pdf-figures）、母版
  theme1.xml 与装饰禁区 keep_out_zones 深度探查（deep-inspect）、真实渲染 PDF 行级碰撞/
  溢出核验（render-and-see），同时内联原生 python-pptx 安全清样页、等比插图、<a:ea>
  中文字体注入、空占位符清理与互补演讲备注生成规范。
version: 6.0.0
tags: [academic-ppt, paper-to-slides, assertion-evidence, python-pptx, pymupdf, geometry-eye]
---

# 论文转学术 PPT（v6.0）— 叙事重构 + 真抽图 + 母版与 PDF 几何眼

本 Skill 面向 `From Research Paper to Academic Presentation` 赛题。核心直击“段落堆砌毁主线、未抽论文真图、丢母版或被起始稿清光、导出后文字重叠与中文方块”四大扣分项，把**中文高密度清晰执行规则**与**秒级纯 CLI `ppt_eye.py`（真抽图 + 主题/禁区探查 + 真 PDF 行级几何眼）**融为一体，不增加多余自定义 `import` 负担。

> 容器挂载路径：`/skills/weekly-skill`
> - 统一秒级纯 CLI 抽图、探查与几何视觉眼（可选非阻塞 `exit 0`）：`/skills/weekly-skill/scripts/ppt_eye.py`
> - 精简自检与回退参考（按需查阅）：[`references/RUBRIC_AND_FALLBACKS.md`](references/RUBRIC_AND_FALLBACKS.md)

---

## 一、论文转 PPT 五大铁律

1. **严守论文事实边界与约束（Zero Fabrication）**：
   - 先读 `/input/case.json`（只取 `case_id` 和 `output_contract`）与 `/input/task.md`（锁定受众定位、汇报分钟数、固定总页数、模板/起始稿要求）；
   - 用 `pdftotext -layout` 与 `ppt_eye.py extract-pdf-figures` 从原论文 PDF 提取文字、表格与真实高分原图（若是矢量图，用 `pymupdf` `page.get_pixmap(clip=rect, dpi=200)` 按图注坐标裁剪高清 PNG）。**严禁把前人基线当本文贡献、把原理示意图当实测实验结果，绝不抄错或四舍五入改写数字与图号！**
2. **智能双模式判别 + 真实母版继承（绝不退化 `Blank` 或误删起始稿）**：
   - 动手建页前必先运行 `ppt_eye.py deep-inspect --pptx /input/<template.pptx> [--starting /input/<start.pptx>]`，读取 `theme.colors`、`keep_out_zones[]`（校徽/页眉/版权禁区，严禁正文压盖！）与全部 `slide_layouts` 占位符真实坐标；
   - **Mode A（论文+模板）**：仅调用下方 XML 安全片段清除模板自带示范样页，100% 保留 `slide_masters` 与 `slide_layouts`；
   - **Mode B（存在起始稿）**：**绝不清空起始稿！** 保留原有全部数字（`missing_source_tokens == []`）、图表与要点，完成母版对齐或结构增强并记录 `change_records[]`。
3. **Assertion-Evidence 叙事重构（严禁整段粘贴论文）**：
   - 逻辑弧线：`封面` → `研究痛点/空白` → `核心方法（配原文机制图/流程图）` → `核心定量结果（每页 1 条结论式主线 + 原文抽图或原生对比表）` → `消融对照` → `局限性与结论`。
   - **结论式页标题**（如 `"Catalyst B Raises Conversion by 24.3% vs. SOTA"`），正文每框 `3–5` 条精炼要点（`14–16pt`），页底统一标注出处（如 `Source: Sec. 3.2, Fig. 2B (p. 5)`）。
4. **物理级兼容兜底：清零空框 + 等比缩图 + `<a:ea>` 中文字体 + 互补讲稿**：
   - 保存前删除本页未用的“Click to add...”空占位符（`unused_placeholders == 0`）；
   - 插图按原像素等比缩放居中（畸变 `< 0.5%`）；中文字符必须注入容器实测安装的 `<a:ea typeface="..."/>`；
   - **每页内容页必写互补 `speaker_notes`**（讲清过渡、时间分配与追问论据，**严禁直接复制幻灯片正文**）。
5. **Render → PDF 行级几何眼 → 修清缺陷 → Re-Render 闭环**：
   - 必须通过 `ppt_eye.py render-and-see` 在 `soffice` 真实导出的 PDF 上检查并清零 **`pdf_text_overlaps`、`pdf_boundary_overflows`、`pdf_keepout_collisions`、`unused_placeholders`、`missing_source_tokens`**；缺 `soffice` 或商用字体时如实记入 `uncertainty[]` 置 `status="partial"`，绝不伪造 PDF/PNG。

---

## 二、4 阶段快速工作流（预算 64 req / 900s）

- **Phase 1（Req 1–8）— 探环境、深查模板与禁区、抽取论文真图**：
  ```bash
  python3 -B /skills/weekly-skill/scripts/ppt_eye.py env-check
  python3 -B /skills/weekly-skill/scripts/ppt_eye.py deep-inspect --pptx /input/<template.pptx> [--starting /input/<start.pptx>]
  python3 -B /skills/weekly-skill/scripts/ppt_eye.py extract-pdf-figures --pdf /input/<paper.pdf> --out-dir /app/work/extracted_figs [--vec-page-dpi 150]
  ```
  `--vec-page-dpi`（默认 150）会对**没有位图 XObject 的页面**整页栅格化兜底，输出名形如 `page3_full_150dpi.png`，条目 `kind="page_render_fallback"`、页码记入 `vector_fallback_pages[]`；矢量图仍应据图注坐标 `get_pixmap(clip=rect, dpi=200)` 精裁，兜底图只用于定位与裁剪起点。
- **Phase 2（Req 9–24）— 写出原生 `python-pptx` 成稿与初版 `result.json`，首轮渲染扫雷**：
  ```bash
  python3 -B /skills/weekly-skill/scripts/ppt_eye.py render-and-see --pptx /app/output/<deck>.pptx --out-dir /app/work/previews --template /input/<template.pptx> [--starting /input/<start.pptx>]
  ```
- **Phase 3（Req 25–44）— 按行级坐标报告定向微调字号/框高/图区并重渲染**，确认零碰撞零越界、全册标题高度齐整且无中文方框。
- **Phase 4（Req 45+）— 完善页级 `slide_evidence_mapping[]` 与非阻塞终检**：
  ```bash
  python3 -B /skills/weekly-skill/scripts/ppt_eye.py validate --result /app/output/result.json --case /input/case.json --output-dir /app/output
  ```

### 2.1 `render-and-see` 结果怎么看

| 字段 | 通过口径 |
| --- | --- |
| `status` | `ok` 表示真实渲染出 PDF 且几何眼已执行；`partial` 表示缺 `soffice`/`pdftoppm` 或渲染失败，此时**只能报结构层结论**，并在 `uncertainty[]` 注明 |
| `notes_coverage` / `notes_missing_slides` | 以**内容页（第 2 页起）**为分母；缺备注的页码直接进 `issues`，`passed=false` |
| `ea_font_ok` | 含中文字符的 run 全都带 `<a:ea>` |
| `master_inheritance_ratio` | 非 `Blank` 版式页占比，应为 1.0 |
| `pdf_geometry_eye` | `null` = 未执行（不是“通过”）；非 `null` 时看三张空列表 |
| `passed` | 仅代表**没有 `issues`**；`status=partial` 也可能是 `passed=true`，不要把两者混为一谈 |

自测（合成素材，不依赖平台案例与 `soffice`）：

```bash
python3 -B -m unittest discover -s tests -v   # 6 项：env-check / deep-inspect / 抽图含矢量兜底 / 备注缺失判 fail / 全通过 / 契约与输出目录校验
```

---

## 三、开箱即用原生 `python-pptx` 核心片段（直接拷贝，零多余导入）

```python
from PIL import Image
from pptx.util import Pt
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from xml.sax.saxutils import escape as xml_escape

def clear_sample_slides(prs):
    sldIdLst = prs.slides._sldIdLst
    for i in range(len(sldIdLst) - 1, -1, -1):
        prs.part.drop_rel(sldIdLst[i].rId)
        del sldIdLst[i]

def remove_empty_placeholders(slide):
    for ph in list(slide.placeholders):
        if ph.has_text_frame and not ph.text_frame.text.strip():
            ph._element.getparent().remove(ph._element)

def write_box(shape, lines, max_pt=16, min_pt=11.5, cjk_font="Noto Sans CJK SC", bold=False):
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    box_h, box_w = max(24.0, (shape.height or 914400) / 12700.0), max(60.0, (shape.width or 914400) / 12700.0)
    pt = float(max_pt)
    while pt > min_pt:
        cpl = max(12.0, box_w / (pt * 0.65))
        if (sum(max(1.0, len(s) / cpl) for s in lines) + 0.4 * max(0, len(lines) - 1)) * pt * 1.32 <= box_h * 0.90:
            break
        pt -= 1.0
    safe_f = xml_escape(cjk_font, {'"': "&quot;", "'": "&apos;"})
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(4)
        r = p.add_run()
        r.text, r.font.size, r.font.bold, r.font.name = line, Pt(pt), bold, cjk_font
        rPr = r._r.get_or_add_rPr()
        for old in rPr.findall(qn("a:ea")):
            rPr.remove(old)
        rPr.append(parse_xml(f'<a:ea xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" typeface="{safe_f}"/>'))

def fit_picture(slide, img_path, left, top, box_w, box_h):
    with Image.open(img_path) as im:
        pw, ph = im.size
    ratio = pw / max(1, ph)
    w, h = box_w, int(box_w / ratio)
    if h > box_h:
        h, w = box_h, int(box_h * ratio)
    return slide.shapes.add_picture(str(img_path), int(left + (box_w - w) / 2), int(top + (box_h - h) / 2), width=w, height=h)
```
