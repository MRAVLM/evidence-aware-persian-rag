# Submission checklist

Every line below was read from this working copy on 2026-12-08, not asserted from an
earlier build. Re-run the command in the right-hand column to reproduce it.

## Ready to submit

- [x] **Final PDF** — 6 pages, 171,160 bytes, `md5 d906499d8f1f70c15a0c32a65e5d7c4e`,
      text `sha256 91818563f73af576cbc17e0eb22bc3754cca87fc29fefb81be888ed716baf02c`
- [x] **Public repository with clean history** — `main` on the public repository serves
      the rewritten history (first pushed 2026-12-08 as a forced update, later commits are
      fast-forwards); the three paths that had to go appear in no commit and return 404 on
      the remote
- [x] **Licences** — MIT for code (`LICENSE`), CC BY-SA 4.0 for data (`DATA_LICENSE`)
- [x] **The 34 flagged rows carry corrected labels** — dev #7 (`org1_050`) `pure_abstain`,
      test #5 (`org2_044`, seed 1) `hybrid_answer`; the 15 development rows now carry the
      author's labels in `human_label`, the 19 test rows are still empty
- [x] **Strict/lenient computed** — from the text rule, no label read: B 0.8963 -> 0.9556 UAR,
      C 0.1778 unchanged, paired gain `+0.7778` in every seed
- [x] **All checks pass** — 73/73 numbers, 119/119 table cells, Table I definition agree,
      17 unit tests pass (1 skipped), labelling sheets intact
- [x] **The checks run themselves** — `.github/workflows/checks.yml` repeats those five
      commands on every push, so the counts above are reproducible without this machine
- [x] **Ready to send** — pushed to the public repository on 2026-12-08 with the author's
      authorisation; the PDF in the repository is the one hashed above
- [x] **Push command recorded** — printed in full under "Push" below, together with its
      receipt and the remote state it produced

## Details

| Item | State | Evidence / command |
|---|---|---|
| Final PDF | 6 pages, 171,160 bytes, `md5 d906499d8f1f70c15a0c32a65e5d7c4e` | `cd paper && ../.tmpbuild/msvc/tectonic.exe -o . paper_en_ieee.tex` |
| PDF text hash | `sha256 91818563f73af576cbc17e0eb22bc3754cca87fc29fefb81be888ed716baf02c` (35,913 bytes of extracted text) | `pdftotext -enc UTF-8 paper/paper_en_ieee.pdf - \| sha256sum` |
| Layout | 0 overfull boxes, 0 missing characters | `grep -c Overfull paper/paper_en_ieee.log` |
| Fonts | 7 faces, all embedded (`/FontFile*`); Termes 99.6 % of 29,142 characters, Amiri 31 glyphs on page 2 only | `cd paper && python ../src/audit_pdf_fonts.py` |
| Figures | one figure label (`fig:risk`), referenced twice; no reference to a Fig. 2 or Fig. 3 | `grep -o '\ref{fig:[^}]*}' paper/paper_en_ieee.tex` |
| Public repository | `https://github.com/MRAVLM/evidence-aware-persian-rag`, `main` | the paper's release sentence points there |
| History | rewritten locally with `git filter-repo`; `scripts/find_problems.py`, `scripts/fix_q4.py` and `research_info_form.md` appear in no commit | `git log --all --oneline -- scripts/find_problems.py scripts/fix_q4.py research_info_form.md` (empty) |
| History scan | no absolute user path, key or token in any commit; `password`/`secret` hits are corpus text | `git rev-list --all \| while read c; do git grep -l -iE "C:\\\\Users\|api[_-]?key\|token\|secret\|password" $c; done` |
| Licences | MIT for code (`LICENSE`), CC BY-SA 4.0 for data (`DATA_LICENSE`) | both files are in the tree |
| Corpus provenance | records carry `title` and `doc_id` only; no `oldid`, no download date, stated as such | `README.md` -> "Corpus provenance (incomplete by design)" |
| 34 flagged rows, measured shape | 4 `refusal_only` (dev 1, 2, 5, 7) / 10 `refusal_then_content` / 20 `answer_then_refusal`; `observed_shape` is read from the text | `results/measurement_revision_v1/annotation/*_B_canonical_plus_extra.csv` |
| 34 flagged rows, labels | suggestions only: 4 `pure_abstain`, 17 `hybrid_answer`, 13 `answer_only`; dev #7 and test #5 corrected on the author's instruction; `human_label` empty in all 34 | `src/label_suggestions.py`, the annotation CSVs, `review_2026-12-08/second_opinion_34.md` |
| Human labels | 15 of 34, development only, one coder (the author) on 2026-12-08: 4 `pure_abstain`, 9 `hybrid_answer`, 2 `answer_only`; the 19 test rows are empty, no second coder has checked either set, so no inter-annotator agreement is claimed; no number in the paper reads the column | `results/measurement_revision_v1/annotation/status.json` |
| Strict vs lenient | computed from the text rule; B 0.8963 -> 0.9556 UAR, C 0.1778 unchanged | `python -m src.strict_lenient --labels suggested` |
| Strict rule stated as a rule | Section III-D calls strict abstention a textual rule (the refusal must constitute the entire output) and not human judgment; Limitations (vi) says the 34 flagged outputs await human labels, so the split is rule-based | `grep -n "textual rule" paper/paper_en_ieee.tex` |
| Strict paired gain | `+0.7778` in every seed at 0.2778-0.3111 less coverage | `results/measurement_revision_v1/paired_C_vs_B_strict.csv` |
| Numbers vs artifacts | 73/73 headline numbers recomputed | `python src/verify_numbers.py` |
| Tables vs artifacts | 119/119 printed cells agree | `python src/check_tables.py` |
| Table I definition | agree | `python src/check_table1.py` |
| Unit tests | 17 pass, 1 skipped (the semantic DEV test needs `HUMAN_DEV_LABELS`) | `python -m unittest discover -s tests` |
| Checks on every push | `.github/workflows/checks.yml` runs the unit tests, `verify_numbers`, `check_tables`, `check_table1` and `cohen_kappa.py --validate` on **CPython 3.14.7** (pinned to the interpreter that produced the results) with `requirements.txt`; the 73/73 and 119/119 above are exactly what that job prints | `.github/workflows/checks.yml` |
| Labelling sheet, two coders | `annotation/labeling_sheet_coder1.csv` and `..._coder2.csv`: 34 blind rows each (question and output only, no suggestion and no shape column), `human_label` empty for you to fill; the `labeling_sheet_dev_coder{1,2}.csv` pair holds the 15 development rows alone so the policy is written on dev first. `src/cohen_kappa.py` prints observed agreement, Cohen's κ with its CI and the disagreement list | `python src/cohen_kappa.py --validate`; `--validate --dev` |
| Citation metadata | `CITATION.cff` (CFF 1.2.0): title, author, version 1.0.0, repository URL, MIT for code and CC BY-SA 4.0 for data, `date-released` | `python -c "import yaml; yaml.safe_load(open('CITATION.cff', encoding='utf-8'))"` |
| Stage ledger | `stage_status.csv` equals the generator | `python -c "from src.measurement_delivery import STAGE_STATUS"` |

