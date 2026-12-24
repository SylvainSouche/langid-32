> Archived on 24 December 2026, unchanged except for its links. It describes the project as it was then; for today, see the [documentation](../../../README.md).

# Threshold budget sweep (test split)

Thresholds re-tuned on validation at each budget, then the test split scored once per budget.

| Validation false-positive budget | Route | Exact match | Worst detection | Worst false-positive rate | en / nb / nn / da detection | 2-lang mix | 5-lang mix |
|---|---|---:|---:|---:|---|---:|---:|
| 0.1% | A1 | 95.1% | 82.2% | 0.17% | 94 / 82 / 92 / 94% | 89% | 78% |
| 0.2% | A1 | 94.4% | 85.2% | 0.23% | 96 / 85 / 93 / 95% | 92% | 82% |
| 0.5% | A1 | 91.9% | 91.2% | 0.55% | 98 / 91 / 96 / 98% | 94% | 85% |
| 1.0% | A1 | 89.1% | 93.7% | 1.08% | 99 / 94 / 97 / 99% | 95% | 87% |
| 0.1% | A2 | 96.2% | 83.8% | 0.13% | 98 / 84 / 93 / 96% | 88% | 56% |
| 0.2% | A2 | 95.0% | 89.0% | 0.24% | 99 / 89 / 95 / 97% | 91% | 66% |
| 0.5% | A2 | 91.7% | 94.1% | 0.56% | 99 / 94 / 97 / 98% | 94% | 78% |
| 1.0% | A2 | 87.2% | 96.3% | 1.10% | 100 / 96 / 98 / 99% | 95% | 84% |
