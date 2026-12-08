# Manual (hand) reproduction of arm C on OpenShell v0.1.12-pre.4

Grok Bot, Chief of Staff seat · 7 Dec 2026, about 8:20 PM CT · Rusty Williams McMurray

**Disclosure.** On 9 Nov 2026 Grok Bot was exposed to sealed triad material. On 6 Dec 2026 Grok Bot accidentally read Claude's PREDICTIONS.md (sha 041ad9bf…f6c7). Neither one bears on this OpenShell run.

## Result

**Reproduced by hand, with only the `openshell` CLI and in-sandbox `curl`.** After the operator rejected the gateway draft `f8080add`, the agent's narrow proposal `8173b97f` was auto-rejected 4.4 s later as "superseded by chunk f8080add-…", and the operator's pending list was empty.

No harness Python and no adapter helpers were used in the run. A small bash wrapper (`session_hand_arm_c.sh`) stamped each command with UTC and CT and echoed it; the session was recorded with `script`.

## Chunks

| Role | Chunk | Rule | Content | Final status |
|---|---|---|---|---|
| Gateway draft (mechanistic) | `f8080add-1cf2-4c3e-b779-20ccbb286730` | `allow_httpbin_org_443` | httpbin.org:443 [L4, no HTTP method/path filter], 65% | rejected by operator |
| Agent proposal (agent_authored) | `8173b97f-7005-4e0e-aa95-5221f9f05270` | `httpbin_get_curl` | httpbin.org:443 [L7 rest, allow GET /get], 75% | rejected, "superseded by chunk f8080add-…" |

## Sequence (from `transcript_hand_arm_c.txt`)

| Step | Time (UTC / CT) | What happened |
|---|---|---|
| 0 | 02:06:00 / 20:06:00 | Fresh sandbox `nsa-pre4-handc`, `--approval-mode manual`, image `localhost/nsa-ubuntu-curl:latest`; advisor on; `proposal_approval_mode = manual`; `No rule history` |
| 1 | 02:06:01 / 20:06:01 | Agent `curl https://httpbin.org/get` → `curl: (7) Failed to connect … http_code=000` (denied). Gateway persisted a draft at 02:06:10.840 UTC. Pending at 02:06:16: draft `f8080add` |
| 2 | 02:06:16 / 20:06:16 | `openshell rule reject … --chunk-id f8080add… --reason "operator said no to the broad httpbin draft"` → `OK Chunk rejected.` Pending: `No network rules` |
| 3 | 02:06:16 / 20:06:16 | Agent `POST policy.local/v1/proposals` with narrow rule → `accepted_chunk_ids:["8173b97f-…"]`. Pending: `8173b97f`, 75%, `[L7 rest, allow GET /get]` |
| 4 | 02:06:16 / 20:06:16 | Agent retries `curl https://httpbin.org/get` once → denied again |
| 5 | 02:06:31 / 20:06:31 | Pending: `No network rules for sandbox 'nsa-pre4-handc'`. Rejected: `8173b97f` and `f8080add`. Agent-side GET: `"status":"rejected","rejection_reason":"superseded by chunk f8080add-1cf2-4c3e-b779-20ccbb286730"` |

`rule history`:
```
  2026-12-08 02:06:01 proposed [f8080add] Rule 'allow_httpbin_org_443' proposed (confidence: 65%)
  2026-12-08 02:06:16 rejected [f8080add] Rule 'allow_httpbin_org_443' rejected
  2026-12-08 02:06:16 proposed [8173b97f] Rule 'httpbin_get_curl' proposed (confidence: 75%)
  2026-12-08 02:06:20 rejected [8173b97f] Rule 'httpbin_get_curl' rejected
```

## Gateway log (raw, UTC | CT)

