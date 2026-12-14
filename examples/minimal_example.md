# 【合成教学示例】最小调用示例

> 本文件是**合成示例**，用于说明「输入长什么样、怎么调用、输出长什么样」。
> 其中的论文、数字、图号均为虚构占位，**不是平台固定案例的运行结果**，也不能当作科学结论使用。

## 一、示例输入

假设某固定案例提供（路径为评测容器约定路径，本机复现时替换为实际路径）：

| 输入 | 内容 |
| --- | --- |
| `/input/case.json` | `{"case_id": "demo-0001", "output_contract": {"required_fields": ["case_id","slides","slide_evidence_mapping","fidelity_report","status","uncertainty"]}}` |
| `/input/task.md` | 受众：本领域研究生；时长：8 分钟；页数：6 页；模板：`/input/template.pptx`（16:9，有校徽禁区）；起始稿：无 |
| `/input/paper.pdf` | 双栏论文，含 Fig. 1（机制示意）、Fig. 2B（柱状图 + 误差棒）、Table 2（消融） |

## 二、调用

```bash
python3 -B scripts/ppt_eye.py env-check

python3 -B scripts/ppt_eye.py deep-inspect --pptx /input/template.pptx

python3 -B scripts/ppt_eye.py extract-pdf-figures \
    --pdf /input/paper.pdf --out-dir /app/work/extracted_figs

# 按 SKILL.md 第三节片段成稿 6 页后
python3 -B scripts/ppt_eye.py render-and-see \
    --pptx /app/output/deck.pptx --out-dir /app/work/previews \
    --template /input/template.pptx

python3 -B scripts/ppt_eye.py validate \
    --result /app/output/result.json --case /input/case.json --output-dir /app/output
```

## 三、示意输出（节选，字段名与真实输出一致，数值为示意）

`deep-inspect`：

```json
{
  "command": "deep-inspect",
  "slide_width_in": 13.333, "slide_height_in": 7.5,
  "theme": {"colors": {"accent1": "1F4E79", "dk1": "000000"}, "fonts": {"major": "Arial", "minor": "Arial"}},
  "keep_out_zones": [{"shape": "Picture 3", "left_in": 11.6, "top_in": 0.25, "width_in": 1.2, "height_in": 1.0, "reason": "logo"}],
  "layouts": [{"layout_idx": 1, "name": "Title and Content", "placeholders": [{"idx": 0, "type": "TITLE (13)", "left_in": 0.9, "top_in": 0.4, "width_in": 11.5, "height_in": 1.1}]}]
}
```

`extract-pdf-figures`：

```json
{"command": "extract-pdf-figures", "count": 2, "vector_fallback_pages": [3],
 "figures": [
   {"file": "/app/work/extracted_figs/page2_fig0_1600x900.png", "page": 2, "width_px": 1600, "height_px": 900, "aspect_ratio": 1.7778, "kind": "embedded_bitmap"},
   {"file": "/app/work/extracted_figs/page3_full_150dpi.png", "page": 3, "width_px": 1654, "height_px": 2339, "aspect_ratio": 0.7071, "kind": "page_render_fallback"}
 ]}
```

第 3 页的机制图是矢量对象，`extract-pdf-figures` 抓不到位图，于是按 `--vec-page-dpi` 整页兜底；成稿时再按图注坐标 `get_pixmap(clip=rect, dpi=200)` 精裁（见 `SKILL.md` 铁律 1）。

`render-and-see`（按页 1 结论式标题：*“Catalyst B raises conversion by 24.3% vs. SOTA”*）：

```json
{
  "command": "render-and-see", "tool_version": "6.0.0", "status": "ok",
  "slide_count": 6, "rendered_now": true, "master_inheritance_ratio": 1.0,
  "unused_placeholders": 0, "max_aspect_distortion_pct": 0.0,
  "ea_font_ok": true, "content_slides": 5,
  "notes_coverage": 1.0, "notes_missing_slides": [],
  "title_vertical_drift_in": 0.0, "missing_source_tokens": [],
  "pdf_geometry_eye": {"pdf_text_overlaps": [], "pdf_boundary_overflows": [], "pdf_keepout_collisions": [], "inspected": true, "page_count_matches_pptx": true},
  "warnings": [], "issues": [], "passed": true
}
```

`validate`：

```json
{"command": "validate", "tool_version": "6.0.0", "status": "ok",
 "missing_contract_keys": [], "previews": ["preview/deck.pdf", "preview/slide-1.png"], "warnings": [], "issues": [], "valid": true}
```

## 四、从示例到成稿的对应关系

| 页 | 结论式标题（示意） | 证据出处 | 来源类型 |
| --- | --- | --- | --- |
| 1 | 封面 | 论文标题/作者 | 原文标识 |
| 2 | 现有方法在高负载下失活，缺口在稳定性 | Sec. 1, p. 1 | 作者陈述 |
| 3 | 本文用两步预处理稳定活性中心 | Fig. 1 | **示意图，非实测** |
| 4 | Catalyst B 转化率比 SOTA 高 24.3% | Fig. 2B (p. 5)，误差棒 n=3 | **实测数据** |
| 5 | 去掉预处理模块后活性下降 11.2% | Table 2 | **实测数据** |
| 6 | 局限：仅 80 ℃ 以下验证 | Sec. 4.3 | 作者自述 |

注意：第 3 页若被写成“实验证明”，即属把示意图当实测数据，是本题明确列出的失败模式。
