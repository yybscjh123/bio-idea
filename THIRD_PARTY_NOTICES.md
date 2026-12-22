# 内置研究模块及来源

每行链接对应本次集成使用的上游提交。七个研究模块与一个内部检索组件随仓库分发，各自沿用原许可。上游作者没有为本项目背书。

| 模块 | 上游目录及固定版本 | 随附许可 |
|---|---|---|
| [scientific-problem-selection](modules/scientific-problem-selection/GUIDE.md) | [anthropics/knowledge-work-plugins @ cda82fc85](https://github.com/anthropics/knowledge-work-plugins/tree/cda82fc853026cda5cfac488ea6d931cf5c89859/bio-research/skills/scientific-problem-selection) | [插件许可](modules/scientific-problem-selection/UPSTREAM-bio-research-LICENSE) · [Apache-2.0](modules/scientific-problem-selection/LICENSE.txt) |
| [creative-thinking-for-research](modules/creative-thinking-for-research/GUIDE.md) | [Orchestra-Research/AI-Research-SKILLs @ 773a52944](https://github.com/Orchestra-Research/AI-Research-SKILLs/tree/773a52944ba4747a18bd4ae9ade53fff041adcbc/21-research-ideation/creative-thinking-for-research) | [MIT](modules/creative-thinking-for-research/UPSTREAM-LICENSE) |
| [medical-research-gap-finder](modules/medical-research-gap-finder/GUIDE.md) | [aipoch/medical-research-skills @ e12621d6a](https://github.com/aipoch/medical-research-skills/tree/e12621d6a3bdc8ef2def65d467bcf0590cbf761a/awesome-med-research-skills/Evidence%20Insight/medical-research-gap-finder) | [MIT](modules/medical-research-gap-finder/UPSTREAM-LICENSE) |
| [hypothesis-generation](modules/hypothesis-generation/GUIDE.md) | [K-Dense-AI/scientific-agent-skills @ e4e38c161](https://github.com/K-Dense-AI/scientific-agent-skills/tree/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/hypothesis-generation) | [MIT](modules/hypothesis-generation/UPSTREAM-LICENSE.md) |
| [scientific-brainstorming](modules/scientific-brainstorming/GUIDE.md) | [K-Dense-AI/scientific-agent-skills @ e4e38c161](https://github.com/K-Dense-AI/scientific-agent-skills/tree/e4e38c16181e688f379e7fbe287a9fae882b447d/skills/scientific-brainstorming) | [MIT](modules/scientific-brainstorming/UPSTREAM-LICENSE.md) |
| [idea-spark](modules/idea-spark/GUIDE.md) | [microsoft/ResearchStudio @ 2606133fa](https://github.com/microsoft/ResearchStudio/tree/2606133fa22155c4ee521fff14110c3c36ec9872/ResearchStudio-Idea/skills/idea_spark) | [MIT](modules/idea-spark/UPSTREAM-LICENSE) |
| [paper-search](modules/paper-search/GUIDE.md) | [microsoft/ResearchStudio @ 2606133fa](https://github.com/microsoft/ResearchStudio/tree/2606133fa22155c4ee521fff14110c3c36ec9872/ResearchStudio-Idea/skills/paper_search) | [MIT](modules/paper-search/UPSTREAM-LICENSE) |
| [scoop-check](modules/scoop-check/GUIDE.md) | [microsoft/ResearchStudio @ 2606133fa](https://github.com/microsoft/ResearchStudio/tree/2606133fa22155c4ee521fff14110c3c36ec9872/ResearchStudio-Idea/skills/scoop_check) | [MIT](modules/scoop-check/UPSTREAM-LICENSE) |

## 集成说明

- 将各上游入口从 `SKILL.md` 改名为 `GUIDE.md`，原有子目录保持相对结构。模块目录统一使用连字符。未打包 AIPOCH 的历史评测报告。
- Microsoft 的 Paper Search 作为内部依赖提供。调整 Scoop Check 和 Paper Search 的路径与报告约束，限制 PDF 下载脚本的输出文件名、协议和覆盖行为。
- Microsoft 的 Idea Spark 和 Paper Search 使用显式环境变量，停用向上扫描 .env。修正内部文档链接并更新安装指南、OpenReview 匿名探测、PyMuPDF 导入和相关提示。
- [模块清单](modules/manifest.json) 记录上游版本和本项目分发文件的 SHA-256，校验时统一换行符。宿主适配见[使用说明](references/modules.md)。