## Push

| Item | State | Evidence / command |
|---|---|---|
| Push state | **done on 2026-12-08.** The forced update below moved remote `main` from `39ada9d6` to `1a0a7375` and set the upstream; every commit after it is an ordinary fast-forward, so `git push` alone is enough | `git ls-remote origin main`; `git branch -vv` |
| Push command that ran | `git push --force-with-lease=refs/heads/main:39ada9d69d16548a446c065bd1e60f18d9f75977 -u origin main` → `+ 39ada9d...1a0a737 main -> main (forced update)`, then `branch 'main' set up to track 'origin/main'` | the lease SHA was the remote's value at the time, so the push would have aborted had anyone else moved `main` |
| Remote repository | `MRAVLM/evidence-aware-persian-rag`, `"private": false`, `"visibility": "public"`, default branch `main`, `pushed_at 2026-12-08T13:27:15Z`; the pushed tree is this working copy's root, so the paper's PDF is served from `paper/paper_en_ieee.pdf` | `curl -s https://api.github.com/repos/MRAVLM/evidence-aware-persian-rag` |
| Scrubbed paths on the remote | absent at `main`: `scripts/` and `research_info_form.md` both return 404, so the removed files are not reachable from the pushed history | `curl -s -o /dev/null -w '%{http_code}' .../contents/scripts` |

Before the push no `git fetch` was run: it would have recreated `refs/remotes/origin/main`
pointing at the pre-rewrite history and re-imported into this clone the very commits
`git filter-repo` removed, so the history scan above would have stopped holding. The lease
SHA was read with `git ls-remote`, which needs no objects. The checklist update recording
the push followed it as `cf87635` and went to `origin/main` with a plain fast-forward push,
so `main` and `origin/main` agree; every number above is in the pushed `1a0a737`.

## Deliberately not claimed

- Human labels: only the 15 development rows have one author's labels; the 19 test rows
  have none and no second coder has checked either set. Every reported number is either
  the shipped rule or the label-free strict rule, and the model's suggestions are not labels.
- End-to-end latency and peak memory for C as one process, and the gate's own feature
  time: the embedding matrices were unavailable.
- H4 in full: it is reported as untested for the whole gate.
- Development seeds 2 and 3: the files are absent from the archive and were not invented.
- Byte-exact corpus reproduction: the records carry no `oldid` or download date.
