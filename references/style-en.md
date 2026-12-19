# 英文 CV 论文：有作者，但没有表演

顶会顶刊的英文并不靠长难句和堆形容词显得专业。好句子通常让读者很快知道谁做了什么、和谁比、结果在哪。作者可以通过主动语态、准确动词和有刻度的判断在场；不要靠 “novel / remarkable / state-of-the-art” 证明自己。

## 1. 作者位置与语态

- **自己的动作**：用 `We introduce / We train / We keep ... fixed / We attribute ...`。`we` 指作者，不是口语；全篇不要无规则地在 `we`、`the authors`、`this paper` 间切换。
- **方法和对象为主语**：机制、模块、实验作主语时用主动语态，比如 `The decoder predicts ...`, `The loss penalizes ...`, `Table 2 reports ...`。
- **被动语态有位置**：过程不是重点、对象更重要时可用，比如 `Images are resized to ...`。不要让一段每句都成 `X is proposed / Y is utilized / Z is improved`，读者会看不出到底谁做了什么。
- **不要拟人化**：模块不会 “want / understand / decide”，除非是拟人化的正式术语（如 agent）。写 `The gate selects ...`，不写 `The gate chooses to help ...`。
- **不要用“我们”躲责任**：`We observe` 是观察，`We believe` 不是证据，`We are forced to conclude` 是戏剧化。直接写主张和依据。

## 2. 时态与事实层级

| 内容 | 常用时态 | 示例 |
|---|---|---|
| 既有的方法、常识、本文结构 | 一般现在时 | `Transformers model long-range dependencies. Section 3 describes ...` |
| 本文做了什么、训练了什么、测量了什么 | 一般过去时 | `We trained ... with [setting] and evaluated ... on [dataset].` |
| 表格/图/实验给出的结果 | 一般现在时，或与上文保持统一 | `Table 1 reports ...; the gain is ...` |
| 结果的一般含义 | 现在时 + 恰当限定 | `This pattern suggests that ...` |
| 尚无证据的外推 | 情态动词 + 条件 | `If [condition] holds, this may reduce ...` |

时态不是宗教。只要同一类信息在一节里保持合理一致，读起来就比机械切换自然。不要把未发生的实验写成现在时事实，也不要把 established knowledge 全部写成过去时。

## 3. 让判断有刻度

把动词和情态词分级，按证据选，不要全都用最强档。

| 层级 | 证据条件 | 可用表达 | 不要升格为 |
|---|---|---|---|
| 直接观察 | 已测的数值、表/图 | `X improves ... from [a] to [b]`, `X obtains ...` | “证明了普适规律” |
| 统计判断 | 有检验、样本量、零假设/阈值 | `significant under [test], p = [p]` | 没有检验的 “significant” |
| 机制解释 | 消融/分析支持，但仍可能有混杂 | `suggests`, `is consistent with`, `may be explained by` | `proves`, `is caused by` |
| 外推 | 有限设置，需进一步验证 | `may generalize to [scope]`, `we hypothesize` | `generalizes to all ...` |
| 局限 | 观察到的失败/范围 | `fails when ...`, `the gain narrows under ...` | 隐去或用“未来工作”一笔带过 |

高风险词：

- **significant(ly)**：只在统计假设检验的语境中使用，写明检验和阈值；描述“幅度大”用 `large / consistent / substantial` 加真实差值。没有检验，不用它强调结果。
- **state-of-the-art / SOTA**：只在写明数据集、指标、协议、比较方法和时间范围时用。最好直接说 “among the results reported in Table 1 on [benchmark]”；不要暗示全领域第一。
- **first / to the best of our knowledge**：需要实际检索并说明比较范围。没有查过就不能写 “first”；“to the best of our knowledge” 不是免核验的护身符。
- **prove / demonstrate / show**：`demonstrate`、`show` 最好接具体实验；机制存在性用 `indicate`、`suggest`。不要把相关性写成 `proves`。
- **robust / general / efficient / simple**：每个都要补条件或度量：对哪种 corruption、跨几个 domain、省了多少参数或 FLOPs、比什么简单。没有数据就删形容词。
- **novel**：可以有，但一次就够；新意要由最近工作对比和机制说明，不靠重复 “novel”。
- **outperform**：写清在哪个数据集、指标、协议、预算上；不是每个子集都赢时，报告平局/失败。

