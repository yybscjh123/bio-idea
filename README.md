# bio-idea · 生物医学科研选题与文献检索

**从一个研究方向、一篇论文或一个公开数据集出发，判断前人做到了哪一步、现有数据能回答什么，以及下一步最值得验证什么。**

`bio-idea` 是一个中文 Agent Skill。装进 Codex 后，可以用中文提问，让它按任务选择检索来源、比较证据、提出可检验的假设。只想查论文或数据集时，也可以直接运行仓库里的 Python 脚本。

[安装与验证](#安装与验证) · [功能](#功能) · [八个数据来源](#八个数据来源) · [中文使用案例](#中文使用案例) · [命令行用法](#命令行用法) · [查看结果](#查看结果) · [常见问题](#常见问题)

## 安装与验证

### 1. 选择一种安装方式

#### 方式 A · 让 Codex 安装

复制下面这段话发给 Codex 即可。

> 请从 https://github.com/yybscjh123/bio-idea 安装 bio-idea。先检查本机是否已有同名技能，保留本地改动。将整个仓库安装到当前用户主目录下的 `.agents/skills/bio-idea`，确认能读到 SKILL.md。检查 Python 版本，再用内置脚本查询 GSE301720，告诉我是否成功、返回了几条样本记录和结果保存在哪里。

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

保留 `agents/`、`assets/`、`references/` 和 `scripts/`。如果只想在某个项目中使用，可将技能放在项目根目录的 `.agents/skills/bio-idea/`，两处选一处即可。详见 [Codex 技能目录说明](https://developers.openai.com/codex/skills/)。

### 2. 检查运行环境

- **选题和讨论**需要支持 Agent Skills 的 AI 工具。可以要求离线推理，待查新的内容会保留为假设。
- **实时检索**需要能运行 [Python 3.9 或更高版本](https://www.python.org/downloads/)，并能联网访问所选数据库。脚本只用 Python 标准库，无需安装第三方包、启动 MCP 服务或安装其他科研技能。
- macOS / Linux 可运行 `python3 --version`，Windows 可运行 `py -3 --version`。如果只有 `python` 命令，请用 `python --version` 确认版本。

### 3. 在 Codex 里试一次

在输入框选择 `$bio-idea`，或直接发送下面的问题。如果技能列表没有更新，重启 Codex 后再试。

> $bio-idea 请用内置脚本查 GEO 的 GSE301720。给出物种、样本记录数、原始链接和结果文件位置。不要下载表达矩阵。

用 [GSE301720 的 GEO 记录](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE301720) 做测试时，返回的是 **1 个数据集、8 条人类样本记录**。这里有两个不同的计数，`run.json` 里的 `retrieved` 为 1，`results.csv` 里的 `sample_records` 为 8。要判断有多少独立患者，还需要核对样本与个体的对应关系。

## 功能

| 你想解决的问题 | 可以要求它交付的结果 |
| --- | --- |
| 只有一个兴趣，怎样缩成一个课题？ | 一个具体的研究问题、可观测的差异、可用的公开数据和第一步检查 |
| 准备立项，怎样判断是否撞题？ | 最接近的研究、已有证据覆盖的部分、尚缺的比较，以及会推翻创新主张的反例 |
| 需要整理跨库检索结果 | 带来源、标识符、摘要和链接的候选表，附检索记录与失败提示 |
| 想追踪一篇论文 | 用 DOI 核对书目信息，查找后续引用它的论文，按 PMCID 尝试获取开放全文 |
| 找到一个 GEO 队列，能否用于研究？ | 物种、平台、样本标题、文件类型和关联论文线索，以及还需核实的分组、配对与批次信息 |
| 结果与预期不一致，下一步查什么？ | 多种可能解释、各自的预测、能区分解释的低成本检查，以及仍无法判断的情形 |

选题、比较假说和解读证据由 AI 按[发现问题](references/discover.md)、[核实证据](references/evidence.md)和[区分解释](references/test.md)三份指南完成。脚本负责检索、整理和保存记录。想了解任务如何分配，可直接阅读 [SKILL.md](SKILL.md)。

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

更多细节见[数据库调用指南](references/databases.md)。
