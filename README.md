# CV Research Voice

一个给计算机视觉论文用的中英双语写作、全篇组稿与配图 skill。它把“有作者的科研写作”拆成能执行的动作：先立证据账本，再选全篇故事，再冻结术语，再写段落，最后让图、图注、表格和两个语言版本互相对上。

这里的“活人感”不是口语或段子。它指作者知道自己在说什么：方法选择有理由，结果有比较和条件，解释没有超出证据，限制写得具体。英文可以自然地用 “we”，中文按期刊习惯用客观主语；术语始终是同一个词。

从 1.1.0 起支持**全篇论文模式**：给定研究课题、真实数据集、代码和实验结果，先审材料、选主故事、组织贡献与章节，再装配成完整的中文或英文短论文。叙事是证据约束下的因果链，不是给方法起口号。

GitHub 仓库：<https://github.com/sddzlsc/cv-research-voice>

## 什么时候触发

- “这是我的研究课题、代码、真实数据集和实验结果；用 cv-research-voice 写成一篇完整的中文/英文小论文，缺的证据标出来，不要编。”
- “把这段 CVPR 摘要改得像做过实验的人写的，别给我加没做的实验。”
- “把方法部分译成英文，并让全文术语和中文稿一致。”
- “为 Table 2 设计一张结果图，写中英文图注，检查正文数字是否一致。”
- “把这篇 TPAMI 稿子的 Introduction 重写，最近工作不要树稻草人。”
- “按《中国图象图形学报》的结构改中文摘要和关键词，英文摘要也要对齐。”
- “给这个方法画一张 Figure 1，先写 spec，再按 SciForge 的规范检查。”

不触发：小说、公众号稿、公文、纯代码、无关的营销文案。没有事实材料时，不代写实验、引用或贡献。

## 安装或移动

整个目录是一个自包含 skill。把它放到宿主的 skills 目录即可；DeepSeek Harness 的常用位置是 `~/.dsh/skills/cv-research-voice/`。其他宿主使用各自的 skill 扫描目录。目录内不要留下机器绝对路径；复制整个文件夹即可迁移。

如果宿主已经加载了 skill 目录，新安装后通常需要新开会话让目录刷新。运行时只会读 `SKILL.md`；参考文档、脚本和模板按需打开。

也可以直接从 GitHub 安装：

```bash
git clone https://github.com/sddzlsc/cv-research-voice.git "$HOME/.dsh/skills/cv-research-voice"
```

## 怎么用

直接描述论文片段、目标 venue、语言和已有材料。Skill 会先检查缺什么，再决定写、改、译或配图。最省事的问法：

> 用 cv-research-voice 把这段 Method 改成英文论文语域。保留我的方法和数字，不加实验。下面先给方法事实和原稿……

> 用 cv-research-voice 检查这份双语摘要：术语、数字、限定语和《中国图象图形学报》的结构要对应。顺便指出哪些“显著/首次”没有证据。

> 用 cv-research-voice 为 Figure 2 写图旨、caption 和 spec；数据在 results/main.csv，按 3 个 seed 的均值±标准差画，禁止自己补数字。

## 全篇论文模式（1.1.0）

输入不是“只给一个题目”，而是一个真实项目：课题说明、数据集与划分、代码/配置、实验结果与日志、可用图表和文献。没有结果时它只能给故事候选和最小验证计划，不会替你造数据。

完整流程：

1. **材料审计**：读 README、config、数据说明、代码、结果文件；区分已给、可推导、缺失、冲突。
2. **证据审计**：把真实观察写成“对照—数据—指标—协议—不确定性”，判断 supported / conditional / planned / unsupported。
3. **选主故事**：从证据生成至多 3 个候选，选可证伪、有直接证据、有边界的一条，填故事脊柱。
4. **全篇蓝图**：把贡献、章节、段落工作、字数预算和证据锚点写进 `blueprint.json`，再用 `check_paper_blueprint.py` 检查结构。
5. **按证据优先的顺序起草全文**：方法与实验 → 复核故事主张 → 摘要与引言 → 相关工作 → 讨论/局限与结论 → 标题/关键词。
6. **图文、引用与双语**：从真实结果生成表/图；文献只用可核验来源；全篇术语和数字对齐。
7. **装配与反向大纲**：逐段说明“这一段做什么、证据在哪”，检查引言缺口—方法回应—实验检验—结论边界是否闭环。

默认交付结构：标题、摘要、关键词、1 引言、2 相关工作、3 方法、4 实验、5 讨论与局限、6 结论、参考文献；默认 Markdown，用户有 LaTeX/venue 模板时跟随模板。状态分 `READY_FOR_DRAFT`、`DRAFT_WITH_GAPS`、`NOT_READY`：有缺口的稿子仍是可读草稿，但不能被称为最终投稿版。

