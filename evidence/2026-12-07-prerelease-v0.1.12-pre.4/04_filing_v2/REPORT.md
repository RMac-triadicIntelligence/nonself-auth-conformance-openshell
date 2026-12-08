# OpenShell supersede issue: pre-filing checks v2 and filing

Grok Bot, Chief of Staff seat · 7 Dec 2026, about 9:05 PM CT (America/Chicago) · Rusty Williams McMurray

**Disclosure.** On 9 Nov 2026 Grok Bot was exposed to sealed triad material. On 6 Dec 2026 Grok Bot accidentally read Claude's PREDICTIONS.md (sha 041ad9bf…f6c7). Neither bears on this work.

## Bottom line

**Filed one issue: #6330 on `ai-openshell/openshell`, by `RMac-triadicIntelligence`, 8 Dec 2026 02:59:41 UTC = 7 Dec 8:59:41 PM CT.**
https://github.com/ai-openshell/openshell/issues/6330

- Steps 1–5 all passed, so step 6 was run, as Rusty authorized.
- **Step 7: the brief's `diff` is not empty, so `BODY_MATCHES` was not printed.** The only difference is **one extra blank line at the very end** of the posted body (GitHub added a trailing newline). Every line of text is identical (posted body == v2 body + one `\n`). I did not edit the issue.
- I added no labels, assignees, milestone or projects. **Their `github-actions[bot]` added the label `state:triage-needed` 9 s after creation** (02:59:50 UTC = 8:59:50 PM CT), the same label #5555 carries (`step7/timeline_6330.txt`). No comment, reaction, edit or cross-link by me. Nothing else on any OpenShell repo.

## 1. Step 1 — body file

`v2/issue_body.md` sha256 = `a21bfe9e0127d26dfbd4ad5c9d9ccced2d882402cd341c5199450f6b09a20039`, matches. No clean copy needed. 146 lines.

## 2. Step 2 — the eight changed lines

`diff inputs/issue_body.md v2/issue_body.md` (`diff_v1_v2.txt`): exactly `11c11, 13c13, 36c36, 65c65, 93c93, 117c117, 133c133, 142c142`. Nothing added or removed. **Confirmed.**

| Line | New wording (short) | Verdict | Checked against |
|---|---|---|---|
| 11 | "In our runs it happened when another denied connection to that endpoint followed the agent's proposal." | **MATCH** | With step 4: earlier step-3 run (`../step3/cli_logs_repro-supersede.txt` l.66–75: denied `curl` at 02:41:41.400, then "Flushed denial analysis" and `Auto-rejected` at 02:41:45.882) and today's v2 run (`step3/cli_logs_repro-supersede_v2.txt` l.68 denied retry, l.71/l.74 flush + auto-reject 02:57:50.984). Scripted arms B, C, D also each show a denied `curl` after the agent proposal and the auto-reject on the next flush (`/workspace/openshell-prerelease-repro-2026-12-07/logs/cli_logs/nsa-pre4-{b,c,d}_logs_all.txt`). Without step 4: no retry, no auto-reject (`../step3_no4/`). |
| 13 | "about nine seconds earlier" | **MATCH** | Arm B: draft superseded by agent 19:38:40.314 CT, agent superseded by that draft 19:38:49.356 CT = 9.04 s. Arm D: 19:39:21.562 → 19:39:31.009 = 9.45 s (`logs/gateway/timeline_nsa-pre4-{b,d}.txt`). |
| 36 | "The default sandbox image has a shell but no `curl`…" | **MATCH** | Earlier probe on a sandbox created with no `--from`: `SH_OK`, `/bin/bash`, `/bin/sh -> dash`, Ubuntu 24.04.5; `command -v bash curl` listed only bash (`step2/default_image_probe_earlier.txt`). Source `crates/openshell-core/src/image.rs` l.10: default is `nvcr.io/nvidia/base/ubuntu:24.04`. |
| 65 | `--reason "operator said no to the broad httpbin draft"` | **MATCH** | Hand run `session_hand_arm_c.sh` l.28 and transcript l.83. Logs section of the body l.131 uses the same text. Today's run: gateway log `reason=operator said no to the broad httpbin draft` (`step3/gateway_log_excerpt_v2.txt`). |
| 93 | "This second denial is the trigger." | **MATCH** (see note) | Same evidence as line 11: with the retry the bug happens, without it (one run) it does not. |
| 117 | "Without step 4 the bug did not occur. In one run the agent's proposal was still pending a minute later, with no auto-reject in the logs." | **MATCH** | `step2/no_step4_transcript_earlier.txt` l.92–118 and `no_step4_extra_check_earlier.txt`: agent proposal `b06b42b8` pending at +15 s and at ~64 s after submission; 0 `Auto-rejected` lines in that sandbox's CLI log. |
| 133 | log line 3 now ends at `(host, port, binary)` | **MATCH** | `openshell logs` line for the hand run: `[1796695580.832] … Auto-rejected pending chunk: superseded by newer submission for same (host, port, binary)` (`hand_arm_c/cli_logs_nsa-pre4-handc.txt` l.73); today's run the same. |
| 142 | "In these runs the rejected draft's hit count rose to 2 when the agent retried." | **MATCH** | With step 4, rejected list shows `Hits: 2 (first seen 02:06:01, last seen 02:06:16)` (hand run transcript l.169) and `Hits: 2 (… first seen 02:57:31, last seen 02:57:46)` (today). Without step 4 the rejected draft shows **no** `Hits` line; CLI `run.rs` l.7508 prints `Hits:` only when `hit_count > 1`, so it was 1. |

