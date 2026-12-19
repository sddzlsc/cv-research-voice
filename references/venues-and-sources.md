# 选场、检索与核验

下面的三层是**研究定位的适配表**，不是官方排名，也不是 CCF 推荐等级的复述。同一工作在会议和期刊之间的“档次”感受会随年份、子领域和审稿池变化；CCF 目录也会更新（例如 2026 年已发布第七版）。用层次判断“这项贡献对谁重要、该把哪类证据放前面”，不要把它当作录用概率或质量证明。

## 1. 三层会议与期刊

### 第一层：高水平综合视觉会议和期刊

| 简称 | 全称与类型 | 适合的研究气质 | 写作重点 |
|---|---|---|---|
| CVPR | IEEE/CVF Conference on Computer Vision and Pattern Recognition，会议 | 通用视觉算法、表示、检测、分割、生成、三维等广泛问题 | 问题清楚、方法有一般性、主结果与消融完整；会议篇幅有限，论证要快而准 |
| ICCV | IEEE/CVF International Conference on Computer Vision，会议 | 与 CVPR 类似的综合视觉，偏新问题、机制与理论分析 | 清楚说明为何是新的视觉问题或新机制；不要把工程增量包装成通用结论 |
| ECCV | European Conference on Computer Vision，会议 | 综合视觉；欧洲社区传统上重视方法、几何、学习与理论结合 | 问题定义、动机、理论与实验的相互支持；同样重视强基线和可复现协议 |
| TPAMI | IEEE Transactions on Pattern Analysis and Machine Intelligence，期刊 | 通用模式分析与机器智能方法；篇幅允许完整理论、大量分析 | 更完整的推导、相关工作、跨设置验证和可复现细节；不要把会议稿只拉长 |
| IJCV | International Journal of Computer Vision，期刊 | 综合计算机视觉；重视问题、理论、方法和系统性评价 | 系统的问题背景、清楚的形式化、严格的评价和讨论；较长篇幅不是注水许可 |
| TIP | IEEE Transactions on Image Processing，期刊 | 图像处理、图像恢复/增强、计算成像、视觉信号处理等 | 信号/成像问题的动机、退化模型、感知指标和计算代价要交代；纯高层任务未必最合 |

适合提出具有通用价值的视觉检测、结构感知、空间关系建模方法。这里的“通用价值”要通过多数据集、不同 backbone/条件、机制分析来体现；不能只靠把方法称为 “general framework”。

### 第二层：模式识别和文档分析

| 简称 | 全称与类型 | 适合的研究问题 | 写作重点 |
|---|---|---|---|
| Pattern Recognition | Pattern Recognition（Elsevier），期刊 | 模式识别理论、方法与视觉/文档等应用 | 明确贡献是理论、方法还是应用；与模式识别文献的关系要扎实；不要只报 routine application |
| ICDAR | International Conference on Document Analysis and Recognition，会议 | OCR、文本检测与识别、手写识别、文档分析、版面与表格理解 | 文档特有数据、标注、字体/书写/退化条件、评测协议；报告跨域与失败案例 |
| ICPR | International Conference on Pattern Recognition，会议 | 模式识别、检测、视觉与文档应用 | 问题形式化和方法的一般性；会议论文也要交代清晰基线，不靠摘要堆形容词 |
| DAS | Document Analysis Systems，IAPR 国际研讨会（proceedings 由 Springer 出版，常与 ICDAR 同期） | 文档图像处理、版面分析、文档理解系统 | 系统完整性、流程、可用性和真实文档条件；不要写成没有方法对比的工程说明 |
| ICFHR | International Conference on Frontiers in Handwriting Recognition，会议 | 手写文字识别、书写者/历史文献、手写文档分析 | 手写变体、数据来源与领域差异，识别单位（字符/词/文本行）和协议 |
| ICDAR Workshops | ICDAR 的专题研讨会 | 手写、文档理解、OCR 等新兴或细分议题 | 先看 workshop 的征稿、评审与 proceedings 形式；通常应有明确聚焦，不要把主会未成熟结果直接换包装 |

这一层特别适合手写字符检测、网格结构分析、复杂文档理解、表格/版面结构建模、书写质量或退化评估。做法要贴着文档的特有约束写：输入分辨率、长宽比、类间不平衡、标注粒度、阅读顺序、语言/脚本、跨域到新文档类型等。不要只写“在公开数据集上优于 SOTA”而跳过这些条件。

