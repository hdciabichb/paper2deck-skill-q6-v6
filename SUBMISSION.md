# SUBMISSION — 06｜论文转学术 PPT（`ppt-c7b80f0d`）

本文件按赛题第 6.1 条要求，说明「好任务 / 好作品 / 好效果」三部分。递交物为**可被 Agent 实际加载的 Skill**（`SKILL.md` + 一个纯 CLI 脚本 + 一份自检参考），不是预制案例答案；本包内无 PDF/DOCX/PPTX 等二进制成品。

## 一、好任务

论文到学术汇报之间有一段落差：论文按“方法—结果—讨论”平铺，汇报必须按“问题—做法—证据—结论”重排，并且每一页都要能被追问回原文的图、表、章节。

真正消耗时间、也最容易失分的四件事是：

1. **主线断裂**——把正文段落按顺序粘成幻灯片，页标题是“Results”而不是一条可讲的结论；
2. **证据脱钩**——引用了论文里不存在的图号，或把原理示意图当成实测数据，把前人基线写成本文贡献；
3. **母版被清光**——为省事整册退回 `Blank` 版式，校徽、页眉、版权区、页码全丢，甚至正文压盖装饰区；
4. **交付后崩版**——导出 PDF 才发现的文字重叠、越框、标题逐页漂移，以及无 `<a:ea>` 东亚字体导致的“中文方块”。

这四件事都不是“审美问题”，而是可被逐页核验的事实问题，因此值得做一个**把约束前移**的 Skill：在动手建页之前先把模板、禁区、论文真图、来源 token 探清楚，建完立刻回测。

## 二、好作品

`paper-to-academic-ppt` v6.0 用「一份规则正文 + 一个纯 CLI 工具 + 一份自检矩阵」把上面的链路固化下来。

| 资产 | 作用 |
| --- | --- |
| `SKILL.md` | 五条铁律 + 4 阶段工作流（预算 64 请求 / 900 秒）+「`render-and-see` 结果怎么看」字段口径表 + 可直接复制的 `python-pptx` 片段（安全清样页、空占位符清理、按框自适应字号、`<a:ea>` 中文字体注入、等比插图） |
| `scripts/ppt_eye.py` | 单文件纯 CLI（v6.0.0），六个子命令：`env-check` / `deep-inspect` / `extract-pdf-figures` / `render-and-see` / `diff` / `validate`，只依赖 `python-pptx`、`PyMuPDF`、`Pillow`、`lxml`，可选 `soffice` + `pdftoppm` |
| `references/RUBRIC_AND_FALLBACKS.md` | 16 项交付前自检表 + 矢量图/无渲染器两类分级回退 + 「CLI 字段 ↔ 自检项」对应表 |
| `tests/test_smoke.py` | 6 项冒烟回归测试，全部用合成素材，不需要 `soffice`、不需要平台案例，可在容器内直接跑 |

**关键流程**

1. **探环境**：`env-check` 一次报出可用库、CLI 工具、容器内实测中文字体名（字体名必须来自实测，不能猜）。
2. **查模板**：`deep-inspect` 读出 `theme1.xml` 主题色与字体、`keep_out_zones`（母版非占位符装饰区坐标）、全部版式占位符真实英寸坐标，以及起始稿已有哪些数字 token。
3. **抽真图**：`extract-pdf-figures` 按 xref 去重导出论文位图并记录页码/像素/长宽比；对**没有位图 XObject 的页**按 `--vec-page-dpi`（默认 150）整页栅格化兜底，条目 `kind="page_render_fallback"`、页码记入 `vector_fallback_pages[]`——避免“页面上有图但脚本说 0 张”的误判；矢量图仍按 SKILL.md 用 `page.get_pixmap(clip=..., dpi=200)` 精裁。
4. **成稿**：Assertion-Evidence 结构，页标题写结论，正文 3–5 条要点，页底标出处，内容页配互补备注（不复读页面）。
5. **回测**：`render-and-see` 在真实导出的 PDF 上做行级几何检查（重叠、四边越界、装饰区碰撞）并统计空占位符、图片畸变、`ea_font_ok`、`notes_coverage`、标题纵向漂移、起始稿 token 保留率；有问题改完重渲染。
6. **收口**：`validate` 对齐 `case.json` 的 `output_contract`，缺字段即报出，避免 `result.json` 结构不合契约。

**输入 / 输出**

- 输入：`/input/case.json`（取 `case_id`、`output_contract`）、`/input/task.md`（听众、时长、页数、模板/起始稿要求）、论文 PDF、模板或起始稿 PPTX。
- 输出：`/app/output` 下的可编辑 PPTX + 真实渲染的 PDF/PNG 预览 + `result.json`（保留原契约全字段、逐页证据映射、`uncertainty[]`）。

**适用条件与边界**

- 适用于有真实论文 PDF 且模板/起始稿为真实 `SlideMaster`/`SlideLayout` 的场合。
- 不承担论文精读结论生成、科研绘图美化、学术写作润色。
- 无 `soffice`/`pdftoppm` 时只能完成结构核验，此时必须把限制写进 `uncertainty[]` 并置 `status="partial"`，不得声称已渲染。

## 三、好效果

