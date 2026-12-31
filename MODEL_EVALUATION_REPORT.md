# MiniLM smoke evaluation

Ten invented three-mention profiles from evaluate.py, one intended role each. M0 exact, M1 character TF-IDF, M2 MiniLM, M3 weighted MiniLM and M4 alias-first hybrid. Controls remove semantic matching, prerequisite expansion or role weights. Offline scoring uses top-one provisional credit only for comparison. The UI requires confirmation. No training was required. This small positive-only sample cannot measure real-world false positives, employment outcomes or superiority. The independent 60-profile study and user trials remain pending.

| Method | Link F1 | NDCG@5 | Gap coverage | Edge consistency |
|---|---|---|---|---|
| M0 | 0.776 | 0.863 | 1.000 | 0.596 |
| M1 | 0.929 | 0.900 | 1.000 | 0.634 |
| M2 | 0.983 | 1.000 | 1.000 | 0.650 |
| M3 | 0.983 | 1.000 | 1.000 | 0.650 |
| M4 | 1.000 | 1.000 | 1.000 | 1.000 |
| M4-no-semantic | 0.929 | 1.000 | 1.000 | 1.000 |
| M4-flat | 1.000 | 1.000 | 1.000 | 0.641 |
| M4-equal | 1.000 | 1.000 | 1.000 | 1.000 |
