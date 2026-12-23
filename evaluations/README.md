# RAG Evaluation Results

## Retrieval Experiments

Evaluated against 12 synthetic marketplace policy questions.

| Experiment | Precision | Recall | MRR |
|---|---:|---:|---:|
| Baseline (Top 3) | 27.78% | 75% | 0.7361 |
| Improved chunking (Top 3) | 27.78% | 75% | 0.7361 |
| Increased retrieval (Top 5) | 21.67% | 87.5% | 0.7694 |

## Generation Evaluation

- Generation model: Amazon Nova Lite
- Judge model: Amazon Nova Pro
- Correctness: 4.92/5
- Completeness: 4.86/5
- Groundedness: 4.92/5
- Citation accuracy: 4.92/5
- Average response latency: 1.43 seconds
- Average token consumption: 471 tokens
- Evaluation coverage: 12/12 questions

## Additional Experiments

- Metadata filtering improved policy targeting for listing diagnosis.
- Full-policy retrieval provided more complete context when
  the policy was known.
- Cross-encoder reranking did not consistently improve retrieval.
- Manual query rewriting improved average recall from 16.7%
  to 66.7% across three difficult questions.

## Architecture Decisions

- Retain section-based chunking and semantic search.
- Use metadata filtering when the relevant policy is known.
- Retrieve all four policy sections for targeted listing diagnosis.
- Keep cross-encoder reranking as an experimental component.
- Defer automated query rewriting.

## Automated Testing

All 48 application tests passed, covering database tools,
REST API endpoints, document ingestion, chunking,
semantic retrieval and metadata filtering.

## Limitations

- The evaluation dataset is small and synthetic.
- The LLM judge occasionally misses factual and citation errors.
- Query rewriting was manually tested on three development questions.
- Reranking was not evaluated across the full dataset.
- Integration tests depend on local PostgreSQL and ChromaDB data.
- Further evaluation is required before production deployment.