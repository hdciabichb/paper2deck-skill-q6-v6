# paper-to-academic-ppt（Q6 · v6.0）

把论文 PDF 转成**能讲、能编辑、受模板约束、逐页有出处**的学术演示稿 —— 一个 WorkBuddy/Agent Skill，主体规则在 [`SKILL.md`](SKILL.md)，配套一个纯 CLI 的“几何眼”脚本。

赛题：郑州大学分站赛第二期｜06｜论文转学术 PPT（`ppt-c7b80f0d`）。

## 它解决什么

| 常见失分 | 本 Skill 的做法 |
| --- | --- |
| 按论文段落顺序粘贴，主线断裂 | Assertion-Evidence 结构：页标题写结论，正文 3–5 条要点，页底标出处 |
| 没抽论文真图、图号错位 | `extract-pdf-figures` 按 xref 去重导出真图并记录页码/尺寸；矢量图用 `get_pixmap(clip=…, dpi=200)` 精裁 |
| 母版被清光（整册退化 Blank） | 只删示范样页，保留 `slide_masters`/`slide_layouts`；`deep-inspect` 给出装饰禁区坐标 |
| 导出后文字重叠 / 越框 / 中文方块 | `render-and-see` 在真实 PDF 上做行级几何检查；中文强制注入 `<a:ea>` |

## 目录

```
SKILL.md                          # 规则正文：五条铁律 + 4 阶段工作流 + 可直接复用的 python-pptx 片段
scripts/ppt_eye.py                # 单文件 CLI：env-check / deep-inspect / extract-pdf-figures / render-and-see / diff / validate
references/RUBRIC_AND_FALLBACKS.md# 16 项交付前自检表 + 分级回退 + CLI 字段对应表
examples/minimal_example.md       # 【合成教学示例】一组输入、调用方式与示意输出
tests/test_smoke.py               # 冒烟回归测试（合成素材，无需 soffice，6 项）
SUBMISSION.md                     # 好任务 / 好作品 / 好效果
GITHUB_URL.txt                    # 本题作品的公开链接
```

## 依赖

- 必需：Python ≥ 3.9，`python-pptx`、`PyMuPDF`（`import fitz`）、`Pillow`、`lxml`
- 可选：`soffice`（LibreOffice）与 `pdftoppm`（Poppler）——只有两者都存在时才能真渲染 PDF/PNG；缺任一项时几何眼自动跳过并告警
- 可选：`pdftotext -layout`，用于快速取论文文字层
- 中文字体名**必须**用 `env-check` 实测所得（如 `Microsoft YaHei`、`SimHei`、`Noto Sans SC`），不要照抄文档里的名字

```bash
pip install python-pptx pymupdf pillow lxml
python3 -B scripts/ppt_eye.py env-check
```

## 快速开始

```bash
# 0) 环境与中文字体实测
python3 -B scripts/ppt_eye.py env-check

# 1) 摸清模板：主题色/字体、装饰禁区、版式占位符真实坐标、起始稿已有 token
python3 -B scripts/ppt_eye.py deep-inspect --pptx /input/template.pptx --starting /input/start.pptx

# 2) 抽论文真图
python3 -B scripts/ppt_eye.py extract-pdf-figures --pdf /input/paper.pdf --out-dir /app/work/extracted_figs

# 3) 按 SKILL.md 的片段成稿后，回测
python3 -B scripts/ppt_eye.py render-and-see --pptx /app/output/deck.pptx --out-dir /app/work/previews --template /input/template.pptx

# 4) 契约校验（缺 output_contract 字段即报出）
python3 -B scripts/ppt_eye.py validate --result /app/output/result.json --case /input/case.json --output-dir /app/output
```

## CLI 速查

