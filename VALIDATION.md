# 验证记录

日期：2026-12-19（Asia/Shanghai）｜skill 版本：1.1.0

这是构造测试、独立审阅和端到端试跑记录，不是“录用证明”，也不是跨会议语料的统计研究。自动测试通过只说明文件、参数和已写规则按预期工作；科学正确性和论文质量仍需作者与领域同行判断。

## 1. 自动检查

- 运行环境：macOS，Python 3.9.6；跑单元测试不需要第三方包；SciForge 样例另用 SciForge 0.2.0 源码环境验证。
- 单元测试命令：

  ```bash
  python3 -m unittest discover -s tests -v
  ```

  结果：**37 个测试全部通过**。覆盖前置元数据/版本、本地引用和本机路径泄漏；风格/术语/图表检查器；全篇蓝图的必需章节、贡献状态与证据、章节顺序、读者问题交接字段、空/非法 sections 不崩溃、占位符识别（含 `[CLS]`、`[1]`、`[0,1]` 不误报）；原有 27 项回归测试继续通过。
- 文档静态核对：`SKILL.md` 描述 283 字符（上限 1024）；版本文件与前置元数据同为 1.1.0；术语账本 67 个概念、25 个带缩写；10 份 references、6 个 scripts 文件（4 个检查器 + 共享工具 + 包初始化）。所有本地文件引用可解析，skill 内没有本机绝对路径。
- SciForge 0.2.0 样例渲染（不写入交付数据）：`assets/figure-arch.example.yaml` 可生成 SVG（4056 字节，renderer warnings 为空）；`assets/figure-plot.example.yaml` 可生成 PDF（14009 字节）。两者是**合成模板**，数值仅用于演示排版，不是研究结果。
- 风格检查：正常段落 0 条提示；典型空泛摘要（“In recent years... novel... significantly... Extensive experiments...”）命中 6 条提示；带 `p = 0.02` 的统计显著句不被误提示；同一行/相邻句中另一处未检验的 `significantly` 仍会提示。
- 术语检查：混用“主干网络/骨干网络”会提示；摘要定义 FPN、正文第一次用 FPN 却未重给全称会提示；英文 `+2.1%` 与中文 `−2.1%` 会列出两侧独有数字。
- 清单检查：缺中文 caption、非法 kind、未知术语 ID 是错误；双语图注数字不一致、结果图缺统计说明是警告；`n_seeds: null` 没有 `not_applicable_reason` 会警告。
- 全篇蓝图检查：完整蓝图 0 error/0 warning；`READY_FOR_DRAFT` 下 conditional 贡献会给警告，`planned`/`unsupported` 不允许列为贡献；缺必需章节/证据、重复 id、核心章节顺序错误、缺 handoff 字段会给错误；缺推荐章节是警告。模板本身有占位符警告，没有结构错误。

复跑：

```bash
python3 -m unittest discover -s tests -v
python3 scripts/check_paper_blueprint.py assets/paper-blueprint.example.json
python3 scripts/check_figure_manifest.py assets/figure-manifest.example.json --ledger assets/terminology-ledger.csv
```

## 2. 独立审阅与修正

### 2.1 v1.1 全篇叙事/组稿层

一位不参与写作的独立审阅者只读检查更新后的 v1.1。它确认：六格故事、候选故事选择、贡献—章节—证据映射、章节交接、按证据优先起草和蓝图检查构成了可执行流程；不是只增加抽象原则；抽取的 5 篇代表论文（Generative Image Dynamics、UniAD、Rich Human Feedback、VISPROG、Minimalist Vision）的题名、年份、页码、链接和摘要层面的叙述准确，未把读法写成作者因果声明；34/34（当时）测试通过；无 P0。

审阅提出并已修复：

- **P1** 贡献状态互相矛盾：`planned` 既说放未来工作，又允许列为贡献。现已只允许 `supported` / `conditional` 进入贡献；`planned` / `unsupported` 放缺口。模板示例已改为 `supported`，检查器与测试已对齐。
- **P1** 文档声称记录读者带入/带走的问题，但蓝图和模板没有字段。现已为每节增加 `entry_question`、`exit_answer`、`handoff_to_next` 并强制校验；模板同步补齐。
- **P1** 蓝图不要求节内证据，也不检查顺序。现已要求每节有非空证据锚点；检查核心章节 `abstract → introduction → method → experiments → conclusion` 的顺序、conclusion 收尾及推荐章节的常见位置。
- **P2** 占位符检测把 `[CLS]`、`[1]`、`[0,1]` 误判。现已排除特殊 token、引用/数值标记，仍识别 TODO/CITATION NEEDED/待核等占位符。
- **P1** 本验证记录曾残留版本与计数。已在本版更新并补充端到端记录。
- 第二轮复核发现补齐上述校验后，`sections` 为空或 `null` 时报错前会访问 `sections[-1]` 导致崩溃。现已加空列表保护，并补两条回归测试；最终 37 项测试通过。

