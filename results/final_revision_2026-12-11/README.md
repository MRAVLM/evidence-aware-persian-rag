# Current build and historical artifacts

The current PDF identity, extracted text, 60-cell byte audit and checks are under `option_b_v1/`.
`live_alignment_v2/` is the preceding build and remains unchanged as historical evidence.
The root-level `final_identity.json`, text excerpts and reviewer report describe the
earlier build and are retained as historical audit evidence, not the current PDF.

Machine paths in the three release-result folders were replaced with `<ROOT>`.
Consequently, affected files are explicitly redacted copies of earlier records,
not byte-original command logs. `live_alignment_v2/path_redaction_log.json` records
each affected path, old/new SHA256 and references from earlier hash records. Original
records are retained in the external pre-edit backup. `<ROOT>` is a redaction token
for repository/user-home prefixes, not a portable executable search path.

Numeric result files and live predictions/embeddings remain unchanged. The author selected
option B: only `human_label` in the same 15 DEV rows across four CSV copies was cleared.
`option_b_v1/annotation_changes.json` proves all other bytes unchanged against the recorded
backup. The original historical hash manifest is preserved: its assertion now flags the two
previously changed documents plus the two DEV CSVs (187/191 unchanged; supplement 28/29).
Raw public-history matches and actual backups remain outside the repository and staging plan.
