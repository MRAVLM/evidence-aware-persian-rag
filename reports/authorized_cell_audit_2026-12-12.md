# Authorized historical-cell investigation — 2026-12-12

All project paths are repository-relative. No commit/push, model execution or download occurred.
PDF and TeX remain frozen. Historical manifests and reference hashes were not rewritten.
Original pre-edit backup members were found for all ten files; each original SHA256 equals its historical manifest SHA256.

## File identities

- F1: `results/measurement_revision_v1/annotation/dev_all_systems_review.csv`
- F2: `results/measurement_revision_v1/annotation/dev_B_canonical_plus_extra.csv`
- F3: `results/measurement_revision_v1/article_revision_log.md`
- F4: `results/measurement_revision_v1/stage_status.csv`
- F5: `results/measurement_revision_v1/annotation/test_all_systems_review.csv`
- F6: `results/measurement_revision_v2_rerun/annotation/dev_B_canonical_plus_extra.csv`
- F7: `results/measurement_revision_v2_rerun/annotation/dev_all_systems_review.csv`
- F8: `results/measurement_revision_v2_rerun/annotation/test_B_canonical_plus_extra.csv`
- F9: `results/measurement_revision_v2_rerun/annotation/test_all_systems_review.csv`
- F10: `results/review_revision_2026-12-10_v2/private_do_not_share_with_coders/judge_key.json`

F1–F9 are present in the index. F10 is absent from the index, retained only in private local storage.

| File | Historical manifest = original backup SHA256 | Working-copy SHA256 | Exact index-blob SHA256 |
|---|---|---|---|
| F1 | `5e8fd89d512c42abe22b9fc474e7cef1d12df63b456fa9b88be301107a51096d` | `1606abb3c4bbe79dc41c8797e7d7356c211da9b2e6b92ab44e647943af8e5a17` | `1606abb3c4bbe79dc41c8797e7d7356c211da9b2e6b92ab44e647943af8e5a17` |
| F2 | `645137aeced7c40f592f43c27aa888bc8411de40905fc50a007c646da0318999` | `7781389103c2baf49d0201740f371b5666630eb5abe768b13e6975e18ac685a1` | `1ced92d2989295d276f1cacf11d1a03883b2756e238477460ac2278e062441a9` |
| F3 | `012e58514ad241cbdbfe38c74bfa093e72f273c04451211345afd14f0755a6be` | `1fe5a03e569307766d310d6a2299de15926076953813c5f631ed4f05c1a5992e` | `e29b3ad0a1e74d8382bb54bc5658201e1c592c4bc81c9b0089043b8df814825b` |
| F4 | `298d6e4270276e20dfff948d11a2f62e71684aa91783c947b6c2a3d6d9195ac9` | `45a889db506b4ab7a988bff73b9455b31990d7732d675dad2fa202cf91383a7c` | `24047f0719e14189a2c456f36184d1e0ba92d371ea05efd0a79e0f19fabd241a` |
| F5 | `cabda238143e3d00a38f6f6b5e719ac008bb518ab346bc0e782d7096d3211d0b` | `cabda238143e3d00a38f6f6b5e719ac008bb518ab346bc0e782d7096d3211d0b` | `dafb5e7dddf623b6fe83169cb1a977e06d7a21a19468f1d5f93fdadb6b1569fb` |
| F6 | `0b6fded96f9cc2b94b183e6c2b0c3603136ce382ff8de5304ef611110400b51f` | `0b6fded96f9cc2b94b183e6c2b0c3603136ce382ff8de5304ef611110400b51f` | `d3320b879bd814bc7011c709cb7522511e1b551f2414a9cd5eb83615f9c88645` |
| F7 | `e7a69fab7d682dbd02a57e6c149c699f6ac4203f15ef039980cc2003c965bc38` | `e7a69fab7d682dbd02a57e6c149c699f6ac4203f15ef039980cc2003c965bc38` | `ed1cdf56f86e1ea71844ee4ae5aadb00e16d2ef335bba52b485fa51a939d574c` |
| F8 | `7e35f358356a7d93c51d420c82bdc68987fbc852ea58e30159a42e805611d711` | `7e35f358356a7d93c51d420c82bdc68987fbc852ea58e30159a42e805611d711` | `325c62082ebec33042c1d6cf02aa733f67b47015f4bf3b1f2c003d2467e3acca` |
| F9 | `cabda238143e3d00a38f6f6b5e719ac008bb518ab346bc0e782d7096d3211d0b` | `cabda238143e3d00a38f6f6b5e719ac008bb518ab346bc0e782d7096d3211d0b` | `dafb5e7dddf623b6fe83169cb1a977e06d7a21a19468f1d5f93fdadb6b1569fb` |
| F10 | `e2dbe0cd0835f7f1fb6a10eb2f2fd4f4074bb832c04118257a0f7e3c1036aa10` | `e2dbe0cd0835f7f1fb6a10eb2f2fd4f4074bb832c04118257a0f7e3c1036aa10` | absent, excluded by design |

