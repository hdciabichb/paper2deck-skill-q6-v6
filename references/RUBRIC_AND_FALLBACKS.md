# 论文转学术 PPT 自检矩阵与回退指南（Skill 06 v6.0）

## 一、16 项交付前自检表（对应 `Original16rubric`）
1. 论文重构为 Assertion-Evidence 主线（绝非原文整段搬运）。
2. 严格遵循 `/input/task.md` 听众定位、时长分钟数与固定总页数。
3. 明确区分前人工作 vs. 本文贡献，示意图 vs. 定量实验图。
4. 通过 `extract-pdf-figures` 或 200 DPI 裁剪获取论文真图（零假占位框）。
5. 真实继承 `SlideMaster`/`SlideLayout`（绝不整册退化 `Blank`）。
6. 彻底清除本页未用的空占位符（`unused_placeholders == 0`）。
7. 严守母版非占位符装饰保护区（`pdf_keepout_collisions == []`）。
8. `PyMuPDF` 核查真渲染 PDF 零字块重叠（`pdf_text_overlaps == []`）。
9. 真渲染 PDF 零四边越界（`pdf_boundary_overflows == []`）且 PNG 非空白。
10. 含中文字符必注实装 `<a:ea>` 东亚字体 XML（`ea_font_ok == True`）。
11. 图片严格等比缩放（`max_aspect_distortion_pct < 0.5%`）。
12. 数值、单位与图号与源论文一致（Mode B `missing_source_tokens == []`）。
13. 跨页标题坐标（`title_vertical_drift_in <= 0.35`）、出处注脚、页码整册一致。
14. 全内容页配写互补非复读演讲备注（`notes_coverage == 1.0`）。
15. `/app/output/result.json` 填全 `case_id`、`output_contract`、`slide_evidence_mapping[]` 与 `fidelity_report`。
16. 缺图或无 `soffice` 时如实记入 `uncertainty[]` 并置 `status="partial"`。

## 二、合成教学示例与分级回退（【合成教学示例】，切勿带入正式病例）
- **端到端流程**：`deep-inspect` 16:9 `/input/tpl.pptx` 与主题色 → `extract-pdf-figures` 提取 3 张论文图 → 用 Cover(`0`)、Title+Content(`1`)、Two-Content(`3`) 与 Title-Only(`5`) 建 6 页 8 分钟汇报 → `render-and-see` 确认零重叠/溢框/空框后输出 `result.json`。
- **回退原则**：原论文为矢量图（无位图 XObject）时用 `pymupdf` `page.get_pixmap(clip=rect, dpi=200)` 精裁；无 `soffice` 时完成静态结构核验并置 `status="partial"`。
