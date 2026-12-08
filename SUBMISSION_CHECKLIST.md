# Submission checklist

Every line below was read from this working copy on 2026-12-08, not asserted from an
earlier build. Re-run the command in the right-hand column to reproduce it.

| Item | State | Evidence / command |
|---|---|---|
| Final PDF | 6 pages, 171,271 bytes (12 commits on `main`), `md5 508a2bbc86fceccc0303a64c3aec79bb` | `cd paper && ../.tmpbuild/msvc/tectonic.exe -o . paper_en_ieee.tex` |
| PDF text hash | `sha256 69435c72cd7c4c55e01a2aea57ac45bff84d4dbe8e2ee14f0fd2d322942eb178` (35,052 characters) | `pdftotext -enc UTF-8 paper/paper_en_ieee.pdf - \| sha256sum` |
| Layout | 0 overfull boxes, 0 missing characters | `grep -c Overfull paper/paper_en_ieee.log` |
| Fonts | 7 faces, all embedded (`/FontFile*`); Termes 99.6 % of 29,142 characters, Amiri 31 glyphs on page 2 only | `cd paper && python ../src/audit_pdf_fonts.py` |
| Public repository | `https://github.com/MRAVLM/evidence-aware-persian-rag`, `main` | the paper's release sentence points there |
| History | rewritten locally with `git filter-repo`; `scripts/find_problems.py`, `scripts/fix_q4.py` and `research_info_form.md` appear in no commit | `git log --all --oneline -- scripts/find_problems.py scripts/fix_q4.py research_info_form.md` (empty) |
| History scan | no absolute user path, key or token in any commit; `password`/`secret` hits are corpus text | `git rev-list --all \| while read c; do git grep -l -iE "C:\\\\Users\|api[_-]?key\|token\|secret\|password" $c; done` |
| Licences | MIT for code (`LICENSE`), CC BY-SA 4.0 for data (`DATA_LICENSE`) | both files are in the tree |
| Corpus provenance | records carry `title` and `doc_id` only; no `oldid`, no download date, stated as such | `README.md` -> "Corpus provenance (incomplete by design)" |
| Human labels | **not supplied.** 34 candidates carry model suggestions in `model_suggested_label`; `human_label` is empty | `results/measurement_revision_v1/annotation/*_B_canonical_plus_extra.csv` |
| Strict vs lenient | computed from the text rule; B 0.8963 -> 0.9556 UAR, C 0.1778 unchanged | `python -m src.strict_lenient --labels suggested` |
| Strict rule stated as a rule | Section III-D calls strict abstention a textual rule (the refusal must constitute the entire output) and not human judgment; Limitations (vi) says the 34 flagged outputs await human labels, so the split is rule-based | `grep -n "textual rule" paper/paper_en_ieee.tex` |
| Strict paired gain | `+0.7778` in every seed at 0.2778-0.3111 less coverage | `results/measurement_revision_v1/paired_C_vs_B_strict.csv` |
| Numbers vs artifacts | 73/73 headline numbers recomputed | `python src/verify_numbers.py` |
| Tables vs artifacts | 119/119 printed cells agree | `python src/check_tables.py` |
| Table I definition | agree | `python src/check_table1.py` |
| Unit tests | 17 pass, 1 skipped (the semantic DEV test needs `HUMAN_DEV_LABELS`) | `python -m unittest discover -s tests` |
| Stage ledger | `stage_status.csv` equals the generator | `python -c "from src.measurement_delivery import STAGE_STATUS"` |
| Push | **not done.** `origin` is configured and `main` tracks `origin/main`, but the tracking ref reads `gone` because no fetch has run since the rewrite; remote `main` is still `39ada9d69d16548a446c065bd1e60f18d9f75977`, the pre-rewrite history, which now shares no commit with the local `main` | `git branch -vv`; `git ls-remote origin main` |
| Push command, when authorised | `git push --force-with-lease=refs/heads/main:39ada9d69d16548a446c065bd1e60f18d9f75977 -u origin main` | the lease SHA is the remote's current value, so the push aborts if anyone else moved `main` |

A plain `git fetch` was deliberately not run: it would recreate `refs/remotes/origin/main`
pointing at the pre-rewrite history and re-import into this clone the very commits
`git filter-repo` removed, so the history scan above would stop holding. The lease SHA above
is read from `git ls-remote`, which needs no objects.

## Deliberately not claimed

- Human labels: the 34 candidate outputs have none; every reported number is either the
  shipped rule or the label-free strict rule.
- End-to-end latency and peak memory for C as one process, and the gate's own feature
  time: the embedding matrices were unavailable.
- H4 in full: it is reported as untested for the whole gate.
- Development seeds 2 and 3: the files are absent from the archive and were not invented.
- Byte-exact corpus reproduction: the records carry no `oldid` or download date.