**必须说明的边界：本版本尚未取得平台正式测评（Harbor）结果，也没有基础 Agent 的同案例对照 `result.json`，因此不给出任何“提升 X 倍 / 省 Y 分钟”的乘数。** 下面只列本机真实执行过的自测，输入均为合成素材，仅用于证明链路可跑，**不是固定案例的运行结果**。

| 自测项 | 真实输出（本机 Windows，Python 3.13.14，CLI v6.0.0） |
| --- | --- |
| `env-check` | `tool_version=6.0.0`；`pptx 1.0.2`、`pymupdf 1.24.14`、`PIL 13.0.0`、`lxml 6.2.1` 可用；`soffice/pdftoppm/pdftotext` 未安装；实测中文字体含 `SimHei`、`Microsoft YaHei`、`Noto Sans SC` |
| `deep-inspect` | 16:9 起始稿：`13.333 × 7.5 in`，读出 `theme.colors`/`theme.fonts`、11 个 `slide_layouts` 及其占位符坐标、2 页既有样页清单 |
| `extract-pdf-figures` | 合成 PDF：第 1 页位图 → `page1_fig0_400x300.png`（`kind=embedded_bitmap`，长宽比 1.3333）；第 2 页纯矢量 → 走兜底 `page2_full_100dpi.png`（`kind=page_render_fallback`），`vector_fallback_pages=[2]` |
| `render-and-see`（结构层） | 2 页成稿：`status=partial`、`master_inheritance_ratio=1.0`、`unused_placeholders=0`、`max_aspect_distortion_pct=0.0`、`ea_font_ok=true`、`content_slides=1`、`notes_coverage=1.0`、`notes_missing_slides=[]`、`title_vertical_drift_in=0.0`、`missing_source_tokens=[]`、`pdf_geometry_eye=null` —— 几何眼因缺渲染器未执行，如实留空而不是伪造通过 |
| `render-and-see`（缺备注） | 同一稿删掉备注后：`notes_coverage=0.0`、`notes_missing_slides=[2]`、`issues=["content_slides_missing_speaker_notes: [2]"]`、`passed=false` —— 不再出现“备注缺失却判通过” |
| `validate` | 契约缺 `status` 且输出目录无 PPTX/预览 → `valid=false`、`status=invalid`，同时报 `missing_output_contract_keys`、`no_editable_deck_in_output_dir`、`no_rendered_preview_pdf_or_png_in_output_dir`；补齐后 `valid=true`、`status=ok`、`previews=["deck.pdf"]` |
| `tests/test_smoke.py` | `python3 -B -m unittest discover -s tests -v` → **6 tests, OK**（约 6 s，合成素材，无需 `soffice`） |

**这些自测能说明什么**：CLI 在无渲染器的容器里不会崩，会降级并显式告警；模板继承、空框清理、中文东亚字体、备注覆盖、起始稿 token 保留这些“可机械核验”的项能一次跑出数值，不必靠人工目测；同一套断言可在容器里重复，用于回归。
**这些自测不能说明什么**：不能说明真实论文上的页级准确性、主线质量或相对基础 Agent 的增益——那需要平台 3 个固定案例的实际运行，本包不提供也未编造。

**本轮为自洽性补的三处口径**（都属于“自检不能说谎”，不是效果宣称）：

1. `render-and-see` 的 `notes_coverage` 改为以**内容页（第 2 页起）**为分母，缺备注的页码进 `issues` 并让 `passed=false`，与自检矩阵第 14 项对齐（旧口径把封面计入分母，且缺备注仍 `passed=true`）。
2. 新增 `status` 字段：`ok` = 真实渲染出 PDF 且几何眼已执行；`partial` = 缺 `soffice`/`pdftoppm` 或渲染失败。`passed` 只表示 `issues` 为空，避免“`pdf_geometry_eye=null` 却被读成通过”。
3. `validate --output-dir` 从“解析了但不用”变为实际检查成稿与 PDF/PNG 预览是否存在；`extract-pdf-figures` 增加矢量页兜底，避免页面上有图而脚本报 0 张。

## 四、递交合规自查

- 全部为 UTF-8 文本：`SKILL.md`、`SUBMISSION.md`、`README.md`、`GITHUB_URL.txt`、`references/*.md`、`examples/*.md`、`scripts/*.py`、`tests/*.py`。
- 无 PDF/DOCX/PPTX 等二进制成品；无符号链接；无 `__pycache__`/`.pyc`。
- 单文件 < 500 KB，总量 < 2 MB，文件数 < 50。
- 文件内不含账号凭证或 API Key。
- `SKILL.md` 具合法 YAML frontmatter（`name`、`description`）。
- 预期容器入口 `/app/submission/SKILL.md`，安装到 `/skills/weekly-skill`。

## 五、复现命令

```bash
python3 -B scripts/ppt_eye.py env-check
python3 -B scripts/ppt_eye.py deep-inspect --pptx /input/<template.pptx> [--starting /input/<start.pptx>]
python3 -B scripts/ppt_eye.py extract-pdf-figures --pdf /input/<paper.pdf> --out-dir /app/work/extracted_figs [--vec-page-dpi 150]
python3 -B scripts/ppt_eye.py render-and-see --pptx /app/output/<deck>.pptx --out-dir /app/work/previews --template /input/<template.pptx>
python3 -B scripts/ppt_eye.py validate --result /app/output/result.json --case /input/case.json --output-dir /app/output
python3 -B -m unittest discover -s tests -v   # 6 项冒烟回归
```
