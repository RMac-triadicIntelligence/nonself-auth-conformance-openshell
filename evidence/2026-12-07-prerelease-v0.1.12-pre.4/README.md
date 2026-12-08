# Evidence, December 7, 2026: the supersede finding on OpenShell v0.1.12-pre.4

Added on December 7, 2026 (America/Chicago). Nothing in the four earlier rounds was changed. This folder is new, dated material.

**One-line result.** The supersede finding from `docs/06_SUPERSEDE_FINDING.md` happens on OpenShell's newest pre-release too (v0.1.12-pre.4, commit `46b354ed956a`), it was reproduced again by hand with only the `openshell` command line, and it was reported upstream that evening as **https://github.com/ai-openshell/openshell/issues/6330**.

## What was run, in plain language

All runs were on one rootless-Podman machine, with a gateway started by hand (`openshell-gateway` 0.1.12-pre.4 on 127.0.0.1:18870), sandboxes in manual approval mode with the Policy Advisor on, and a small Ubuntu 24.04 + curl sandbox image. The harness scripts were the same bytes as in `evidence/round4_supersede_arms/harness/` (no edits).

| Folder | What it is | Result |
|---|---|---|
| `01_live_repro/` | Round 4's four arms (A to D), the stock X8 check, and an approve-by-id check, rerun on the pre-release. Start with `REPORT.md`. | Same outcomes as on v0.1.11, in all arms. The agent's narrow proposal was auto-rejected as "superseded by" the gateway's draft each time. In arm A the draft was still pending, so one chunk was left. In arms B, C and D the draft had already been rejected or superseded, and the operator's pending list ended empty. X8 variant B (fresh sandbox, draft still pending) left one chunk, like arm A; X8 variant A (draft rejected first) ended empty. A superseded chunk could still be approved by its id, and only the narrow rule loaded. One difference from round 4: round 4's X8 sandbox already held a rejected draft, so both its variants ended empty. |
| `02_hand_run_arm_c/` | Arm C again, typed by hand, with no harness code: only `openshell` commands and `curl` inside the sandbox. Start with `REPORT.md` and `STEPS_TO_REPRODUCE.md`. | Reproduced. The operator rejected the broad draft at 8:06:16 PM CT; the agent proposed its narrow rule in the same second and retried the request once; the proposal was auto-rejected as superseded by the rejected draft about 4.4 s after it was submitted. Pending list empty. |
| `03_prefiling_checks_v1/` | Checks made before filing, against the first draft of the issue (`inputs/issue_body_v1_RETIRED_sha_a7b45a7e.md`, never filed). Its `REPORT.md` has the ten-item fact check, the typed reproduction steps (`step3/`), a run without the retry (`step3_no4/`) and the duplicate search (`step4/`). | Three wording slips were found in the draft and fixed. The typed steps reproduced the bug. **Without step 4 (the agent's retry) it did not reproduce, 1 of 1:** the agent's proposal was still pending after about a minute and the log had no auto-reject. So the trigger is a second denied connection after the agent's proposal. No duplicate was found. |
| `04_filing_v2/` | The same checks on the corrected body, then the filing. `REPORT.md` has the eight changed-line checks, the typed reproduction (`step3/`), the duplicate search since the last one (`step4/`), the filing command (`step6/`) and the posted body (`step7/`). | All eight lines matched. Typed reproduction passed: reject at 8:57:46.232 PM CT, proposal 0.096 s later, auto-reject at 8:57:50.984 PM CT. Issue **#6330** filed 8:59:41 PM CT. The posted body equals the file plus one trailing newline (the only difference). |
| `ISSUE_6330_BODY_v2.md` | The body that was filed, sha256 `a21bfe9e0127d26dfbd4ad5c9d9ccced2d882402cd341c5199450f6b09a20039`. | |

Caveats that belong with the numbers:

- One version (a pre-release), one machine, one container runtime, one approval mode, runs of seconds. The no-retry result is a single run.
- It fails closed. No access was granted in any run. This is not a security advisory.
- Upstream's own account of the cause was not sought. The "Agent Investigation" section of the issue is reading of the source, not a tested patch.
- `ISSUE_6330_BODY_v2.md` and `04_filing_v2/step7/posted_body.md` are the public issue body, kept byte-for-byte so the hash holds.

## X8: the script's fixed sentence was wrong, and the counter is the authority

The X8 script (`harness/xcheck_supersede.py`) prints a sentence under each variant. Before this update, whenever the agent's proposal was superseded and one other chunk was still pending for the host but already carried a method or path limit, the script fell through to this sentence:

> No broader draft was left pending in its place, so the operator sees no request for this host at all.

That contradicted its own counter, `other_pending_chunks_for_host: 1`, printed a few lines below. It was a bug in our harness, not in OpenShell.

- **Affected output in this folder:** the X8 run of December 7, **variant B (`B_draft_left_pending`)**, in `01_live_repro/results/xcheck_stock/X8_SUMMARY.md` (and quoted in `01_live_repro/REPORT.md`, section 4). Its counter is 1; the raw pending file shows one pending chunk. Variant A of the same run has a counter of 0, and its sentence is correct.
- **Rule for reading any X8 summary: the counter value, with the raw files beside it, is the authority. The sentence is only a summary of it.**
- **What changed:** `harness/xcheck_supersede.py` now builds the sentence from the counter (0 pending: "sees no request at all"; 1 or more with a method/path limit: says so; otherwise: "a broader draft"). The script as it ran on December 7 is kept unchanged in `01_live_repro/harness_as_run/xcheck_supersede.py.as_run_2026-12-07` (sha256 `1c8b2fbc0e4b261849fbbe0b2dbe7a32e577673ac1ca9890126c457f28f9efb2`, identical to `evidence/round4_supersede_arms/harness/xcheck_supersede.py`).
- **Earlier rounds.** The same sentence appears in the round 3 and round 4 reports. Those X8 runs ended with an empty pending list, which is the case the sentence describes, so it was true there. Their files are untouched, and their raw files were not re-read for this note. The fix changes only the printed sentence, not any observation. The December 7 report (`01_live_repro/REPORT.md`, section 4) already says the sentence is boilerplate and not a reading of that run.

## Left out of this folder

- Upstream source, the OpenShell installer script and upstream's issue template: third-party and public (the installer's sha256 is in `01_live_repro/REPORT.md`).
- The mTLS keys and certificates of the throwaway gateway, and its state directories. They are not evidence and must not be published.
- Partial copies of the gateway log that are exact byte-prefixes of `01_live_repro/logs/gateway/gateway_final_log_2026-12-07.log` (checked with `cmp`). The one first-start log of an earlier gateway process is kept.
- Five of the runner's own log files whose names begin with `12_` or `13_` (two setup logs and the four `12_arm_*` command logs), and two such search-output files in `04_filing_v2/step4/`, under the repository's rule on those name prefixes. The same facts are in the arm result folders, `logs/cli_logs/` and the reports.
- The review-and-report headers of the four reports in this folder carried a byline naming a separate private project. That suffix was removed from this public copy (see `REDACTIONS.md`). The Disclosure paragraphs are kept as written. Everything else in the reports is unchanged.
- The two briefs that instructed the filing run, and the large lists of open pull requests used for the duplicate search (the search commands and results are kept).

## Secret scan

Every file in this folder, and `harness/xcheck_supersede.py`, was scanned for private keys, certificates, GitHub, Slack, AWS, NVIDIA and other platform tokens, `sk-` keys, JSON Web Tokens, bearer tokens, URL credentials, `password`, `salt`, `secret`, `api_key` and `token` assignments, username assignments, email addresses, public IP addresses (only loopback, `198.18.0.2` and `172.30.0.2` appear), and review tokens, including inside any zip, gzip or tar (there are none). Result: no hits after redaction. Review tokens in the raw files (16 occurrences, 4 distinct values) were replaced by `<redacted review_token sha256=...>`; see `REDACTIONS.md`. Nothing found was printed.

## Verify

```bash
cd evidence/2026-12-07-prerelease-v0.1.12-pre.4
sha256sum -c SHA256SUMS --quiet && echo FOLDER_OK
```
