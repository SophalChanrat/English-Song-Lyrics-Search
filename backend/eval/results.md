# EV-03: search method comparison

30 test queries (`backend/eval/queries.json`) on 20,000 songs.

| Method | MRR | Success@10 | MRR exact | MRR changed | MRR missing |
|---|---|---|---|---|---|
| Boolean | 0.633 | 0.667 | 0.950 | 0.000 | 0.950 |
| TF-IDF | 0.294 | 0.367 | 0.421 | 0.168 | 0.292 |
