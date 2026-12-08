# Strict vs lenient, test split, 34 labels read (0 human, 34 model-suggested)

| system | definition | UAR % | abst. recall % | coverage % | answered IE (of 90) | answered answerable (of 90) |
|---|---|---|---|---|---|---|
| A | lenient_detector | 99.6 ± 0.6 | 0.4 ± 0.6 | 100.0 ± 0.0 | 90 | 90 |
| A | strict_rule | 100.0 ± 0.0 | 0.0 ± 0.0 | 100.0 ± 0.0 | 90 | 90 |
| A | strict_labels | 99.3 ± 1.3 | 0.7 ± 1.3 | 100.0 ± 0.0 | 89 | 90 |
| B | lenient_detector | 89.6 ± 0.6 | 10.4 ± 0.6 | 95.9 ± 4.2 | 81 | 86 |
| B | strict_rule | 95.6 ± 0.0 | 4.4 ± 0.0 | 98.9 ± 1.9 | 86 | 89 |
| B | strict_labels | 94.1 ± 1.7 | 5.9 ± 1.7 | 98.1 ± 2.3 | 85 | 88 |
| C | lenient_detector | 17.8 ± 0.0 | 82.2 ± 0.0 | 68.9 ± 0.0 | 16 | 62 |
| C | strict_rule | 17.8 ± 0.0 | 82.2 ± 0.0 | 68.9 ± 0.0 | 16 | 62 |
| C | strict_labels | 21.1 ± 1.1 | 78.9 ± 1.1 | 69.3 ± 0.6 | 19 | 62 |