### 2.2 v1.0 的既有审阅（保留为历史）

首轮独立审阅确认三来源不是机械拼接，刊名/ISSN/参考文献要求、DAS 类型、CCF 第七版和 SciForge 版本/许可能核实。提出并已修复：中文摘要示例误带图表引用；README 的 `--strict` 与 `check_style.py` 不一致；`novel view synthesis` 误报；p 值豁免连坐其他句子；数字符号丢失；摘要缩写定义掩盖正文未定义；`n_seeds: null` 不要求理由。v1.1 回归测试仍覆盖这些点。

## 3. 全篇论文模式端到端试跑

在工作区的 `_paper_validation/input/` 放入一个**明确标注为合成、不可当真实研究**的测试包：课题说明、数据集划分与指标、简化 `model.py`（含门控结构）、`main.csv`、`ablation.csv`。给独立执行者一份中文短论文任务（约 2,500–3,500 汉字，目标未定，未提供可核验文献），要求遵循本 skill。

执行者按全篇模式生成（产物在 `_paper_validation/out/`，不随 skill 分发）：

- `paper.md`：标题、结构化摘要、关键词、1–6 节、参考文献节；第 1–6 节正文 3106 个汉字，摘要 318 个汉字。
- `_work/blueprint.json`、`_work/story-spine.md`、`_work/review.md`。
- 自动检查：`check_paper_blueprint.py --strict` 为 0 error/0 warning；`check_style.py paper.md` 为 0 条提示；按默认术语账本 `check_terms.py` 为 0 条提示。

值得记录的行为：

- 没有编造文献：全文 5 处具体 `[CITATION NEEDED: ...]`，参考文献节明确说明没有可核验条目，不生成作者/年份/DOI；未主张新颖性、领域现状、统计显著、泛化或效率。
- 没有把只运行一次的关系头（RH）写进贡献或主结果；明确指出代码里没有边界监督，不能把“边界感知”当作已证实的边界选择机制。
- 发现并保留了一个材料里的对照矛盾：主表 baseline 与消融 without BAG 同为无 BAG 记录，均值却相差 1.1 个百分点；稿件标 `[VERIFY]`，没有将两个差值拼成因果链。
- 状态明确写成 `DRAFT_WITH_GAPS`，说明这是**合成测试稿**，不能作为真实研究或投稿终稿。稿件以真实表/公式和有限主张为主，没有把合成测试包伪装成真实数据。

这是**单臂工作流试跑**，没有与裸模型做盲评对照，也没有测量录用率；它证明“给定事实包可以按新流程产出结构完整且不越证据的短论文”，不证明语言或科学判断在所有领域中完美。

## 4. v1.0 的单节任务抽查（保留）

早期用纯虚构的 CG-Fuse 事实包要求写英文摘要和《中国图象图形学报》式中文摘要。执行者没有添加 SOTA、首次、显著、泛化结论，没有把只试过一次的 relation head 说成有效，保留了数字/范围，并指出未做统计检验和跨域分析。该次暴露的两点已写入规则：摘要不罗列未完成实验；`±` 含义未说明时不得自行称为标准差/置信区间。

## 5. 尚未验证的边界

- 没有做跨年份、跨 venue 的系统计量分析；没有对“所有 CVPR/TPAMI 论文”作同质化断言；代表论文只用于提取论证结构，不是采纳率研究。
- 脚本只检查词形、数字和蓝图结构；不能验证引用、实验数据、统计方法、机制解释、故事说服力或图的美观/读图正确性。
- 术语账本是有立场的推荐主词表，不是国标；不同子领域可替换，但替换后要全稿统一。
- 目标会议/期刊的官方规则随时会变；本 skill 的相关描述是写作时查证提醒，不是投稿合规模板。
- 端到端试跑使用合成材料，未验证它在任一真实实验室项目、真实多文献检索和非理想结果下的全部行为。
