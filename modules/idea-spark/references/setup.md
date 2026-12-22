# Idea Spark in bio-idea

Use the [shared setup and launcher](../../../references/modules.md). The module root is
`modules/idea-spark`. The run directory is a fresh absolute path outside the installation.
The launcher uses a single optional virtual environment for the advanced connectors.
Use only variables explicitly supplied to the process. Parent .env files are not read.
Never store credentials inside this repository. PDF compilation and cloud illustrations
are optional and are not required for the Markdown deliverables.

| Key | Required for | How to get |
|---|---|---|
| `OPENREVIEW_USER` + `OPENREVIEW_PASS` | OpenReview connector at logged-in rate limits. Without them (or with rejected ones) the connector reads public submissions anonymously. | Free signup at https://openreview.net |
| `SEMANTICSCHOLAR_API_KEY` | Semantic Scholar connector at usable rate. Anonymous tier (~100 req/5min) hits 429 on Phase 0 multi-query batches; with key it's stable at 1 req/s. | Free apply at https://www.semanticscholar.org/product/api#api-key-form (≈24h review). Connector runs keyless without it (or with a rejected key), pacing 3 s and backing off on 429. |
| `OPENALEX_API_KEY` | Optional, premium rate. The keyless polite pool already works for typical Phase 0 load; a rejected key is dropped in-process. | Apply at openalex.org if you exceed polite limits. |

Verify the local connectors with `python3 scripts/bio.py run idea-spark run check_connectors`
from the repository root. This only tests local imports and script entry points.
Set IDEASPARK_DEFAULT_COMPUTE in the process environment to describe the actual
compute budget, or include it explicitly in the question.