## 4. 先删空转，再按需要重组

下面不是禁词表。它们在某些语境里完全正确；命中时问“删掉或换成具体信息后，意思是否更清楚”。

| 常见写法 | 问题 | 改写方向 |
|---|---|---|
| `In recent years, ... has attracted increasing attention.` | 没给读者新信息，也没限定范围 | 直接写具体变化、瓶颈或设问，并给引用 |
| `To address these challenges, we propose ...` | “挑战”回指含混，设计怎样对症没写 | 点名具体失效机制，再写机制如何改它 |
| `Extensive experiments demonstrate the effectiveness of our method.` | 没说是哪项实验、对谁、强多少 | 写数据集、对照、数值和条件；细节放正文 |
| `The proposed method is simple yet effective.` | 两个褒义词都没有度量 | 写实现只需什么，或哪个设置下有哪些收益 |
| `It is worth noting that ...` / `Notably, ...` | 让读者自己找重点，常可删 | 直接下判断；真正意外时说明意外在哪 |
| `Furthermore / Moreover / Additionally` 连续起句 | 把不同关系都写成“再补充一点” | 改成因果、对比、让步、条件，或直接分段 |
| `This can effectively improve ...` | `can` 把观察说成潜力，`effectively` 没有证据 | 用实测的 `improves ... by [x]`；未验证就保留 `may` |
| `Our method achieves state-of-the-art performance.` | 缺少基准、指标、协议和竞争者 | `On [benchmark], [method] obtains [x], compared with ... under [protocol].` |
| `We leverage a novel attention module to facilitate feature interaction.` | `leverage/facilitate` 掩盖了具体操作 | `The module computes ... and adds ... to ...` |
| `Due to the limited space, we omit ...` | 常掩盖关键设置 | 把影响比较公平性的细节放正文或补充材料；确需删时说明在哪可查 |
| `For fairness, we use the same settings.` | 谁和谁同设置？哪些没同？ | 列 backbone、预训练、分辨率、epoch、数据预算等实际相同的项 |

连接词、被动语态和长句本身没有罪。判断标准是关系是否真实、主语是否清楚、信息密度是否高。不要为了“多变”把 `However` 全删，也不要为了“自然”每个名词前都加 `novel`。

## 5. 句法与段落

- **主语和动作早出现**：`Motivated by X, we design Y, which ...` 可以，但长前置成分不要连续出现。把 “谁对谁做了什么” 放在前面。
- **少做名词化**：`perform optimization of the representation` 不如 `optimize the representation`；`achieves an improvement in accuracy` 不如 `improves accuracy`。不是一律禁止，避免空壳动词 `perform / achieve / realize / conduct` 抢占谓语。
- **名词串要拆**：`multi-scale cross-modal feature interaction alignment module` 读起来找不到中心词。先给中心词和人话，再在需要时定义正式名称。
- **长句服务关系**：因果链长，可以长；只是把几个并列事实串起来，拆开。短句连排会像鼓点，别每段用一句短判断收尾。
- **旧信息到新信息**：上一句的主语/对象尽量成为下一句的出发点。`This`、`it`、`they` 前若出现多个名词，宁可用名字重说一次。
- **主题句不是口号**：主题句说本段要做的具体工作；段末总结说新增了什么，不重复一遍段首。
- **敢于重复术语**：同义轮换会让读者以为是两个不同东西。用 `mask` 就一直是 `mask`，不要为文采在 `segmentation mask / output / prediction` 之间漂移；后者各有技术含义时例外。
- **少用修辞**：比喻、反问、感叹号在 CV 论文里通常不增加信息。偶尔用 “This raises a question” 引出问题是自然的，但别每节设问。破折号、分号、冒号按目标模板和语法使用；通用中文活人感写作的标点禁令不适用于英文论文。
- **口语边界**：`we` 可以，`don't / can't` 等缩写通常不用；避免 `a lot of`, `really`, `huge`, `get better`。研究不是越随意越有人味。

