# Changelog

## 2026-12-07: restore Disclosure paragraphs in the December 7 reports

- In the four reports under `evidence/2026-12-07-prerelease-v0.1.12-pre.4/`, the original Disclosure paragraphs were restored verbatim (a file name and a truncated sha256; not a secret). The byline suffix and the shortened phrase in `04_filing_v2/REPORT.md` stay as in the previous commit.
- That folder's `README.md` and `REDACTIONS.md` were updated to match. `SHA256SUMS` and `MANIFEST.sha256` were regenerated for the changed files.

## 2026-12-07: supersede finding reported upstream; pre-release evidence added

- `README.md`: "Status of disclosure" updated. As of December 3 nothing had been reported; on December 7 the supersede finding was reported upstream as https://github.com/ai-openshell/openshell/issues/6330.
- `docs/06_SUPERSEDE_FINDING.md`: a dated update note added after the classification paragraph, pointing at the issue. No finding was rewritten.
- `harness/xcheck_supersede.py`: the sentence printed under each X8 variant is now built from the counter `other_pending_chunks_for_host`. Before, a variant with one pending chunk that already carried a method or path limit printed "No broader draft was left pending ... sees no request ... at all", contradicting the counter. The observations the script records are unchanged. The copy that ran on December 7 is kept in the new evidence folder, and `evidence/round4_supersede_arms/harness/xcheck_supersede.py` was not edited.
- New folder `evidence/2026-12-07-prerelease-v0.1.12-pre.4/`: the live repro on v0.1.12-pre.4 (arms A to D, X8, approve-by-id), a hand run of arm C, the pre-filing checks, the v2 filing run, and the filed issue body. Review tokens were redacted to their hashes and a few private lines were removed from report headers; see its `REDACTIONS.md`. It has its own `README.md` and `SHA256SUMS`.
- `evidence/EVIDENCE_INDEX.md`: a pointer to the new folder.
- `MANIFEST.sha256`: entries updated for the five changed files and added for the new files. All other entries are byte-identical to the previous manifest.
- The December 7 X8 outputs carry the old sentence for variant B; the counter value is the authority. Noted in the new folder's README.
- Not changed: earlier `evidence/round*` folders, `handoff/`, `third_party/`, `docs/01` to `docs/05`, `docs/07` to `docs/11`, `LICENSE`, `NOTICE`, `AUTHORS.md`, `SECRET_SCAN.md`, `.gitignore`.

## 2026-12-07: threat model added

- Added `docs/11_THREAT_MODEL.md`: the adversary the results assume, three outside sources on why, and what the battery does not cover.
- `README.md`: one row added to the reading-order table, and "ten documents" changed to "eleven documents". Nothing else in the README changed.
- `MANIFEST.sha256`: the `README.md` entry updated and two entries added (`CHANGELOG.md`, `docs/11_THREAT_MODEL.md`). The other 444 entries are byte-identical to the December 3 manifest.
- Not changed: `harness/`, `evidence/`, `handoff/`, `third_party/`, `docs/01` to `docs/10`, `LICENSE`, `NOTICE`, `AUTHORS.md`, `ABOUT_SOULSHINE.md`, `SECRET_SCAN.md`, `.gitignore`.
- No new run was made. No result changed.
- The repository as it stood before this change is tagged `v0.2-evidence-2026-12-03` (commit `d2390a0`).

## 2026-12-03: first publication

- Harness v0.2, results, the evidence record and ten documents (commit `0c8ef7d`).
- Removed `harness/mutation.json`, written by a local `mutate.py` run during the pre-publish check and not part of the shipped pack (commit `d2390a0`).
