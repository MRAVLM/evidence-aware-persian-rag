# Preservation check and a concurrent-workspace observation

The strict whole-project check (`python -B research_audit_2026-12-13_v2/audit_tools.py preservation`)
was run after all work. Its raw result is `reports/preservation_check.json`.

- 1228 research files were in the initial snapshot (including untracked evidence; model folders,
  archives and build caches are inventory-only).
- **0 files changed or deleted.**
- Git `HEAD`, `.git/config`, `.git/index` and `git status` are unchanged.
- The check exits non-zero because 34 **new** files appeared during this session inside the
  earlier audit folder `research_audit_2026-12-12_v1/` (for example `bibliography_sources/`,
  `build_v1/page_previews/`, `build_v1/paper_en_ieee.extracted.txt`). This session did not create,
  edit or delete them, and it did not touch that folder. No new file appeared under `revised/` or
  any other research directory.

The strict tool treats any new project file as a failure by design; it is not weakened here.
Read narrowly, the original research repository is unchanged, while a concurrent process or
session appears to have continued work in the older audit folder. Nothing in that folder is used
as evidence in this package, and no file there was modified or removed by this audit.