| 子命令 | 主要参数 | 输出 |
| --- | --- | --- |
| `env-check` | — | `tool_version`、库版本、CLI 工具可用性、实测中文字体清单 |
| `deep-inspect` | `--pptx`，可选 `--starting` | `theme`、`keep_out_zones`、`layouts[]`（占位符英寸坐标）、`template_existing_slides`、`starting_deck_inventory` |
| `extract-pdf-figures` | `--pdf`、`--out-dir`，可选 `--min-px`（默认 80）、`--vec-page-dpi`（默认 150，0 关闭） | 每条 `{file,page,width_px,height_px,aspect_ratio,kind}`；`kind` 区分 `embedded_bitmap` 与 `page_render_fallback`，兜底页另记 `vector_fallback_pages[]` |
| `render-and-see` | `--pptx`、`--out-dir`，可选 `--template`、`--starting`、`--pdf`、`--dpi` | `status`（`ok`/`partial`）、`master_inheritance_ratio`、`unused_placeholders`、`max_aspect_distortion_pct`、`ea_font_ok`、`content_slides`、`notes_coverage`、`notes_missing_slides`、`title_vertical_drift_in`、`missing_source_tokens`、`pdf_geometry_eye`、`warnings[]`、`issues`、`passed` |
| `diff` | `--before`、`--after` | 两版 PPTX 的页清单与关键 token 对比 |
| `validate` | `--result`、`--case`，可选 `--output-dir` | `missing_contract_keys`、`previews`、`issues`、`status`、`valid`；给了 `--output-dir` 还会查成稿与 PDF/PNG 预览是否真实存在 |

所有子命令都是**非阻塞**语义：发现问题写进 `issues`/`warnings` 并返回 0，方便 Agent 继续迭代而不是中断会话。

注意 `passed=true` 只表示 `issues` 为空，**不代表已完成真实渲染**——后者看 `status` 是否为 `ok`、`pdf_geometry_eye` 是否非 `null`。

## 自测

```bash
python3 -B -m unittest discover -s tests -v
```

6 项，全部用合成素材（`python-pptx` 造模板、`PyMuPDF` 造含位图页与纯矢量页的 PDF），**不需要 soffice、不需要平台案例**，覆盖：环境探测、模板探查、抽图与矢量兜底、缺备注判 fail、补齐备注后通过、契约字段与输出目录校验。

## 模板要求

- 真实 `SlideMaster`/`SlideLayout`（可编辑模板），带主题色、页脚与页码域；不要用图片化的“假模板”。
- 16:9 与 4:3 均可，脚本按实际 `slide_width/height` 计算，不做写死。
- 校徽/页眉/版权等母版非占位符装饰区会被收进 `keep_out_zones`，正文不得压盖。
- 若提供起始稿（Mode B），原有数字与要点必须保留（`missing_source_tokens == []`），不得清空重做。

## 适用与不适用

- 适用：有真实论文 PDF + 真实模板/起始稿，需要在固定页数、固定时长内交付可播可编辑的汇报稿。
- 不适用：论文精读结论生成、科研图形设计美化、学术写作润色；没有论文原文而要求“编一版结果”的场景一律拒绝。
- 无渲染器（缺 `soffice`/`pdftoppm`）时只能完成结构核验，必须把限制写进 `uncertainty[]` 并置 `status="partial"`。

## 已知限制

- `render-and-see` 的几何眼依赖 `soffice` + `pdftoppm`；缺失时 `pdf_geometry_eye=null`、`rendered_now=false`，仅结构层结论有效。
- 字体替换风险无法在无渲染器环境中测出：即使 `ea_font_ok=true`，换机仍可能因缺字体走替代字形，需在目标机复核。
- 矢量图不会被自动定位裁剪：`--vec-page-dpi` 只把「无位图 XObject 的页」整页栅格化成兜底图（`kind="page_render_fallback"`），真正的图形裁剪仍要按图注坐标 `get_pixmap(clip=rect, dpi=200)` 精裁。
- 增益（相对基础 Agent 的耗时/质量提升）尚未测量，不宣称乘数。

## 维护

- 版本：`6.0.0`（见 `SKILL.md` YAML frontmatter 的 `version`）。
- 改动请同步四处：`SKILL.md` 规则、`scripts/ppt_eye.py` 输出字段、`references/RUBRIC_AND_FALLBACKS.md` 自检项、`tests/test_smoke.py` 断言，否则文档、自检表与实现会互相脱节。
- 新增 CLI 子命令时保持「输出 JSON + 非阻塞返回 0」的约定，便于 Agent 直接消费。

## 许可与来源

本 Skill 为本次赛题原创实现，未内置第三方代码；依赖库各自的许可证以其项目为准。