## 6. 对照改写

以下方括号都必须用真实材料替换。数字、方法与条件是演示结构，不是可写进论文的结果。

### 6.1 摘要中的空泛开场

**空泛**

> In recent years, computer vision has attracted increasing attention. However, existing methods still face many challenges. In this paper, we propose a novel framework that significantly improves performance.

**有内容、有位置**

> [Existing class] estimates [quantity] from [input], but [specific assumption] breaks when [condition], producing [failure]. We introduce [method], which [mechanism] instead of [assumption]. On [benchmark], it improves [metric] from [baseline] to [ours] under [protocol] (Table [n]); the gain is smaller under [shift].

改写不是加更多形容词，而是用具体任务、假设、机制、条件和证据替换它们。最后半句的边界如果没有证据，删。

### 6.2 引言中的稻草人

**空泛**

> Most existing methods ignore [problem]. To fill this important gap, we propose ...

**可核对**

> [Group of methods] has addressed [problem] under [assumption], including [representative work]. That assumption fails when [condition]: [brief concrete consequence, with citation/evidence]. We instead [change], which allows [capability] without [cost/assumption].

只在确有文献依据且没有过度概括时用 “most”。能点名具体方法就点名。

### 6.3 方法中的“魔法模块”

**空泛**

> To enhance feature representation, we design a novel attention module that effectively captures both local and global information.

**具体**

> A [local operator] alone cannot relate [distant parts] when [condition]. The [module] retains [local path] and adds [path]: for each [query], it computes [operation] over [keys/values] and [fusion equation]. This increases [cost] by [amount], reported in Section [n].

最后一句如果是设计预期而非实测数字，改成 “The additional cost is analyzed in Section [n].”，或在实验报告后再写。

### 6.4 结果段的形容词

**空泛**

> Our method significantly outperforms all baselines and demonstrates strong generalization.

**有证据**

> On [dataset], [method] improves [metric] from [baseline value] to [ours] under [protocol]. The gain persists on [second setting], but drops from [delta] to [delta] under [shift]. Because [shift] changes [factor] while training is held fixed, this pattern is consistent with [interpretation]; a controlled test is in Table [m].

没有统计检验就不写 `significantly`。没有跨设置结果就别写 `persists`。

### 6.5 对贡献的承诺

**空泛**

> Our contributions are summarized as follows: (1) We propose a novel framework. (2) We design three effective modules. (3) Extensive experiments show its superiority.

**可检验**

> We introduce [method], which [specific mechanism] for [task]. We isolate [component] under [controlled setting] and find [observation with evidence]. We release/analyze [resource or finding], which enables [specific comparison or future test].

贡献条目不必正好三条；每条都要有一个可指认的产物或发现。

### 6.6 限制

**空泛**

> Despite these limitations, our method still achieves excellent performance and has broad application prospects.

**具体**

> The evaluation covers [datasets/domains/languages]. We did not test [setting], and [specific failure] appears when [condition]. The observed gain therefore applies to [scope]; testing [next concrete condition] is needed before claiming [larger claim].

## 7. 最后冷读

逐段问：

1. 这一段的主语在做事，还是在堆抽象名词？
2. 哪个句子有具体证据，哪个只是在重复上一句？
3. 结论比证据大在哪一个词上（`significantly`、`general`、`novel`、`state-of-the-art`）？
4. 最近的文献或最接近的 baseline 会认为作者误解了它吗？
5. 把最后一段删掉，文章是否已经说完？如果是，别再用总结段添一遍。
6. 文本能不能让读者复述“作者改了什么、凭什么、哪里不成立”？如果不能，先修内容，不加修辞。
