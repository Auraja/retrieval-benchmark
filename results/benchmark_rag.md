# Hasil benchmark rag (2026-12-03T16:39:24)

Dokumen: 26. Model dense: `LazarusNLP/all-indo-e5-small-v4`.

## campuran (46 query, cakupan kata 66%)

| retriever | R@1 | R@3 | R@5 | MRR | nDCG@10 | ms/query |
|---|---:|---:|---:|---:|---:|---:|
| bm25 | 0.80 | 1.00 | 1.00 | 0.90 | 0.92 | 0.2 |
| bm25+chunk | 0.80 | 0.96 | 1.00 | 0.88 | 0.91 | 0.7 |
| dense | 0.74 | 0.89 | 0.93 | 0.82 | 0.86 | 34.0 |
| dense+chunk | 0.76 | 0.98 | 1.00 | 0.86 | 0.90 | 34.2 |
| hybrid | 0.87 | 0.96 | 0.98 | 0.92 | 0.94 | 34.6 |
| hybrid+chunk | 0.89 | 1.00 | 1.00 | 0.95 | 0.96 | 34.3 |
| bm25+rerank | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 2817.6 |
| hybrid+chunk+rerank | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 2959.3 |
