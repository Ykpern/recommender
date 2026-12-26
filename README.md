# Content-Based Recommender

[![Tests](https://github.com/Ykpern/recommender/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/recommender/actions/workflows/tests.yml)

This content-based recommender demonstrates the trade-off between finding relevant items and repeatedly suggesting nearly identical ones. It uses plain tags so the scoring mechanism remains understandable.

## How it works

The model uses cosine similarity of tag count vectors. The evaluation excludes previously seen items and measures relevance and catalog coverage. The diversity ranker iteratively selects a high-scoring candidate while penalizing its maximum tag similarity to items already selected.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/recommender.git
cd recommender
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`catalog` provides titles and tags; profiles contain interest tags, `seen` and `relevant` titles, and `k` controls the requested result count.

| Field | Shape in the fixture |
| --- | --- |
| `k` | integer |
| `catalog` | array (3 items; object) |
| `profiles` | array (2 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "k": 2,
  "catalog": [
    {
      "title": "Python",
      "tags": [
        "python",
        "backend"
      ]
    },
    {
      "title": "Cloud",
      "tags": [
        "cloud",
        "devops"
      ]
    },
    {
      "title": "Security",
      "tags": [
        "security"
      ]
    }
  ],
  "profiles": [
    {
      "id": "a",
      "tags": [
        "python"
      ],
      "seen": [],
      "relevant": [
        "Python"
      ]
    },
    {
      "id": "b",
      "tags": [
        "cloud"
      ],
      "seen": [
        "Python"
      ],
      "relevant": [
        "Cloud"
      ]
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `mean_precision` | Core precision on supplied relevance labels | `0.5` |
| `catalog_coverage` | Core catalog coverage | `1.0` |
| `engineering_analysis.profiles` | Diversity-ranked recommendations | 2 items; first: `{"profile": "a", "recommendations": ["Python", "Security"], "hits": 1}` |

The `engineering_analysis` section comes from `diversity_ranking.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add two catalog entries with matching tags and compare the original ranking to the diversity-aware result.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`recommendation_model.py`](recommendation_model.py) | Score cosine similarity. |
| [`recommendation_evaluation.py`](recommendation_evaluation.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`diversity_ranking.py`](diversity_ranking.py) | Rerank for relevance and diversity. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Identical vectors, empty vectors and expected ranking.

The scenario and `diversity_ranking.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_diversity_ranking.py`](test_diversity_ranking.py) pins the following sample expectations (excerpt):

```python
self.assertNotIn('Python', report['profiles'][1]['recommendations'])
self.assertGreater(report['coverage'], 0)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_recommendation_model.py
python test_recommendation_evaluation.py
python test_server.py
python test_diversity_ranking.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

There are no actual user interactions, collaborative filtering, personalized accounts or long-term evaluation.

A natural next step would be to add filtering, user-item interaction data, evaluation metrics and scalable indexing.