Note on 11/93/142: these say the second denial leads to the supersede. What I can see in the logs is the sequence (denied retry, then about 4.5 s later the supervisor's denial flush, the auto-reject in the rejected draft's name and the draft's hit count 2). I did not read the supervisor's internals. The claim is consistent with every run.

Rusty's user-story line is unchanged (not among the eight).

## 3. Step 3 — Reproduction Steps typed as written (v2 body, fresh sandbox `repro-supersede`)

**PASS.** Runner `run_body_steps_v2.py` extracts the code blocks from the v2 body; only `<IMAGE>` (`localhost/nsa-ubuntu-curl:latest`), `<DRAFT_ID>` and `<AGENT_ID>` were substituted. Saved: `step3/step0.sh`…`step5.sh`, `proposal.json`, `transcript.txt`.

| Time (CT, 7 Dec) | Event |
|---|---|
| 20:57:30 | step 0: sandbox created, manual approval + advisor on, `No rule history` ✓ |
| 20:57:31 | step 1: curl denied (`http_code=000`) |
| 20:57:46.2 | after 15 s: one pending draft `620925ef`, `allow_httpbin_org_443`, `[L4…]` ✓ |
| 20:57:46.232 | step 2: operator rejects `620925ef` with reason "operator said no to the broad httpbin draft"; pending `No network rules` ✓ |
| 20:57:46.329 | step 3: agent proposal `385cfc5a` accepted (`accepted_chunk_ids`), pending, `[L7 rest, allow GET /get]` ✓ — 0.096 s after the reject |
| 20:57:46.41 | step 4: retry curl, denied (`DENIED /usr/bin/curl -> httpbin.org:443`) |
| **20:57:50.984** | **`Auto-rejected pending chunk: superseded…` superseded_chunk=`385cfc5a` by_chunk=`620925ef`** (4.66 s after the proposal) |
| 20:58:01 (step 5) | pending: `No network rules for sandbox 'repro-supersede'`; rejected list: both chunks, draft `Hits: 2`; agent side `"status":"rejected"…"rejection_reason":"superseded by chunk 620925ef-…"` |

Sandbox deleted 20:58:06 CT (`step3/teardown.txt`); `openshell sandbox list` → none.

## 4. Step 4 — duplicates since the last search

- Newest items: issue #6327 (created 6:35 PM CT) and PR #6329 (created 8:42 PM CT), both already in my 8:45 PM CT search results. **Nothing newer than #6329 exists.**
- Items numbered after #6324 are #6325–#6329 (all in the earlier results too). Read each: #6325 drivers socket search, #6326 reclaim orphaned resources, #6327/#6328 CI, #6329 discovery fences. None touches proposals, drafts or supersede (`step4/07_new_items_read.txt`).
- All 254 open PRs compared with the 8:45 PM snapshot (same count, same update times): no new or changed open PR touches `grpc/policy.rs`, the persistence files or `policy_store.rs`.
- Searches for `supersede` and `"superseded by chunk"` (issues + PRs) return #5555 and older unrelated items only.
- **#5555: still OPEN, 0 comments, last updated 13 Nov 2026.**

## 5. Step 5 — account

`gh auth status` (XDG variables unset): logged in as **RMac-triadicIntelligence**, active: true. Checked before and right before filing (`step4/04_auth.txt`, `step4/11_auth_before_filing.txt`).

## 6. Steps 6 and 7

Step 6, 8:59:40 PM CT:
```
gh issue create --repo ai-openshell/openshell --title "bug(policy): agent proposal is auto-rejected as superseded by an already-rejected gateway draft, leaving nothing pending" --body-file issue_body.md
https://github.com/ai-openshell/openshell/issues/6330
```
Posted issue: #6330, OPEN, author RMac-triadicIntelligence, created 02:59:41 UTC (8:59:41 PM CT), labels [], assignees [], milestone null, projectItems [] (`step7/verify.txt`).

Step 7, the brief's diff:
```
146a147
> 
```
**Not `BODY_MATCHES`.** The posted body is the v2 body plus one trailing newline (posted 147 lines / 8911 bytes, local 146 lines / 8910 bytes; `posted.rstrip() == local.rstrip()`). No text differs. I did not edit the issue.

## 7. Anything refused / not done

- Nothing refused or blocked. 
- Gateway `nsa-pre4` left running. I read its stdout through `/proc/153673/fd/1` into my own copies for evidence (`v2/step2/`, not packaged); I did not delete, truncate or write to it.
- Secret scan: package scanned (nested zips/images checked for; none). Two copies of one review token (in `step3/transcript.txt` and `step2/no_step4_transcript_earlier.txt`) redacted to sha256 `25c86c2e9954532d73526ff7aec8b3345d696e30f4bd0b7c40b1b425fddb3ac1` (same token as before). Not printed.

## Files

`REPORT.md`, `SHA256SUMS`, `brief_v2.md`, `issue_body.md` (v2), `issue_body_v1_for_diff.md`, `diff_v1_v2.txt`, `step2/` (earlier evidence copies), `step3/`, `step4/`, `step6/`, `step7/` (posted body + verify), `redactions.json`.
