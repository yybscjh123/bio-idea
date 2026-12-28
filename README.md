<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./.github/art/cover-dark.png">
  <img width="100%" src="./.github/art/cover-light.png" alt="bio-idea · 科研选题与文献检索">
</picture>

**一篇论文留下了什么问题？现有的公开数据能回答吗？**

用中文提问，`bio-idea` 会从 **7 个研究模块** 中选择方法，按需查询 **8 个来源**。你可以追到原文、核对数据集，或比较几种解释，再决定先验证哪一个。

<sub>Find related papers and public datasets, compare competing explanations and choose a first test.</sub>

[安装与验证](#安装与验证) · [中文案例](#中文使用案例) · [七个模块](#融合了哪些-skill) · [八个来源](#八个数据来源) · [命令行](#命令行用法) · [常见问题](#常见问题) · [反馈](#反馈与贡献)

### 先看一个容易踩的坑

> `$bio-idea` 查一下 GEO 的 GSE301720。这里有几个数据集、几条样本记录？这些记录能当作独立患者吗？请给出判断依据。

[这条 GEO 记录](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE301720) 对应 **1 个数据集、8 条样本记录**。要数患者，还得查样本与个体的对应关系。可以对照[脚本输出里的两个字段](#3-在-codex-里试一次)，检查自己的检索结果。

## 安装与验证

### 1. 选择一种安装方式

#### 方式 A · 让 Codex 安装

复制下面这段话发给 Codex 即可。

> 请从 https://github.com/yybscjh123/bio-idea 安装 bio-idea。先检查本机是否已有同名技能，保留本地改动。将整个仓库安装到当前用户主目录下的 `.agents/skills/bio-idea`，确认能读到 SKILL.md。请使用 Python 3.11 或更高版本运行 scripts/bio.py check 和 setup，在独立环境中装好进阶检索依赖。然后检查 Idea Spark 连接器、运行 K-Dense 模板校验，再用内置脚本查询 GSE301720。请报告模块状态、样本记录数和保存位置。

#### 方式 B · 使用 Git

安装 [Git](https://git-scm.com/downloads) 后，在 macOS 或 Linux 的终端、Windows 的 PowerShell 中执行以下命令。

```sh
git clone https://github.com/yybscjh123/bio-idea.git "$HOME/.agents/skills/bio-idea"
```

#### 方式 C · 下载 ZIP

下载 [ZIP 压缩包](https://github.com/yybscjh123/bio-idea/archive/refs/heads/main.zip)，解压并将 `bio-idea-main` 改名为 `bio-idea`。把整个文件夹放到下面的位置，缺少的文件夹可自行创建。

| 系统 | 最终应能找到的文件 |
| --- | --- |
| macOS / Linux | `~/.agents/skills/bio-idea/SKILL.md` |
| Windows | `%USERPROFILE%\.agents\skills\bio-idea\SKILL.md` |

请保留整个仓库，尤其是 `modules/`、`scripts/` 和 `requirements.txt`。如果只想在某个项目中使用，可将技能放在项目根目录的 `.agents/skills/bio-idea/`，两处选一处即可。详见 [Codex 技能目录说明](https://developers.openai.com/codex/skills/)。

### 2. 准备运行环境

| 要使用的功能 | 需要的环境 |
| --- | --- |
| 中文对话、选题、讨论、阅读方法与模板 | 支持 Agent Skills 的 AI 工具。离线时可提出假设，不能完成实时查新 |
| 八库检索、DOI 和开放全文查询 | [Python 3.9+](https://www.python.org/downloads/) 标准库及网络连接 |
| K-Dense 的本地校验与评分脚本 | Python 3.11+ 标准库 |
| Idea Spark 和 Paper Search 的进阶检索及全文解析 | 推荐 Python 3.12，首次运行下面的 `setup`，需要联网安装 [Python 依赖](requirements.txt) |

**只需安装一个 Skill。** 希望使用全部模块的脚本时，建议选 Python 3.12。完成方式 A 且已配置依赖的用户只需检查。手动安装后在终端执行以下命令。Windows PowerShell 可将每行的 `python3` 换成 `py -3.12`。

```sh
python3 "$HOME/.agents/skills/bio-idea/scripts/bio.py" check
python3 "$HOME/.agents/skills/bio-idea/scripts/bio.py" setup
python3 "$HOME/.agents/skills/bio-idea/scripts/bio.py" run idea-spark run check_connectors
```

- `check` 在本地检查七个模块和 Paper Search 的文件完整性，正常会显示 **8 行 OK**。它不连接数据库。
- `setup` 在用户缓存目录下创建独立 Python 环境，为进阶功能安装依赖。不会改动系统 Python。用 `bio.py python` 可查看实际使用的解释器。
- `check_connectors` 检查 Idea Spark 的连接器与全文解析依赖能否加载。要验证网络是否畅通，请运行下一节的实际查询。
- 仅使用选题指南或八库脚本时可以跳过 `setup`。项目内安装的用户请把命令中的 `$HOME/.agents/skills/bio-idea` 替换为实际技能目录。

### 3. 在 Codex 里试一次

在输入框选择 `$bio-idea`，或直接发送下面的问题。如果技能列表没有更新，重启 Codex 后再试。

> $bio-idea 请用内置脚本查 GEO 的 GSE301720。给出物种、样本记录数、原始链接和结果文件位置。不要下载表达矩阵。

用 [GSE301720 的 GEO 记录](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE301720) 做测试时，返回的是 **1 个数据集、8 条人类样本记录**。这里有两个不同的计数，`run.json` 里的 `retrieved` 为 1，`results.csv` 里的 `sample_records` 为 8。要判断有多少独立患者，还需要核对样本与个体的对应关系。

## 融合了哪些 Skill

仓库只注册一个入口 [`$bio-idea`](SKILL.md)。七个模块的指南、配套参考资料、模板和脚本都在 [modules/](modules) 里。用中文描述任务即可自动选择，也可以直接点名某个模块。只查数据时直接走数据库接口，不必跑完所有研究流程。

| 什么时候用 | 来源与内置模块 | 具体做什么 | 可以得到什么 |
| --- | --- | --- | --- |
| 有几个方向，想决定先做哪个 | Anthropic · [scientific-problem-selection](modules/scientific-problem-selection/GUIDE.md) | 梳理研究价值、主要风险、成功标准、哪些条件先固定、哪些保留弹性 | 风险矩阵、决策树、转向或停止条件 |
| 几个想法只是换了数据集，想突破思路 | Orchestra Research · [creative-thinking-for-research](modules/creative-thinking-for-research/GUIDE.md) | 用重述问题、类比、反转前提、改变限制等八种框架生成新切入点 | 不同的问题表述、可检验的预测、类比失效条件 |
| 想找一个有证据支持的医学研究空白 | AIPOCH · [medical-research-gap-finder](modules/medical-research-gap-finder/GUIDE.md) | 按八步界定范围、核查研究与冲突、淘汰伪缺口、判断证据强度和可行性 | 证据表、被排除的伪缺口、优先机会和研究设计 |
| 看到反常现象，想知道哪些解释能被区分 | K-Dense · [hypothesis-generation](modules/hypothesis-generation/GUIDE.md) | 区分观察和推测，建立竞争假说、测量定义、反例、阴性对照与复核方案 | [假说记录和预测矩阵模板](modules/hypothesis-generation/assets)、结构检查、预注册草案 |
| 已有多个备选方案，需要比较和反方意见 | K-Dense · [scientific-brainstorming](modules/scientific-brainstorming/GUIDE.md) | 先收集想法再聚类，逐项审查偏差、可行性与分歧，检查改变权重是否会改变排序 | 会话登记、评价矩阵、敏感性分析和决策记录 |
| 想设计一个 AI 方法，担心无法落地 | Microsoft ResearchStudio · [idea-spark](modules/idea-spark/GUIDE.md) | 从文献定位瓶颈，构造方法，检索同机制不同名称的先例，检查证伪条件与可实施性 | 方法卡片、评审记录或未通过验证的原因 |
| 已经有具体创新点，想判断是否撞题 | Microsoft ResearchStudio · [scoop-check](modules/scoop-check/GUIDE.md) | 按问题、机制、关键洞察、应用领域四个维度分解主张，做三组检索，筛选后回到全文核对 | 七步查新记录、最接近的工作、重叠范围与剩余差异 |

**Anthropic 选题方法保留了九份专题指南。** 新课题可以从[问题启发](modules/scientific-problem-selection/references/01-intuition-pumps.md)、[风险评估](modules/scientific-problem-selection/references/02-risk-assessment.md)、[成功标准](modules/scientific-problem-selection/references/03-optimization-function.md)和[参数取舍](modules/scientific-problem-selection/references/04-parameter-strategy.md)入手。项目卡住时可用[决策树](modules/scientific-problem-selection/references/05-decision-tree.md)、[逆境预案](modules/scientific-problem-selection/references/06-adversity-planning.md)和[问题反转](modules/scientific-problem-selection/references/07-problem-inversion.md)。要把方案讲清楚还有[综合表达](modules/scientific-problem-selection/references/08-integration-synthesis.md)和[完整框架](modules/scientific-problem-selection/references/09-meta-framework.md)。

**配套检索工具也已放进仓库。** Scoop Check 用到的 [Microsoft Paper Search](modules/paper-search/GUIDE.md) 是内部组件，无需另装。它支持按年份检索、跨库去重、记录来源和排序，可按任务使用 DBLP、OpenReview 等计算机科学来源。生物医学检索仍可单独调用[八个数据来源](#八个数据来源)。两套检索工具的参数和覆盖范围各不相同。

### 例子 · 从一句想法走到可验证的问题

> $bio-idea 我想用公开数据研究乳腺癌的空间转录组。先用 Anthropic 的方法判断什么问题值得做，再用 AIPOCH 核查证据缺口。对最有希望的一个方向，用 Scoop Check 查新，用 K-Dense 列出两个竞争假说。请给出真实文献、候选 GSE 编号，以及什么结果会让我停止投入。

这个请求会让前一步的结果成为下一步的输入。选题阶段确定要解释的现象，缺口分析找出还没被充分比较的条件，查新阶段把这些条件与具体论文逐篇对照。最后，假说模块列出在同一份数据上能区分两种解释的观察。如果找不到关键对照，会标明缺少的证据。

### 直接指定一个模块

| 目标 | 可复制的提问 |
| --- | --- |
| 课题遇阻 | `$bio-idea 用 Anthropic 的决策树分析，如果找不到外部验证队列，现有项目还能回答什么更小的问题？` |
| 换个视角 | `$bio-idea 用 Orchestra 的问题反转和跨学科类比，提出三个不同的模型评测思路，并写出各自可能失败的条件。` |
| 判断缺口 | `$bio-idea 用 AIPOCH 审查肿瘤微环境研究中有哪些证据冲突。先核对文献，再解释哪些只是研究对象不同。` |
| 比较解释 | `$bio-idea 使用 hypothesis-generation，比较细胞比例差异和细胞状态变化两种解释，生成预测矩阵并校验字段。` |
| 方案取舍 | `$bio-idea 用 scientific-brainstorming 比较按时间验证与按医院验证的优缺点，给出反方意见，保留没解决的分歧。` |
| 设计 AI 方法 | `$bio-idea 用 Idea Spark 针对跨医院数据偏移提出一个预测模型评估方法。只有一张消费级显卡，请写出最简单的基线和失败条件。` |
| 论文查新 | `$bio-idea 用 Scoop Check 核查“用组织区域而非整张切片做外部验证”这个创新主张。区分仅有摘要的线索与读过全文的证据。` |

## 功能

| 你想解决的问题 | 可以要求它交付的结果 |
| --- | --- |
| 只有一个兴趣，怎样缩成一个课题？ | 一个具体的研究问题、可观测的差异、可用的公开数据和第一步检查 |
| 准备立项，怎样判断是否撞题？ | 最接近的研究、已有证据覆盖的部分、尚缺的比较，以及会推翻创新主张的反例 |
| 需要整理跨库检索结果 | 带来源、标识符、摘要和链接的候选表，附检索记录与失败提示 |
| 想追踪一篇论文 | 用 DOI 核对书目信息，查找后续引用它的论文，按 PMCID 尝试获取开放全文 |
| 找到一个 GEO 队列，能否用于研究？ | 物种、平台、样本标题、文件类型和关联论文线索，以及还需核实的分组、配对与批次信息 |
| 结果与预期不一致，下一步查什么？ | 多种可能解释、各自的预测、能区分解释的低成本检查，以及仍无法判断的情形 |

[SKILL.md](SKILL.md) 负责选择模块，[模块调用说明](references/modules.md) 说明如何串联各阶段。中文指南[发现问题](references/discover.md)、[核实证据](references/evidence.md)和[区分解释](references/test.md)补充生物医学场景下的队列核查和研究设计。

## 八个数据来源

可以只查一个来源，也可以组合使用。下表第二列是命令行 `--sources` 接受的名称。

| 来源 | 参数 | 适合做什么 | 读结果时注意 |
| --- | --- | --- | --- |
| [PubMed](https://pubmed.ncbi.nlm.nih.gov/) | `pubmed` | 检索生物医学题名与摘要，获取 PMID、文献类型和 DOI | 按相关性取样，部分记录缺摘要 |
| [Europe PMC](https://europepmc.org/) | `europepmc` | 检索论文和预印本，按 PMCID 读取可获取的全文 XML | 有 PMCID 也可能无法通过接口取得正文 |
| [OpenAlex](https://openalex.org/) | `openalex` | 跨学科检索，查看参考文献标识、被引数和后续引用 | 关键词可能命中正文，需要复核相关性 |
| [Semantic Scholar](https://www.semanticscholar.org/) | `semanticscholar` | 发现相关论文，补充引用数和开放获取链接 | 优先按被引数检索，可能偏向较早论文。失败时尝试相关性检索 |
| [Crossref](https://www.crossref.org/) | `crossref` | 主题检索期刊文章，按 DOI 核对登记信息 | 书目检索是宽松匹配，不能假定每个短语都命中 |
| [bioRxiv](https://www.biorxiv.org/) | `biorxiv` | 跟进生物学预印本、版本和正式发表 DOI | 先用 Europe PMC 找候选，再逐条向 bioRxiv 核验。刚发布的稿件可能尚未被索引 |
| [arXiv](https://arxiv.org/) | `arxiv` | 跟进 AI、算法和计算生物学预印本 | 记录 arXiv 编号和版本，另核对正式发表情况 |
| [NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/) | `geo` | 按主题或 GSE 编号查公开数据集和样本元数据 | 脚本不下载表达矩阵，也不自动完成队列分析 |

## 中文使用案例

下面每段都可以单独复制到 Codex。把主题、资源限制和想要的结果换成自己的即可。

### 从一个方向开始选题

> $bio-idea 我对癌症和衰老感兴趣。只有普通笔记本和一周时间，想先用公开数据做一次小分析。请选一个最值得验证的问题，列出最接近的研究、候选数据集和第一步检查。什么结果会让你建议我换题？

### 查新并寻找可复用的数据

> $bio-idea 我想研究空间转录组能否帮助解释乳腺癌中的合成致死关系。请分别查已有数据库、方法论文和公开队列。把直接研究这个问题的工作与只共享关键词的工作分开。按主张、已有证据、还缺的对照做表，附 DOI 或 GSE 编号，并写明检索范围。

### 限定来源并导出表格

> $bio-idea 只查 PubMed、Europe PMC 和 OpenAlex，检索肿瘤免疫微环境与空间转录组，每个来源最多取 10 条。合并重复记录，导出 CSV，保留查询参数和原始响应。列出缺摘要、需核对版本和未成功检索的来源。

### 从一篇核心论文追踪后续工作

> $bio-idea 核验 DOI 10.1038/s41586-021-03634-9，再找 3 篇引用它的论文。区分引用原方法、改进方法和只在背景中提及的情况。没有读到引用段落的请标为待核实。

### 解释反常结果

> $bio-idea 我发现一组肿瘤样本的衰老评分更高。请比较细胞状态改变、细胞比例差异和批次效应这三种解释。分别写出预期观察、最低成本的检查和会削弱该解释的结果。这一步先不联网。

## 命令行用法

不使用 AI 工具也能单独运行 [search.py](scripts/search.py) 和 [lookup.py](scripts/lookup.py)。在希望保存结果的项目目录打开终端。以下示例假设按上面的用户目录安装，Windows PowerShell 可将每行开头的 `python3` 换成 `py -3`。

**每次指定一个尚不存在的输出目录**。脚本会创建目录并保留本次结果。再次运行时，可给目录名加上日期或新的序号。

### 查找 GEO 数据集

```sh
python3 "$HOME/.agents/skills/bio-idea/scripts/search.py" GSE301720 --out work/geo-01
```

### 联合检索主题

用英文短语表示一个概念。加入另一个概念用 `--and-term`，可以重复指定。不同叫法建议分轮检索。下面的命令每个来源最多保留 5 条，并保存原始响应。

```sh
python3 "$HOME/.agents/skills/bio-idea/scripts/search.py" "spatial transcriptomics" --and-term "breast cancer" --sources all --limit 5 --raw --out work/search-01
```

只查指定来源时，用英文逗号分隔参数名。

```sh
python3 "$HOME/.agents/skills/bio-idea/scripts/search.py" "synthetic lethality" --sources pubmed,europepmc,openalex --limit 10 --out work/search-02
```

| 检索参数 | 用法 |
| --- | --- |
| `--sources` | 默认 `all`。传入单个 GSE 编号时，默认只查 GEO |
| `--limit` | 每个来源保留 1 至 50 条，默认 5 条 |
| `--timeout` | 单次网络请求的超时秒数，默认 24，可设 1 至 120 |
| `--raw` | 保存接口原始响应。配置 OpenAlex 密钥时跳过该来源的原始响应 |
| `--out` | 必填。指定本轮结果目录，两个脚本都需要 |

### 核对 DOI 与获取开放全文

第一条命令通过 Crossref 和 OpenAlex 核对 DOI，并从 OpenAlex 取最近引用该文的 3 篇论文。`--citing` 可省略，最多取 50 篇。第二条命令用另一篇论文的 **PMCID** 测试 Europe PMC 全文接口。

```sh
python3 "$HOME/.agents/skills/bio-idea/scripts/lookup.py" 10.1038/s41586-021-03634-9 --citing 3 --out work/doi-01
python3 "$HOME/.agents/skills/bio-idea/scripts/lookup.py" PMC13774932 --out work/text-01
```

## 查看结果

先看检索是否成功，再判断哪些记录值得精读。比如运行上面的联合检索后，可以先打开 `work/search-01/run.json` 检查各库状态，再用 Excel 打开同一目录的 `results.csv`。

| 文件 | 内容 |
| --- | --- |
| `run.json` | 查询短语、UTC 时间、每个来源的请求与状态、取回数及合并后数量 |
| `results.csv` | 合并后的候选表。优先看 `kind`、`sources`、`doi`、`accession` 和 `review_flags` |
| `results.json` | 每条合并结果的 `records` 保留各来源字段。GEO 样本标题在对应记录的 `samples` 中 |
| `raw/` | 开启 `--raw` 后保存的原始 JSON 或 XML，可能大于最终候选表 |
| `lookup.json` | DOI 或 PMCID 核验结果、请求记录及错误信息 |
| `article.xml`、`body.txt` | 全文获取成功后生成的 XML 和便于阅读的正文文本 |

### 哪些记录会合并？

同类记录优先通过 DOI、PMID、PMCID、GSE 或 arXiv 编号合并，缺少标识时用链接匹配。同名记录会提示复核。预印本和正式版可能分别保留，不能据此把同一研究算作两份证据。被引数按来源展示，不应相加。

### 能否据此判断题目没人做过？

每个来源只取有限数量的候选，各库的检索字段和排序不同。没有命中不能证明没有先例。用于系统综述时，仍需按研究方案设计完整检索式、分页收集和独立筛选。

## 进阶功能与使用条件

- **独立评审**。完整的 Idea Spark 工作流要求 AI 工具支持隔离的模型上下文和文件操作。调用 `next` 只会告诉你下一步，不能凭此认定已完成评审。环境不支持时应注明停在哪一步。
- **来源覆盖**。AIPOCH 的参考流程提及 Google Scholar 和 Web of Science。访问这些服务取决于可用工具和订阅，八库接口不会自动获得权限。找不到全文时只能按实际读到的内容判断。
- **附件和图表**。Scoop Check 原版 PDF 提取脚本依赖 Bash、file、curl 或 wget，以及 pdftotext 或 Python 解析库。Windows 可在 WSL 中运行这条辅助流程。Idea Spark 的 PDF 排版需要 XeLaTeX 或 Tectonic。可选的云端绘图还需相应服务、凭据和客户端，默认不启用。
- **验证范围**。模板校验和评分只能检查填写结构、计算权重和暴露缺项。独立患者数、科学解释、因果关系和论文创新性仍需逐项核实。

## 常见问题

**需要 API Key 吗？** 可以先尝试匿名检索。若已有密钥，请在运行脚本的环境中给 OpenAlex 设置 `OPENALEX_API_KEY`，给 Semantic Scholar 设置 `S2_API_KEY` 或 `SEMANTIC_SCHOLAR_API_KEY`。请勿把密钥写进提问、代码或提交记录。

**某个数据库失败，其他结果还在吗？** 完成的查询会保留成功来源的结果。查看 `run.json` 中的 `status`。值为 `ok` 表示成功，`empty` 表示无匹配，`partial` 表示有警告或仅取得部分结果，`error` 表示失败。出现 HTTP 429 时等一段时间，再用 `--sources` 单独重试对应来源，并换一个输出目录。出现 `partial` 或 `error` 时，检索脚本会以状态码 2 退出。

假设上面的乳腺癌联合检索中只有 Semantic Scholar 返回 429，可以等限流缓解后再运行下面的命令。若仍受限，先使用其他来源的结果，并在报告中注明检索缺口。新目录只保存这次重试的结果，不会自动合并到上一轮。

```sh
python3 "$HOME/.agents/skills/bio-idea/scripts/search.py" "spatial transcriptomics" --and-term "breast cancer" --sources semanticscholar --limit 5 --out work/retry-01
```

**没有全文怎么办？** 先确认传入的是带 `PMC` 前缀的 PMCID，而非纯数字 PMID。检查 `lookup.json` 的 `errors`。如果接口没有开放正文，可按 DOI 到出版社或图书馆查阅。只读到摘要时应明确标注。

**能输入未公开课题吗？** 联网脚本会将检索词或编号发给所选服务，并在本地记录查询。请只使用公开概念和公开标识符，避免提交患者信息、内部文件或未公开的研究细节。

**如何更新？** 使用 Git 安装且没有本地改动时，可运行以下命令。ZIP 安装可重新下载并保留原有修改。

```sh
git -C "$HOME/.agents/skills/bio-idea" pull --ff-only
```

更新后可重新运行 `bio.py check`。若进阶依赖发生变化，再运行 `bio.py setup`。

## 来源和许可

感谢 Anthropic、Orchestra Research、AIPOCH、K-Dense 和 Microsoft ResearchStudio。各上游组件保留各自的许可声明。可在[第三方来源和修改说明](THIRD_PARTY_NOTICES.md)查看固定版本、原仓库、许可证和适配范围。每个模块的入口改为 `GUIDE.md`，因此安装后只会注册一个 `$bio-idea`。

[数据库调用指南](references/databases.md) · [模块调用说明](references/modules.md) · [文件校验清单](modules/manifest.json) · [离线测试](tests/test_bundle.py)

## 反馈与贡献

遇到检索问题时，请提供公开查询词或数据集编号、来源名称和报错摘要。请勿粘贴密钥、未发表课题或患者资料。 [反馈问题](https://github.com/yybscjh123/bio-idea/issues/new/choose) · [本地检查与贡献说明](.github/CONTRIBUTING.md) · [自动检查记录](https://github.com/yybscjh123/bio-idea/actions/workflows/checks.yml)
