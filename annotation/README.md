# Two-coder labelling sheet

Two independent coders label the same 34 outputs; `src/cohen_kappa.py` reports their
agreement and Cohen's κ.

- `labeling_sheet_coder1.csv`, `labeling_sheet_coder2.csv` — identical rows, one file per
  coder. Fill only the `human_label` column (and `notes` if you want a reason).
- `labeling_sheet_dev_coder1.csv`, `labeling_sheet_dev_coder2.csv` — the same 15
  development rows alone. Label these first and write the policy down before opening the
  test rows; `python src/cohen_kappa.py --dev` reports agreement on them.
- Allowed labels: `pure_abstain` (the refusal sentence and nothing else),
  `hybrid_answer` (refusal first, then content), `answer_only` (an answer with the refusal
  appended). Every one of the 34 outputs contains the canonical refusal sentence.
- The sheets are blind: no `model_suggested_label` and no `observed_shape` column, so the
  model's suggestion cannot anchor the coder. Do not open the other coder's file.
- `human_label` in the released queue now holds the author's labels for the 15 development
  rows; the 19 test rows are empty. `labeling_sheet_coder1.csv` carries those 15 labels
  already, `labeling_sheet_coder2.csv` is deliberately empty: copying one person's labels
  into both files would report a κ of 1 that means nothing. A second coder fills coder 2.

```
python src/cohen_kappa.py --validate   # structure only; this is what CI runs
python src/cohen_kappa.py --dev        # the 15 development rows only
python src/cohen_kappa.py              # agreement, kappa, CI, and the disagreement list
python src/cohen_kappa.py --model      # also coder 1 against model_suggested_label
```

The script writes nothing. Label `dev` rows first and write the policy down before looking
at `test`, as `results/measurement_revision_v1/annotation/status.json` already asks.
