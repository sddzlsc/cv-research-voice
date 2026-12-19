# 蒸馏依据、已读材料与边界

访问日期：2026-12-19（Asia/Shanghai）。这是一份有出处的综合，不是“分析了几万篇论文”的量化修辞。顶会顶刊的写作方法来自阅读作者指南、编辑规范和有代表性论文的公开内容；具体结论仍是可被新证据修正的方法建议。

## 1. 三个上游 skill 实际采用了什么

| 来源 | 版本与读取位置 | 本 skill 采用 | 明确没有采用 |
|---|---|---|---|
| [human-writing](https://github.com/KKKKhazix/human-writing) | 1.2.0；上游 SKILL.md、references/revision.md、references/forum-prose.md | 材料先于修辞；作者说话位置；段落新增信息与承接读者下一问；把“AI 腔”当修辞动作而非禁词表；初稿后再做删除/冷读 | 小说、虚构、论坛/公众号语体；把“破折号/冒号/三项排比/比喻”等通用中文禁令机械套到英文论文、公式和图表说明 |
| [nuwa-skill](https://github.com/alchaincyf/nuwa-skill) | 2.0.2；上游 SKILL.md、references/extraction-framework.md、references/validation-playbook.md、references/skill-template.md | 一手材料与先验区分；可执行“招式”而非价值观堆叠；写误读与边界；作者与验证分开、带区分度的盲测、边界测试 | 人物口吻伪造、名人语录、把写法当人格模仿；原案例卡/原话库对 CV 写作不适用 |
| [SciForge](https://github.com/sddzlsc/SciForge) | 0.2.0；`sciforge/skills_lib/paper-figures-architecture/`、`.../paper-figures-results/`、`sciforge/figures/{arch,plots}.py`、`styles/cvpr.mplstyle` | 声明式 spec；架构图/数据图工作流；一图一结论；Okabe-Ito 色盲友好；矢量优先和缺依赖时降级；图注自明 | 不把 SciForge 当硬依赖；不在没读 help 时编命令；不把示意图、占位图当结果图 |

## 2. 官方规范与当前核查

- 《中国图象图形学报》[撰稿要求](http://www.cjig.cn/zh/info/13448/)与[期刊介绍](http://www.cjig.cn/en/info/14261/)（2026-12-19 读取）：中英文题名、结构化摘要、第三人称、缩写、图表中英文名、300 dpi、三线表、公式、参考文献等要求。该刊页面写明中英文摘要无需逐句对应；对“500 字左右”的字/词口径，skill 提醒按最新模板确认，不擅自改写成“500 词”。
- [CCF 推荐国际学术会议和期刊目录](https://www.ccf.org.cn/Academic_Evaluation/By_category/)：第七版说明（2026-03-31 发布，2026-04-09 更新）；用于提醒目录会更新且不是单一评价标准，不把用户的三层适配表说成 CCF 等级。
- [CVPR 2027 Author Guidelines](https://cvpr.thecvf.com/Conferences/2027/AuthorGuidelines)：用于提醒格式、匿名与 LLM Usage Statement 等当前规则须查官方；不在 skill 中复制逐年变化的页数规则。
- [International Journal of Computer Vision submission guidelines](https://link.springer.com/journal/11263/submission-guidelines)（Springer）：摘要 150–250 words、4–6 keywords、缩写和图表规范等，是“以目标期刊为准”的一个实例。
- [Pattern Recognition Guide for Authors](https://www.sciencedirect.com/journal/pattern-recognition/publish/guide-for-authors)（Elsevier）：concise factual abstract、结构化写作、原创性和 AI 使用披露等，说明期刊写作政策与会议要求不能混为一套。
- [CVF Open Access](https://openaccess.thecvf.com/)、[ECVA Papers](https://www.ecva.net/papers.php)、[arXiv](https://arxiv.org/)、[DBLP](https://dblp.org/)、[Google Scholar](https://scholar.google.com/)：检索/核验入口；引用以正式出版信息为准。

## 3. 论文写法的一手样例

- **Segment Anything**（Kirillov et al., ICCV 2023, arXiv:2304.02643；ICCV 2023 Best Paper Honorable Mention）。[arXiv 全文](https://arxiv.org/abs/2304.02643)。摘要直接以 “We introduce the Segment Anything (SA) project: a new task, model, and dataset for image segmentation.” 开头，随后给出真实数据规模、可提示/零样本性质与证据边界；引言把 task、model、data 三个相互依赖的问题拆开。采用的是**读法**：先给任务/产物/机制，再给证据；它的句子、项目命名和经历没有被复制进本 skill。
- **AlignSAM**（Huang et al., CVPR 2024, pp. 3205–3215）。[CVF Open Access](https://openaccess.thecvf.com/content/CVPR2024/html/Huang_AlignSAM_Aligning_Segment_Anything_Model_to_Open_Context_via_Reinforcement_CVPR_2024_paper.html)。作为“任务—未解决限制—方法—实验”顺序的对照样例；不把单篇论文的写法当所有 CVPR 论文的规则。
- **Semi-Supervised Variational Adversarial Active Learning via Learning to Rank and Agreement-Based Pseudo Labeling**（Lyu & Beksi, ICPR 2024, Springer LNCS）。[SpringerLink](https://link.springer.com/chapter/10.1007/978-3-031-78107-0_1)。示例中明确列出已有方法的 (i)(ii) 限制再给出对应设计；作为文档/模式识别会议的规范样例，不把其词句当公式。

## 4. 全篇叙事设计：文献与方法

全篇叙事层不是从某一篇“写作秘籍”抄来的固定模板，而是三类材料交叉后的方法：

1. **体裁分析**：Swales 的 CARS（Create a Research Space）模型把研究论文引言概括为建立研究领域、指出研究缺口、占据研究空间三个修辞动作（Swales, J. M. *Genre Analysis: English in Academic and Research Settings*. Cambridge University Press, 1990；后续版本 2004）。本 skill 只借“读者先要知道缺口为何成立”的推理依赖，不把引言硬写成固定的几段，也不把 CARS 当 CV 论文的实证规律。
2. **负责任叙事的约束**：*Nature Methods* 的 “Should scientists tell stories?”（2013）一方面承认叙事能帮助交流，另一方面提醒当“完整故事”成为目的时，可能让叙事压过数据。这支持本 skill 的底线：故事必须由观察、对照和边界约束，不能为了完整而补事实。来源：<https://www.nature.com/articles/nmeth.2726.pdf>。
3. **代表性 CV 论文的摘要/引言**（2026-12-19 读取；我们只借论证结构，不复制句子）：
   - Li et al., **Generative Image Dynamics**, CVPR 2024, pp. 24142–24153. [CVF Open Access](https://openaccess.thecvf.com/content/CVPR2024/html/Li_Generative_Image_Dynamics_CVPR_2024_paper.html)。叙事顺序是：真实视频中的振荡运动先验 → 傅里叶谱体表示 → 扩散采样 → 渲染/应用；是“表示洞察驱动”的故事，而非单纯刷榜。
   - Hu et al., **Planning-Oriented Autonomous Driving**, CVPR 2023, pp. 17853–17862. [CVF Open Access](https://openaccess.thecvf.com/content/CVPR2023/html/Hu_Planning-Oriented_Autonomous_Driving_CVPR_2023_paper.html)。核心是质疑“独立模块/多头各自优化就能自然协同”，以规划为统一目标重新组织任务与查询接口。
   - Liang et al., **Rich Human Feedback for Text-to-Image Generation**, CVPR 2024, pp. 19401–19411. [CVF Open Access](https://openaccess.thecvf.com/content/CVPR2024/html/Liang_Rich_Human_Feedback_for_Text-to-Image_Generation_CVPR_2024_paper.html)。把粗粒度偏好分数扩展为区域错误与词语对应两种更丰富的测量，再建数据集/预测器/应用；是“测量缺口 → 新信号 → 资源 → 用途”的故事。
   - Gupta & Kembhavi, **Visual Programming: Compositional Visual Reasoning without Training**, CVPR 2023, pp. 14953–14962. [CVF Open Access](https://openaccess.thecvf.com/content/CVPR2023/html/Gupta_Visual_Programming_Compositional_Visual_Reasoning_Without_Training_CVPR_2023_paper.html)。核心是用 LLM 生成的模块化程序调用现成视觉工具，以“不需要逐任务训练”的新能力组织论证，并用多任务示范支撑。
   - Klotz & Nayar, **Minimalist Vision with Freeform Pixels**, ECCV 2024. [ECVA](https://www.ecva.net/papers/eccv_2024/papers_ECCV/html/8113_ECCV_2024_paper.php)。把相机硬件建模为网络第一层，让自由形状像素成为可学习对象；是“概念重构 + 软硬件共同设计”的故事。
   - 另可回看本文件第 3 节的 **Segment Anything**（ICCV 2023）：它用任务—模型—数据相互依赖的方式讲述一个能力/资源型故事。

这些论文不是经系统抽样得到的“最佳论文写法样本”；我们主要读公开摘要与元数据，Segment Anything 另读了公开引言，没有复现实验，也没有宣称其叙事是录用原因。skill 提取的是可迁移的**推理依赖**：问题如何引出约束、约束如何选出表示/系统、证据如何回应约束、边界如何收拢。具体论文的措辞和篇幅不可照搬。

## 5. 有哪些结论是综合判断

- 英文论文中 “we” 与主动语态是常见且有作者位置的写法；中文期刊摘要则常用第三人称/客观主语。这是语域差异，不是“哪个语言更高级”。
- 结果段必须交代比较条件、数值、不确定性与边界。它是从各 venue 的审稿传统、编辑要求和论文实例中得到的写作纪律，不是某一条会议规则的逐字引用。
- “活人感”在科研写作里的可操作含义是：具体主语与动作、有条件的判断、证据与解释分离、明确取舍、段落推进、稳定术语。它是写作策略，不是 AI 检测规避手段。

## 6. 未做与限制

- 没有做跨年份、跨 venue 的系统计量分析，不能宣称某个词“所有 CVPR 论文都这样写”。
- 用户和作者指南的语言、格式、披露政策会变；skill 中提到的官网要求均需投稿时复核。
- `assets/terminology-ledger.csv` 是可直接改的推荐起点，不是国家标准；不同子领域（如文档分析、三维视觉、医学影像）可能有更合适的主词。
- 任何自动检查器都只看词形、数字和结构，不能验证事实、统计显著性、引用真实性、图的真实性、故事的说服力或论文贡献。
