# Changelog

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
