# 七个内置模块的调用说明

## 统一规则

将本项目的根目录记为 `BIO_IDEA_ROOT`。下文路径相对于它。模块指南里的 `references/`、`assets/`、`scripts/` 和 `SKILL_DIR` 均相对于当前模块目录。模块提到自身的 SKILL.md 时读取同目录的 GUIDE.md。原文若提到其他安装位置、全局技能、.env 或 install.sh，使用本页的入口。命令示例从项目工作目录运行，将变量换成实际路径。不要把输出写进技能目录。

先读用户指定模块的完整指南，按指南打开相应章节和模板。保留指南规定的输入、证据检查和交付结构，接口差异按下文处理。遇到原版需要的工具缺失，使用宿主等效工具或记录受限步骤。不要照抄示例数据、将模型记忆当成已验证来源、把同一上下文的多次生成称为独立评审，或输出内部推理过程。只对已完成的工作报告成功。

### 运行脚本

- `python3 "$BIO_IDEA_ROOT/scripts/bio.py" list` 列出本地指南。`check` 校验文件，不发网络请求。找不到模块时检查完整安装包，勿调用用户机器上的其他同名技能。
- 八库检索直接使用根目录的两个[数据库脚本](databases.md)。K-Dense 工具用 Python 3.11+ 标准库。两个微软工作流需要高级检索时，按 [README](../README.md#安装与验证) 使用同一份 Python 环境。运行 `bio.py python` 可查看当前选中的解释器。若没有环境和安装授权，说明缺失依赖，先做不依赖它的部分。
- 上游示例 `python scripts/工具名.py 参数` 可写为 `python3 "$BIO_IDEA_ROOT/scripts/bio.py" run 模块名 工具名 参数`。工具名不带后缀。调用器选择解释器、保留当前工作目录，转交脚本的退出码。需要自行启动其他进程时沿用同一个解释器。
- 日志、候选表、附件放到本轮独立目录。未提供任务清单工具时用文件记录进度。用可用的网页或全文工具代替 WebFetch。首轮使用公开检索词，各轮记录查询、实际覆盖、失败来源、版本、筛选依据及待核实事实。未获授权时不向外部模型、插件或云端服务发送材料。

## 选题与思考

### Anthropic · scientific-problem-selection

读[问题选择指南](../modules/scientific-problem-selection/GUIDE.md)。按用户输入进入新项目、排障或战略问题。已有答案不重复问。新项目依次用[启发](../modules/scientific-problem-selection/references/01-intuition-pumps.md)、[风险](../modules/scientific-problem-selection/references/02-risk-assessment.md)、[成功标准](../modules/scientific-problem-selection/references/03-optimization-function.md)和[固定与可变参数](../modules/scientific-problem-selection/references/04-parameter-strategy.md)。排障用[决策树](../modules/scientific-problem-selection/references/05-decision-tree.md)、[逆境预案](../modules/scientific-problem-selection/references/06-adversity-planning.md)和[问题反转](../modules/scientific-problem-selection/references/07-problem-inversion.md)。完整策略用[总框架](../modules/scientific-problem-selection/references/09-meta-framework.md)组织，并按[综合](../modules/scientific-problem-selection/references/08-integration-synthesis.md)交付。保留关键分支和改变方向的条件。

### Orchestra · creative-thinking-for-research

读[八种思考框架](../modules/creative-thinking-for-research/GUIDE.md)。先画出当前对象、约束和默认前提，根据阻塞点选择框架。完整发散时按指南的四阶段工作坊组织。迁移到生物医学时明确原领域与目标领域的变量对应、成立条件和失效例。保留真正改变假设的候选，交给头脑风暴或假说模块。

### AIPOCH · medical-research-gap-finder

读[缺口审查指南](../modules/medical-research-gap-finder/GUIDE.md)和该目录下的五份[参考标准](../modules/medical-research-gap-finder/references)。执行八步与 A–I 报告。先做实际检索。用 PubMed 锚定医学证据，用 Europe PMC 核实摘要或全文，其他来源按范围扩展。Google Scholar、Web of Science 等按可用性额外核查，未能访问必须披露覆盖缺口，不能写成已查。缺少充分证据时只给待核查候选与后续检索计划。区分缺少研究与缺少可区分解释的比较。

## 假说与方案评估

### K-Dense · hypothesis-generation

读[假说指南](../modules/hypothesis-generation/GUIDE.md)，按其 12 步处理观察、对照和替代解释。需结构化交付时复制相关[模板](../modules/hypothesis-generation/assets)至工作目录，替换全部示例值。按[字段规范](../modules/hypothesis-generation/references/tool_reference.md)检查记录、预测、测量、证据台账、对照和因果措辞，按需生成预注册草案。结构校验通过不代表科学假说成立。示例命令检查一个已填写的记录。

```sh
python3 "$BIO_IDEA_ROOT/scripts/bio.py" run hypothesis-generation validate_hypothesis_schema record.json
```

### K-Dense · scientific-brainstorming

读[头脑风暴指南](../modules/scientific-brainstorming/GUIDE.md)，按其十步引导范围界定、独立提案、聚类、反方审查、决策和留档。先区分真实参与者与模拟视角。使用 `session_scaffold` 建表、`validate_register` 校验。若有明确标准和权重，再按[矩阵格式](../modules/scientific-brainstorming/references/idea_evaluation.md)运行 `evaluate_matrix`，报告权重变化是否改变排序。不得代替用户虚构参与者、共识或权重。

## 方法设计与查新

### Microsoft · idea-spark

读[方法设计指南](../modules/idea-spark/GUIDE.md)和[宿主运行手册](../modules/idea-spark/references/host-runbook.md)。用独立的绝对路径作为 RUN_DIR，首次运行用全新目录。含有用户实际资源预算时一起传达。只传入适合公开检索的问题描述。

```sh
python3 "$BIO_IDEA_ROOT/scripts/bio.py" run idea-spark run next --dir "$RUN_DIR" --query "Benchmark robustness under dataset shift"
```

`next` 只报告下一步。核对指令与路径后用同一调用器转交实际子命令，例如 `quality_init`，再执行 `next --dir "$RUN_DIR"`。不要把输出直接交给 shell。每次按版本和请求编号处理全部输入、结果与回执。需要文献时按[检索手册](../modules/idea-spark/references/retrieval-runbook.md)执行。质量检查按[评审流程](../modules/idea-spark/references/quality-flow.md)处理，阶段间保留失败和重试记录。

完整生成与独立评审需要宿主支持并允许隔离上下文。缺失时标明最后完成的阶段与待做评审，只交付可支持的分析，不伪造回执。不要自动使用外部付费绘图。需要 PDF 时核实 XeLaTeX 或 Tectonic，缺少时保留可用的文本产物。

### Microsoft · scoop-check

读[查新指南](../modules/scoop-check/GUIDE.md)。记录问题与创新主张的解释。按七步执行，四条比较轴贯穿检索、筛选、全文比对和增量判断。在空的工作子目录保存 step1.md 至 step7.md。原指南中的 CLAUDE_PROJECT_DIR 指这个输出目录。

第二步读取同包的 [Paper Search](../modules/paper-search/GUIDE.md)，无需另装。按研究问题、宽领域、机制特征生成三组检索语句。用下列形式分轮查询，替换词组、时间和来源，跨轮保留出处并去重。不要把备选模型记忆混进已验证文献。生物医学查新还要按需使用八库检索补充疾病、同义词和队列编号。

```sh
python3 "$BIO_IDEA_ROOT/scripts/bio.py" run paper-search search_papers --query "spatial transcriptomics" --start-year 2021 --end-year 2026 --sources open_alex crossref --max-papers 5 --json hits.json
```

第五步可优先读取 Europe PMC 的开放 XML。原版 PDF 辅助脚本需要 Bash、file、curl 或 wget 和文本提取器。只使用核实过的公开 HTTPS 论文链接和简单的文件名，在新的工作目录运行 `bio.py run scoop-check fetch_paper "$PDF_URL" paper01`，文件进入当前目录的 papers/。若无法取得全文，明确标记摘要级证据。逐篇标明支持或削弱主张的具体位置，不能从零命中推断创新成立。
