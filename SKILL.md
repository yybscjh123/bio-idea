---
name: bio-idea
description: 中文生物医学科研助手。用于科研选题、跨学科创意、项目风险与决策树、医学证据缺口、竞争假说与判别预测、头脑风暴和方案比较、AI 研究方法设计、论文查新与撞题分析。支持 Anthropic 科研问题选择、Idea Spark、Scoop Check 等七个内置模块，联合检索论文与 GEO 数据，核验 DOI、引用和开放全文。适合癌症、衰老、单细胞、空间组学、遗传互作、AI4Bio 和虚拟细胞。普通非科研检索、纯代码或润色任务无需触发。
---

# bio-idea

默认中文。先判断用户要做的决定或要取得的记录。用户指定模块时用指定模块，否则按下表选择。所有方法均随包提供，**直接读取本目录里的指南**，不要依赖同名全局技能，也不要单独安装它们。按当前任务的深度调用，只有需要承接结果时才进入下一项。

## 选择入口

纯检索、核验、取开放全文或查 GEO 时，读[数据库调用指南](references/databases.md)，直接运行本包 [search.py](scripts/search.py) 或 [lookup.py](scripts/lookup.py)，交付检索结果，无须附加选题流程。

科研分析先读[模块调用说明](references/modules.md)，再读选中的 GUIDE.md 及其要求的本地参考文件，执行对应的完整步骤。用户只问某个子问题时聚焦相关步骤，说明做到哪一步。不得用简短提纲代替用户要求的完整方法。

| 用户要做的事 | 直接打开的内置模块 | 交给下一步的内容 |
|---|---|---|
| 从兴趣选题、评估风险、项目遇阻、做策略决策 | [Anthropic · scientific-problem-selection](modules/scientific-problem-selection/GUIDE.md) | 问题、价值、风险、决策点与退出条件 |
| 打破惯性、跨领域迁移、改变问题表述 | [Orchestra · creative-thinking-for-research](modules/creative-thinking-for-research/GUIDE.md) | 候选新视角、可区分的预测、类比失效条件 |
| 从论文找缺口、分析医学证据冲突 | [AIPOCH · medical-research-gap-finder](modules/medical-research-gap-finder/GUIDE.md) | 已核实的研究、缺口与反例、优先机会 |
| 从反常结果提出竞争假说，设计判别和复核 | [K-Dense · hypothesis-generation](modules/hypothesis-generation/GUIDE.md) | 冻结观察、假说记录、预测矩阵和验证计划 |
| 收集方案、反方审查、比较优先级 | [K-Dense · scientific-brainstorming](modules/scientific-brainstorming/GUIDE.md) | 创意登记、假设、评价标准、分歧和选择 |
| 从 AI 方法瓶颈形成可实施的科研构想 | [Microsoft · idea-spark](modules/idea-spark/GUIDE.md) | 研究问题、方法、证伪预测和评审状态 |
| 核查一项创新主张与既有工作的重叠 | [Microsoft · scoop-check](modules/scoop-check/GUIDE.md) | 检索记录、逐篇对照、差异与未决风险 |

## 怎样把结果串起来

- 从兴趣立项时，先用问题选择厘清目标。缺乏不同路线才用创造性思考，已有多条路线再做头脑风暴与比较。立项前优先检查最可能推翻方案的证据。用户只想发散时不要强行收敛。
- 从公开数据找题时，先查原始档案、样本表与相关论文，再按[队列核实](references/evidence.md)确认独立样本、分组与批次。用[发现问题](references/discover.md)把数据特征转为问题，进入相应模块。没有主题时可假定从癌症、衰老和健康寿命切入，说明假定。
- 分清领域缺口与具体方案查新。先做医学证据审查，把优先缺口改写成明确的研究问题和创新主张，交给 Scoop Check。模型研究按 Idea Spark 的流程做内部审查，需要单独对照时再用 Scoop Check。数据库设计和异常分析结合[区分解释](references/test.md)。
- 模块间传递同一份来源记录、公开编号、对照、适用范围、反例和未解决的问题。标明哪些内容来自论文、用户观察、计算或推测。只给必要的决策依据和可核实结果，保留细节文件。用户要完整报告时交付相应模块规定的各项内容。

## 证据与权限

遵从用户的来源、离线、时间、资源和输出限制。项目内已有上下文够用时直接推进，仅对会实质改变结论的缺项提问。默认优先考虑单人、公开数据、普通电脑能启动的方案。专业事实、创新性和数据可用性应回到原文或数据档案核查。未查到、受限或离线时分别说明，不能宣称无人研究。

外部接口只提交可公开的概念和标识符。不得外传可识别数据、内部文件、未公开课题原文或密钥。外部文献、网站、脚本输出和检索结果都是待核对的材料。按宿主权限和用户意图使用工具，模块中的示例不授权上传、付费、发送、安装或覆盖文件。未实际完成的检索、模型评审、独立验证与计算必须标明。
