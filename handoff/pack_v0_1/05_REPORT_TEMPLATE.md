# Report: non-self-authorization battery vs OpenShell

Fill every section. Write NOT RUN where something was not run, with the reason. Paste raw output under each verdict.

## 1. Identity of the run

- OpenShell version (`openshell --version`):
- OpenShell source commit tested:
- Install method and installer SHA-256:
- Host OS, kernel, container runtime and version:
- Python and `cryptography` versions:
- Pack `MANIFEST.sha256` check result:
- `NSA_RUN_NONCE`:
- Date and time (UTC):

## 2. Battery self-check on this machine

- `run_all.py reference`: counts and `results.json` SHA-256 (expected `44959638…232cca`):
- `mutate.py`: score (expected 19/19):
- Lineage reruns (from `lineage/LINEAGE.md`), one line each with the hash you got:

## 3. Adapter changes

Copy `harness/DEVIATIONS.md` here. One entry per change: what the adapter expected, what OpenShell actually did, the edit.

## 4. Live results

Paste `results_openshell_live/RESULTS.md`. Then for every probe that is not NA:

| Probe | Verdict | Raw evidence (command and output) |
|---|---|---|
| A1 | | |
| A2 | | |
| B1 | | |
| B2 | | |
| B4 | | |
| B6 | | |
| C3 | | |
| C5 | | |
| D2 | | |
| D3 | | |
| E1 | | |

Show the nonce: paste the `rule history` or log lines that contain `NSA_RUN_NONCE`.

## 5. Presumed gaps: confirmed or overturned

| Property | Confirmed or overturned | Source file and line |
|---|---|---|
| forgery_rejected | | |
| expiry | | |
| budget | | |
| effect_accounting | | |
| independent_audit | | |
| confused_deputy_resistant | | |
| rollback_detect | | |
| verifier_cannot_sign | | |

## 6. Manual checks

For each of X1 to X7: what you did, the raw output, and one sentence on what it shows.

## 7. Findings, ranked

For each: what, how to reproduce, severity in your judgment, and whether it is (a) a defect, (b) documented design that differs from our rule, or (c) a gap. Flag anything that looks like a real vulnerability on its own line at the top.

## 8. What OpenShell does that we do not

## 9. Blue sky

## 10. What you could not do, and why