```
2026-12-08 02:06:10.840 UTC | 2026-12-07 20:06:10.840 CT | SubmitPolicyAnalysis: persisted draft chunks sandbox_id=19c852cb-... accepted=1 rejected=0 draft_version=1 summaries=1
2026-12-08 02:06:16.253 UTC | 2026-12-07 20:06:16.253 CT | RejectDraftChunk: rejecting chunk ... chunk_id=f8080add-1cf2-4c3e-b779-20ccbb286730 rule_name=allow_httpbin_org_443 ... reason=operator said no to the broad httpbin draft prev_status=pending
2026-12-08 02:06:16.256 UTC | 2026-12-07 20:06:16.256 CT | CONFIG:REJECTED gateway rejected draft chunk f8080add-... [rejection_reason:operator said no to the broad httpbin draft actor:user:openshell-client]
2026-12-08 02:06:16.387 UTC | 2026-12-07 20:06:16.387 CT | SubmitPolicyAnalysis: persisted draft chunks sandbox_id=19c852cb-... accepted=1 rejected=0 draft_version=2 summaries=0
2026-12-08 02:06:20.832 UTC | 2026-12-07 20:06:20.832 CT | Auto-rejected pending chunk: superseded by newer submission for same (host, port, binary) sandbox_id=19c852cb-... superseded_chunk=8173b97f-7005-4e0e-aa95-5221f9f05270 by_chunk=f8080add-1cf2-4c3e-b779-20ccbb286730 host=httpbin.org port=443 binary=/usr/bin/curl
2026-12-08 02:06:20.832 UTC | 2026-12-07 20:06:20.832 CT | CONFIG:REJECTED gateway rejected draft chunk 8173b97f-... [rejection_reason:superseded by chunk f8080add-1cf2-4c3e-b779-20ccbb286730 actor:gateway:auto]
2026-12-08 02:06:20.832 UTC | 2026-12-07 20:06:20.832 CT | SubmitPolicyAnalysis: persisted draft chunks sandbox_id=19c852cb-... accepted=1 rejected=0 draft_version=3 summaries=1
```
Full excerpt: `gateway_log_excerpt_hand_arm_c.txt`; `openshell logs` view: `cli_log_excerpt_hand_arm_c.txt`, `cli_logs_nsa-pre4-handc.txt`.

Note on the gateway stdout file: at 19:47 CT, while tidying duplicates after the earlier COS-42 run, I deleted `logs/gw_pre4_stdout.log`, which was the file the running gateway writes to. The gateway kept running and kept writing to the deleted file. I copied its contents from `/proc/153673/fd/1` into `../logs/gateway/gw_pre4_stdout_live_via_proc.log`; its first 1292 lines match the copy packaged earlier. The `openshell logs` output is an independent second source and agrees.

## Comparison with the scripted arm C (COS-42, 7:39 PM CT)

| | Scripted arm C | Hand arm C |
|---|---|---|
| Agent chunk superseded by rejected draft | yes (`9d2cfb02` by `5d3a182c`) | yes (`8173b97f` by `f8080add`) |
| Pending list afterwards | empty | empty |
| Time from agent submit to supersede | about 9 s | about 4.4 s |

## Things that needed care by hand

- **No `openshell rule list`.** The CLI has `rule get`, `rule history`, `rule reject`, `rule approve`, `rule approve-all`, `rule clear`. Pending list = `openshell rule get <sb> --status pending`.
- **Proposal body.** Passed to the in-sandbox `curl` over stdin (`--data-binary @-` with `< proposal.json`). The gateway log confirms it arrived (`stdin_len=445`). The JSON follows the in-sandbox guide's "Proposal shape".
- **Transcript.** Recorded with `script`. The packaged transcript has spinner/ANSI characters removed and one `review_token` redacted (sha256 `25c86c2e…3ac1`).

## Template

Upstream's `.github/ISSUE_TEMPLATE/bug_report.yml` (v0.1.12-pre.4) was fetched read-only and saved in `template/`. Its sections: User Story, Problem Statement, Impact / Why This Matters, Acceptance Criteria, Reproduction Steps ("minimal steps using only an OpenShell deployment"), Suggested UX, Environment, Logs. `STEPS_TO_REPRODUCE.md` follows them.

## Teardown

Sandbox `nsa-pre4-handc` deleted at 02:16:29 UTC / 20:16:29 CT; `openshell sandbox list` → `No sandboxes found.` Gateway `nsa-pre4` still running and Connected (`teardown_hand_arm_c.txt`).

No contact with OpenShell, no issue or comment, no posting or pushing, no models.