参考入口：`references/paper-story.md`、`references/paper-assembly.md`、`assets/paper-story-spine.md`、`assets/paper-blueprint.example.json`。

## 运行结构

0. **全篇故事**：问题 → 张力/缺口 → 洞察 → 介入 → 决定性证据 → 边界；再写贡献映射与章节交接。参考：`references/paper-story.md`。
1. **证据账本**：一条主主张、若干可检验的子主张，各自接到表/图/公式/文献。工具：`assets/claim-evidence-map.md`。
2. **语言合同**：术语、缩写、符号、中英文主词、数字和范围一次锁定。工具：`assets/terminology-ledger.csv`。
3. **分节写作**：问题 → 缺口 → 机制 → 证据 → 解释 → 边界。参考：`references/evidence-and-structure.md`、`references/style-en.md`、`references/style-zh.md`。
4. **图文同源**：图旨 → 图型 → spec → 输出 → 双语 caption → 正文。参考：`references/figures.md`、`assets/figure-*.example.*`。
5. **质量闸门**：事实/数字 → 结构 → 语气 → 双语 → 图表 → 冷读；脚本只做提示。参考：`references/quality-gate.md`。

## 自带脚本

只用 Python 3 标准库。下面命令在 `cv-research-voice` 目录内执行；在其他目录调用时，把 `scripts/` 换成本 skill 的 `scripts/` 实际路径（或设 `SKILL_DIR` 后使用 `"$SKILL_DIR/scripts/check_style.py"`）：

```bash
# 1) 标出模板腔、空泛抬价和可能需要证据的词；只提示，不自动删词
python3 scripts/check_style.py draft.tex zh_abstract.md

# 2) 查术语账本里显式禁用的混用、缩写首次定义，以及双语的带单位数字差
python3 scripts/check_terms.py --ledger assets/terminology-ledger.csv draft.tex zh_abstract.md
python3 scripts/check_terms.py --ledger assets/terminology-ledger.csv --pair en_abstract.md zh_abstract.md

# 3) 查图表清单：必填字段、caption 图号、双语数字、结果统计口径声明、文件存在
python3 scripts/check_figure_manifest.py figures/manifest.json --ledger assets/terminology-ledger.csv --check-files

# 4) 查全篇蓝图：故事六格、必需章节、贡献—章节—证据映射、段落工作、字数预算
python3 scripts/check_paper_blueprint.py paper/_work/blueprint.json
```

用 `--help` 看参数。`check_style.py` 用 `--fail-on-findings`（也接受别名 `--strict`），其余三个脚本用 `--strict`，可让警告返回非零；但不要把警告当错误，这些只是提醒，代替不了作者回看原文和真实数据。脚本不会验证实验是否真实、统计是否正确或审稿人是否会被说服。测试：

```bash
python3 -m unittest discover -s tests -v
```

## 目录

| 路径 | 作用 |
|---|---|
| `SKILL.md` | 运行时主入口：边界、流程、交付 |
| `references/style-en.md` | 英文 CV 论文语域、时态、限定语、模板腔改写 |
| `references/style-zh.md` | 中文期刊语域、《中国图象图形学报》要点、翻译腔 |
| `references/bilingual-terminology.md` | 双语术语/缩写/符号/数字规则与工序 |
| `references/evidence-and-structure.md` | 主张—证据链、标题/摘要/引言/方法/实验/结论写法 |
| `references/paper-story.md` | 全篇叙事：故事脊柱、候选故事、代表 CV 论文的论证骨架、章节交接与自检 |
| `references/paper-assembly.md` | 从课题、数据、代码和结果装配完整短论文的七步流程 |
| `references/figures.md` | 架构图、结果图、表格、双语图注、SciForge 与降级方案 |
| `references/venues-and-sources.md` | 三层会议期刊、贡献适配、平台和文献核验 |
| `references/quality-gate.md` | 硬门槛、诊断评分、改稿顺序、独立测试 |
| `references/sources.md` | 三个上游、全篇叙事文献、官方规范和样例论文的蒸馏依据与边界 |
| `assets/` | 术语账本、故事脊柱、全篇蓝图、主张—证据表、SciForge spec 和 manifest 示例 |
| `scripts/` | 四个纯标准库的提示性检查器 |
| `NOTICE.md`、`THIRD_PARTY_LICENSES.md` | 三个上游来源的取舍与 MIT 许可 |
| `VALIDATION.md` | 自动测试、独立审阅和任务抽查的记录 |

## 使用的边界

这是一个写作与配图方法 skill，不是造假工具。没有实验就不能生成结果图，没有来源就不能编参考文献，没有统计检验就不要写“显著”。它也不能替代目标会议/期刊的最新作者指南、导师和合作者的科学判断。如果交付里仍有 `[EVIDENCE NEEDED]`、`[CITATION NEEDED]` 或 `[VERIFY]`，那不是排版瑕疵，而是投稿前必须解决的事实缺口。
