# EV-03: search method comparison

30 test queries (`backend/eval/queries.json`, 10 exact, 10 with one word changed, 10 with one word missing) on 20,000 songs. Each query has exactly one relevant song.
Same tokenizer as the website (`app/tokenizer.py`: stop words removed, Porter stemming). BM25: k1 = 1.5, b = 0.75, field weights {'lyrics': 1.0, 'title': 2.0, 'artist': 2.0}.

| Method | MAP (= MRR) | Recall@10 | NDCG@10 | MRR exact | MRR changed | MRR missing |
|---|---|---|---|---|---|---|
| Boolean | 0.662 | 0.767 | 0.688 | 0.833 | 0.251 | 0.900 |
| TF-IDF | 0.201 | 0.333 | 0.224 | 0.206 | 0.149 | 0.248 |
| BM25 | 0.348 | 0.533 | 0.382 | 0.377 | 0.229 | 0.438 |

With one relevant song at rank r: Average Precision = 1/r, so MAP equals MRR; Recall@k is 1 if r <= k;
NDCG@k = 1/log2(r + 1) (binary relevance, IDCG = 1). Precision@10 is Recall@10 / 10, so it is left out.