### 第三层：视觉应用和综合人工智能

| 简称 | 全称与类型 | 适合的贡献 | 写作重点 |
|---|---|---|---|
| WACV | IEEE/CVF Winter Conference on Applications of Computer Vision，会议 | 有明确应用场景的视觉方法、系统与评测 | 应用约束、数据现实、工程可用性、失败模式；方法也要有新意 |
| AAAI | AAAI Conference on Artificial Intelligence，会议 | 有一般 AI/学习意义的视觉或跨模态工作 | 把问题提升到 AI 方法层面；不是只讲应用故事，也不应写成纯产品报告 |
| IJCAI | International Joint Conference on Artificial Intelligence，会议 | 视觉与推理、学习、多智能体等的交叉 | 清楚的 AI 问题定义、形式化或一般机制；相关 AI 文献要对 |
| TCSVT | IEEE Transactions on Circuits and Systems for Video Technology，期刊 | 视频理解、跟踪、视频生成/压缩、视觉系统与电路实现等 | 视频/系统约束、效率、时序一致性和完整评价；不要只换一个视频数据集 |
| CVIU | Computer Vision and Image Understanding，期刊 | 视觉与图像理解的基础、方法和应用 | 完整的背景、严格实验和可理解的分析；标题里的 “understanding” 要有相应的语义/结构分析 |

### 中文期刊与中文数据库

- **《中国图象图形学报》**（Journal of Image and Graphics，ISSN 1006-8961，CN 11-3758/TB）是中文综合性图像图形学期刊，覆盖图像分析识别、计算机视觉、图形学、虚拟现实等。适合中文论文和完整的中文科研表达；具体栏目、篇幅和代码/数据论文要求看官网。用户给出的“计算机图像图形学报”不是正式刊名，正式写作请用“中国图象图形学报”。
- **中国知网（CNKI）**是文献数据库/检索平台，不是会议或期刊，也不能单凭“知网收录”判断论文质量。用知网查中文期刊原文、引用和被引脉络时，回到期刊官网和论文 DOI 核对版本。
- 若目标是其他中文期刊，优先遵循该刊作者指南；本 skill 的中文语域规则可迁移，但不要把《中国图象图形学报》的字数、摘要结构、参考文献数量直接套过去。

## 2. 按贡献类型选场的快速判断

| 贡献更像 | 优先考虑 | 不应该只做 |
|---|---|---|
| 通用视觉检测器、结构/空间关系表示、架构新范式，多数据集验证 | CVPR / ICCV / ECCV / TPAMI / IJCV / TIP（按问题属性） | 只在一个私有数据集上刷点后宣称通用 |
| 手写/OCR/版面/表格等文档结构，有领域特定失败分析 | ICDAR / DAS / ICFHR / ICPR / Pattern Recognition | 把文档问题写成无领域条件的通用视觉，忽略 layout/script/退化 |
| 真实应用系统、效率/部署、视频/多媒体、跨域应用 | WACV / CVIU / TCSVT / AAAI / IJCAI | 把工程拼装包装成理论创新；或用应用故事遮住弱基线 |
| 中文系统研究、中文领军方法总结 | 中国图象图形学报等中文期刊 | 直接机器翻译英文稿而不重写中文摘要/图注/术语 |

最终要看：目标会议当年 Call for Papers 的主题范围、论文类型（regular/short/review/dataset）、近期接收论文的品味、页数与模板、审稿形式（是否双盲、是否 rebuttal）以及作者指导是否允许预印本。不要只凭影响因子或“顶会/顶刊”标签。

## 3. 投稿政策和“当前要求”

以下东西每年可能变，**写作时只承诺你刚查到的**：

- 页数、字体、模板、匿名、附录与补充材料提交方式；
- 摘要是否结构化、字数、关键词数量；
- 引用格式、数据集/代码发布与伦理审查；
- 生成式 AI/LLM 使用披露、作者资格和图像生成限制；
- 重复投稿、arXiv 预印本、workshop 与主会关系。

截至 2026-12-19，CVPR 2027 的 author guidelines 页面已公开，明确有 desk-reject 条款以及格式、匿名、LLM Usage Statement 等要求；这类规则的细节会随版本变，不要从这份 skill 复制成投稿清单。`中国图象图形学报` 的撰稿要求见其官网；也要检查排版模板是否已更新。

