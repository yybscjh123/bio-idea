# 文献和数据接口

用 Python 3.9 或更高版本，无需安装依赖。设 `SKILL_DIR` 为本技能的绝对路径。输出指向当前研究项目内的新目录，每次保留独立记录。只提交可公开的短语或编号。不得发送患者资料、未公开的课题原文、附件或凭据。

## 由问题选入口

- 生物医学问题先用 pubmed、europepmc，扩展到 openalex、semanticscholar 和 crossref。需要查新时加入相关预印本来源，公开数据可行性另查 geo。全库请求用 all。
- 中英文问题提炼成英文概念，每个短语用一个参数。不同叫法分轮检索，避免把整句问题当作一个精确短语。可按具体主题添加 `--and-term`。初筛少取，确认方向再扩展。结果限每库 1 至 50 条，默认 5 条，属于候选样本。系统综述仍需专用检索式、分页及独立筛选。不要把样本内筛年份当成数据库日期过滤。
- 核对具体 DOI、看引用或按 PMCID 获取开放全文用 lookup.py。需要核对一个 GEO Series 时直接传 GSE 编号。用户禁止上网时不运行接口。

```bash
python3 "$SKILL_DIR/scripts/search.py" "spatial transcriptomics" --and-term "breast cancer" --sources all --limit 5 --raw --out work/search-01
python3 "$SKILL_DIR/scripts/search.py" "synthetic lethality" --sources pubmed,europepmc,openalex --limit 10 --out work/search-02
python3 "$SKILL_DIR/scripts/search.py" GSE301720 --out work/geo-01
python3 "$SKILL_DIR/scripts/lookup.py" 10.1038/s41586-021-03634-9 --citing 3 --out work/doi-01
python3 "$SKILL_DIR/scripts/lookup.py" PMC13774932 --out work/text-01
```

## 来源与边界

| 参数 | 做什么 | 解读时注意 |
|---|---|---|
| pubmed | NCBI ESearch 和 EFetch，题名摘要短语、相关性顺序 | 核对 PMID、类型、摘要及原文 |
| europepmc | Europe PMC 题名摘要和可用的开放 XML | 部分记录仅有摘要或会议材料。取到正文后按章节核读 |
| openalex | Works 检索、参考文献 ID、被引数、按 DOI 查引用 | 检索可命中正文，引用数随时间变化 |
| semanticscholar | Graph 批量搜索按引用数排序，失败时尝试相关性搜索 | 可能偏向旧论文，429 表示限流。可选环境变量 S2_API_KEY 或 SEMANTIC_SCHOLAR_API_KEY |
| crossref | 主题检索取期刊文章，按 DOI 则核对原始登记 | 主题是宽松书目匹配，多个短语不保证严格同时命中 |
| biorxiv | 用 Europe PMC 预印本索引筛出 bioRxiv，再逐条查官方 API | 共享索引，可能漏掉刚发布的稿件。保留最新版本与发表 DOI |
| arxiv | Atom API 按短语查找和读取 arXiv ID | 不把预印本 DOI 与后续期刊 DOI 混为一条 |
| geo | NCBI GDS 中的 GSE，读取样本标题、物种、平台、文件类型与关联论文编号 | 记录数不等于独立个体数。未核实分组与文件之前只列为候选 |

## 检查与交付

1. 读取 run.json，逐库核对实际参数、UTC 时间、返回数、失败与重试。hits 的统计范围不同，不能相加。退出码 2 时先检查错误，保留成功结果，限流时等待后仅重试受影响的库。empty 表示查询成功但无记录。--raw 可保存原始响应。可通过 OPENALEX_API_KEY 提高限额，设置后跳过其原始响应落盘。不要把密钥写进命令或输出。
2. results.json 保留各来源的 records 与合并字段。results.csv 供表格查看。仅按同类的标准标识符或相同链接合并，标出同题名及标识冲突。不同轮次可导入 search.merge，传入所有 records 的扁平列表。逐项确认预印本和正式版关系、撤稿、重复队列及真实相关性。publication 仅表示普通书目记录，同行评审状态须另核。引用数分来源呈现。
3. lookup.json 记录 DOI、引用或全文核验状态。获取正文时以 article.xml 为准，body.txt 为阅读辅助。标注题录、已读摘要、已核全文及数据可用性的区别。将具体来源链接放在结论旁。未命中不能据此断言没有相关研究。
