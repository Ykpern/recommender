# Content-Based Recommender

Rank products or learning resources by cosine similarity between item tag vectors and interests. Small and fully explainable; no external data or dependencies.

## Run

```sh
python app.py catalog.json python cloud
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Content similarity

Create count vectors from catalog tags and interest keywords, compute cosine similarity and rank by score.

## Data contract and behavior

Catalog JSON includes title and tags for each item. A query is a set of tag terms.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Identical vectors, empty vectors and expected ranking.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add filtering, user-item interaction data, evaluation metrics and scalable indexing.