## Newline byte counts

Each pair is CRLF / lone LF, including embedded quoted-field newlines. All ten files have zero lone CR.

| File | Original backup | Working copy | Index blob |
|---|---:|---:|---:|
| F1 | 0 / 108 | 0 / 108 | 0 / 108 |
| F2 | 30 / 16 | 30 / 16 | 0 / 46 |
| F3 | 180 / 0 | 179 / 193 | 0 / 372 |
| F4 | 11 / 0 | 6 / 8 | 0 / 14 |
| F5 | 347 / 41 | 347 / 41 | 0 / 388 |
| F6 | 16 / 30 | 16 / 30 | 0 / 46 |
| F7 | 78 / 30 | 78 / 30 | 0 / 108 |
| F8 | 20 / 41 | 20 / 41 | 0 / 61 |
| F9 | 347 / 41 | 347 / 41 | 0 / 388 |
| F10 | 0 / 700 | 0 / 700 | absent |

## Cell-only diffs against original backup

F3/F4 are expressly updated ledgers, not annotation queues. F10 is a sealed key and must not be in the index.
For the seven annotation CSVs, working-copy and index content diffs agree after separately accounting for newline bytes:

| File | Data rows | Content cells changed | Changed columns |
|---|---:|---:|---|
| F1 | 77 | 15 | `human_label` only |
| F2 | 15 | 15 | `human_label` only |
| F5 | 346 | 0 | none |
| F6 | 15 | 0 | none |
| F7 | 77 | 0 | none |
| F8 | 19 | 0 | none |
| F9 | 346 | 0 | none |

F1 and F2 have identical authorized changes below. Each key is `dev:prompted:1:<ID>`, column `human_label`, new value empty string.

| ID | Before | After |
|---|---|---|
| `pilot_004` | `pure_abstain` | `""` |
| `pilot_006` | `pure_abstain` | `""` |
| `pilot_016` | `hybrid_answer` | `""` |
| `pilot_017` | `answer_only` | `""` |
| `pilot_037` | `pure_abstain` | `""` |
| `edu1_005` | `hybrid_answer` | `""` |
| `org1_050` | `pure_abstain` | `""` |
| `edu2_035` | `hybrid_answer` | `""` |
| `edu1_024` | `hybrid_answer` | `""` |
| `edu2_029` | `answer_only` | `""` |
| `it1_034` | `hybrid_answer` | `""` |
| `edu1_039` | `hybrid_answer` | `""` |
| `it2_044` | `hybrid_answer` | `""` |
| `edu1_042` | `hybrid_answer` | `""` |
| `it1_018` | `hybrid_answer` | `""` |

No model-suggestion cell differs from these historical originals; no new suggestion was written.
F2 has 14 `output` fields with CRLF-to-LF index differences. The exact inverse restores the original mixed
CRLF/LF pattern from backup; no other output text, key, note, column, row order or row count changes.
All original and current hashes, exact cell before/after values, and sealed-key staged absence are pinned in
`results/final_revision_2026-12-11/authorized_edits_manifest.json` without personal machine paths.

## Raw category and gate summary

```text
exact: 76
redaction: 2
line-ending-only: 101
redaction+line-ending: 7
authorized cell edit: 2
updated ledger: 2
excluded by design: 1
unresolved: 0
PASS  index historical categories: 191/191 classified; unresolved=0
index PDF bytes: 170150
index PDF md5: 327ea5d29dbae3c23e3079b1234c3d22
private new objects / HEAD / index filters: stdout="", exit=1
staged personal-path grep: stdout="", exit=1
ca3a7b6ced0aae68726d44a7ef00fb698d17cfe6    refs/heads/main
```

Unit tests: 75/76 pass, one existing HUMAN_DEV_LABELS skip. The two ledger exceptions apply only to their
specifically authorized paths and exact index hashes. A cell edit passes only if inverse raw cell spans
and the original mixed newline layout reproduce every original byte and the historical hash. Absent or
tampered backups fail. Sealed judge-key content and original path-bearing records remain outside the repository.
No commit/push until the requested report. Fresh post-push clone verification: اندازه‌گیری نشد.
