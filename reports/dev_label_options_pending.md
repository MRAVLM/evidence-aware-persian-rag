# DEV annotation decision — alternatives only, not applied

> **SUPERSEDED, 2026-12-11:** the author explicitly selected B. Only the 60 authorised
> `human_label` cells were cleared; no annotation identity/note/status field was changed.
> Limitations (vi) and README were updated. See `reports/option_b_2026-12-11.md` and
> `results/final_revision_2026-12-11/option_b_v1/annotation_changes.json`.
> The alternatives and earlier pending-state statements below are retained as history.

No `human_label`, `annotator_id`, annotation note or annotation-status file was changed.
The current manuscript's Limitations (vi) is unchanged pending the user's decision.
Neither alternative is an assertion made by this audit.

## A — retain cells, only after the author confirms authorship

> The 15 DEV review candidates were labelled by the author; the 19 TEST candidates
> and all second-coder sheets remain unlabelled. The strict/lenient sensitivity
> analysis uses a textual rule and reads no review label. No inter-annotator
> agreement is claimed.

TeX replacement for the two current provenance sentences in Limitations (vi):

```tex
The 15 DEV review candidates were labelled by the author; the 19 TEST candidates
and all second-coder sheets remain unlabelled. The strict/lenient sensitivity
analysis reads no review label. No inter-annotator agreement is claimed.
```

Applying A requires the user's confirmation, not copying suggestions into cells.

## B — empty review cells, only after explicit authorisation

> The 34 review candidates await annotation; no human review labels or
> inter-annotator agreement are available. The strict/lenient sensitivity analysis
> uses a textual rule and reads no review label.

TeX replacement, without a provenance discussion:

```tex
The 34 review candidates await annotation; no human review labels or
inter-annotator agreement are available. The strict/lenient sensitivity analysis
reads no review label.
```

If B is selected, first back up and inventory all copies of the DEV review cells,
then clear only the authorised review fields consistently. Record each old/new
file hash and its effects on historical integrity checks. No such clearing has
been performed. The dataset's answerable/IE construction labels are unrelated
and must not be cleared.