写作助手不能替作者判断“目标会议今年是否把 workshop 计入 CCF 目录”或“某期刊是否还收某类论文”。需要时查官方来源，并在交付中指出版本/日期。

## 4. 检索平台与正确用法

| 平台 | 用途 | 链接 | 注意 |
|---|---|---|---|
| CVF Open Access | CVPR/ICCV 及部分 workshop 的开放获取论文 | [openaccess.thecvf.com](https://openaccess.thecvf.com/) | 引用时区分主会与 workshop；以正式 proceedings 版本为准 |
| arXiv | 最新预印本、作者版本 | [arxiv.org](https://arxiv.org/) | 必须看版本号/日期；预印本不等于已发表，内容可能和正式版不同 |
| DBLP | 作者、会议、期刊论文元数据 | [dblp.org](https://dblp.org/) | 适合核对作者、题名、会议/期刊、年份；论文观点仍要读原文 |
| Papers With Code | 论文、代码、基准线索 | [paperswithcode.com](https://paperswithcode.com/) | 链接可能过期、指标可能由贡献者自报；回仓库/论文验证 |
| Google Scholar | 发现文献、追踪引用和后续工作 | [scholar.google.com](https://scholar.google.com/) | 收录和排序不透明，可能混入预印本/重复条目；只用它发现，最终核原文 |
| CCF | 中国计算机学会推荐会议/期刊目录 | [ccf.org.cn](https://www.ccf.org.cn/Academic_Evaluation/By_category/) | 目录会更新；官方也说明它是推荐建议，不宜简单当作单一评价依据 |
| CNKI | 中文论文检索 | [cnki.net](https://www.cnki.net/) | 数据库不是期刊；核对正式刊名、年份、卷期、DOI 和原文 |

建议补充的开放来源（按需使用，不是这份 skill 的依赖）：ECVA 的 ECCV 论文页 `https://www.ecva.net/papers.php`；各期刊的 IEEE Xplore / SpringerLink / ScienceDirect 正式页面；论文 DOI 的 `doi.org`。

## 5. 文献核验顺序

1. **先确定主张，再找来源**。要核的是“谁在什么条件下报告了什么”，不是找一个听起来支持自己的句子。
2. **优先一手来源**：正式论文的 DOI 页面、出版社/会议 proceedings、开放获取正式版；其次看作者主页或 arXiv 版本。
3. **核对六项**：作者、题名、年份、会议/期刊全称、卷期/页码/文章号、DOI 或 arXiv 标识。任何一项凭记忆补全都可能错。
4. **读原文再写断言**：摘要/引言/表格位置足以支持你写的那一句；不要把综述对他人的描述当作原始实验设置。若只读过摘要，就只写摘要确实支持的内容。
5. **区分版本**：预印本与 camera-ready 的数值、标题甚至方法可能不同；引用和报告数字注明版本/日期。
6. **核对最近工作**：“首次”“现有方法都不……”这类断言至少要有近期检索记录，并在心里保留检索范围；没有证据就改成更小的对比句。
7. **不能核实时**：写 `[CITATION NEEDED: ...]` 或 `[VERIFY: ...]`，不要把猜测的文献塞进参考文献。宁可留一个缺口，不编一条引用。

## 6. 证据优先级与写作颗粒度

不同证据回答不同问题，不能互相替代：

| 问题 | 强证据 | 弱一些/需要限定的证据 |
|---|---|---|
| 方法在标准设置下是否更好？ | 同协议、同预算、多 seed 的主表 + 方差 | 单个最佳 seed、不同训练预算的对比 |
| 某个组件是否起作用？ | 控制变量清楚的消融、多设置一致 | 只删整体模块、热力图看着更亮 |
| 是否存在所声称的机制？ | 预注册式的控制分析/探针、可反驳预测 | 事后解释、单个可视化样例 |
| 能否泛化到新域/新数据？ | 多个未见域、明确协议、失败条件 | 只在同域验证、只挑成功样例 |
| 实际可用吗？ | 延迟/吞吐/显存/精度完整报告、硬件和 batch 说明 | 只报 FLOPs、只说 “lightweight” |

写作时让句子长度和证据强度匹配：主结果可以明确，机制用 “suggests”，外推到未测设置用 “may”。这比在每句前加 “novel” 更能让审稿人信任。
