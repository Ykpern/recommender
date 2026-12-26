# Content-Based Recommender

This content-based recommender demonstrates the trade-off between finding relevant items and repeatedly suggesting nearly identical ones. It uses plain tags so the scoring mechanism remains understandable.

[![Tests](https://github.com/Ykpern/recommender/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/recommender/actions/workflows/tests.yml)

## Relevance is not coverage

Two profiles, each with one interest tag, and a three-item catalogue yield mean precision 0.5 and full catalogue coverage in the test fixture. Diversity reranking changes what appears together rather than treating the highest tag similarity as the only goal.

| Measurement | Result | Report field |
| --- | --- | --- |
| Core precision on supplied relevance labels | `0.5` | `mean_precision` |
| Core catalog coverage | `1.0` | `catalog_coverage` |
| Diversity-ranked recommendations | 2 items; first: `{"profile": "a", "recommendations": ["Python", "Security"], "hits": 1}` | `engineering_analysis.profiles` |

`catalog` provides titles and tags; profiles contain interest tags, `seen` and `relevant` titles, and `k` controls the requested result count.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `k`: integer; `catalog`: array (3 items; object); `profiles`: array (2 items; object).

## An explicit trade-off in the ranking

The model uses cosine similarity of tag count vectors. The evaluation excludes previously seen items and measures relevance and catalog coverage. The diversity ranker iteratively selects a high-scoring candidate while penalizing its maximum tag similarity to items already selected.

Cosine similarity scores profile relevance. The next selection also considers similarity to already selected items, so a diverse set need not be optimal on the relevance-only objective.

### Relevance and diversity reranking

The reranker successively selects an item using a relevance term and a similarity penalty for already selected items.

```mermaid
flowchart TD
    A["Catalog and user tags"] --> B["Exclude already seen titles"]
    B --> C{"Candidates remain and selection below k?"}
    C -->|No| J["Collect ranked titles and relevance hits"]
    C -->|Yes| D["Calculate cosine similarity to interests"]
    C -->|Yes| E["Calculate maximum similarity to selected items"]
    D --> F["Combine relevance and diversity terms"]
    E --> F
    F --> G["Choose best scored candidate"]
    G --> H["Append selection and remove candidate"]
    H --> C
    J --> K["Aggregate catalog coverage across profiles"]
```

## Interpretation limits

There are no actual user interactions, collaborative filtering, personalized accounts or long-term evaluation.

Further work: Add filtering, user-item interaction data, evaluation metrics and scalable indexing.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/recommender.git
cd recommender
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`recommendation_model.py`](recommendation_model.py) | Score cosine similarity | `similarity`, `recommend` |
| [`recommendation_evaluation.py`](recommendation_evaluation.py) | Recommendations and coverage (scenario orchestration) | `base_run`, `run` |
| [`diversity_ranking.py`](diversity_ranking.py) | Rerank for relevance and diversity | `rank`, `analyze` |

## Follow-up experiment

Add two catalog entries with matching tags and compare the original ranking to the diversity-aware result.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_diversity_ranking.py`](test_diversity_ranking.py) checks the sample invariants, including:

```python
self.assertNotIn('Python', report['profiles'][1]['recommendations'])
self.assertGreater(report['coverage'], 0)
```

Core checks: Identical vectors, empty vectors and expected ranking.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_recommendation_model.py
python test_recommendation_evaluation.py
python test_server.py
python test_diversity_ranking.py
python test_client.py
python test_batch_runner.py
```
