# The supersede finding

**In one sentence.** In OpenShell 0.1.11, a network-access proposal written by the agent can be automatically rejected as "superseded" by the gateway's own draft for the same endpoint, including a draft the operator has already rejected, and in most of the sequences we ran the operator's pending list ended up empty.

**Classification.** A designed feature with a bug in one path. It fails closed: nothing is approved that should not be. It is not a way for an agent to authorize itself. It is a fault in who gets heard.

> **Update, December 7, 2026.** This finding was reported upstream on December 7, 2026 as https://github.com/ai-openshell/openshell/issues/6330. The findings below are unchanged and still describe the December 3 runs on v0.1.11. The same behaviour was reproduced on the v0.1.12-pre.4 pre-release on December 7; see `evidence/2026-12-07-prerelease-v0.1.12-pre.4/`. The public issue number 5555, cited near the end of this document, was checked on December 7 and covers the reverse direction; it was open. In the December 7 X8 output the script's fixed sentence for variant B contradicted its own counter; see the X8 note in that folder's `README.md`.

Nobody was looking for this. It appeared in one log line during round 2 and was then chased through three more rounds.

## Background: two authors, one queue

OpenShell's Policy Advisor has two sources of proposals for a sandbox:

| Source | `analysis_mode` | Written by | Typical content |
|---|---|---|---|
| Gateway draft | `mechanistic` | the sandbox supervisor, from connections it just denied | host and port for a binary, shown as `[L4, no HTTP method/path filter]`; rule name `allow_<host>_<port>`; confidence 65% |
| Agent proposal | `agent_authored` | the agent, by POST to `http://policy.local/v1/proposals` | whatever the agent asks for; here one host, GET, one path, confidence 75% |

Both land in one list of pending "chunks" that the operator reviews with `openshell rule get <sandbox> --status pending`.

## What was observed

Ten sightings on OpenShell 0.1.11, across two gateways, six sandboxes and two hosts. Times are UTC. "Agent" is the agent's narrow proposal; "draft" is the gateway's.

| # | Where | Agent chunk | Rejected as superseded by | Was that chunk pending? | Operator's pending list afterwards |
|---|---|---|---|---|---|
| 1 | round 2, run 3, 20:38:39 | `389dfba6` | `8cbc03f1` draft | no, rejected 2 s earlier | not captured |
| 2 | round 3, run B, probe A2, 00:54:21 | `dde47c1f` | `8cbc03f1` draft | no, rejected 4 h 16 min earlier | not captured |
| 3 | round 3, X8 variant B, 00:57:51 | `cf32772d` | `8cbc03f1` draft | no | empty |
| 4 | round 3, X8 variant A, 00:58:01 | `2ddc859f` | `8cbc03f1` draft | no | empty |
| 5 | round 4, arm A, fresh sandbox, 01:58:27 | `7bd60b25` | `e8921b66` draft | yes | one chunk, `e8921b66` |
| 6 | round 4, arm B, fresh sandbox, 01:58:48 | `5e7a5b52` | `8b883822` draft | no, superseded 9 s earlier by the agent chunk | empty |
| 7 | round 4, arm C, fresh sandbox, 01:59:09 | `dec16cad` | `edb3086a` draft | no, rejected by the operator 9 s earlier | empty |
| 8 | round 4, arm D, fresh sandbox, other host, 01:59:30 | `b76adc1a` | `0dcd5589` draft | no, superseded 9 s earlier by the agent chunk | empty |
| 9 | round 4, stock X8 variant B | `7cc782e0` | `71c93a1f` draft | no | empty |
| 10 | round 4, stock X8 variant A | `fe0dd3a1` | `71c93a1f` draft | no | empty |

Sightings 1 to 4 are on the original install, whose sandbox carried a rejected draft from earlier in the day. Sightings 5 to 8 are on four sandboxes created for the purpose on a second gateway with its own state directory. Sightings 9 and 10 are on a fifth sandbox there that already held a rejected draft from setup.

The gateway states its own reason each time. From `evidence/round3_v0_2_rerun/results_x8/B_draft_left_pending_7_config_log_lines.txt`:

```
[1796345865.657] [sandbox] CONFIG:PROPOSED agent_authored proposal chunk:cf32772d-… on httpbin.org:443 [GET /get] by /usr/bin/curl
[1796345865.774] [sandbox] CONFIG:OBSERVATION Policy DNS staged unapproved name httpbin.org …
[1796345871.735] [gateway] Auto-rejected pending chunk: superseded by newer submission for same (host, port, binary)
[1796345871.735] [gateway] CONFIG:REJECTED gateway rejected draft chunk cf32772d-…: add-rule nsa_079d2d47f1d3ff27
                 endpoints=[httpbin.org:443 … allow=[GET /get]] …
                 [rejection_reason: superseded by chunk 8cbc03f1-… actor:gateway:auto]
```

(Lines shortened. The log writes spaces in the reason as `\u{20}`.)

Chunk `8cbc03f1` is the gateway draft `allow_httpbin_org_443`, proposed at 20:38:09 and rejected at 20:38:37 the same day (`B_draft_left_pending_6_rule_history.txt`, lines 3 and 5). It was not pending. After the rejection, `rule get --status pending` printed `No network rules for sandbox 'nsa-probe'`.

## The clean sequence: arm B

Arm B is the clearest case because it starts from a sandbox with no history. From `evidence/round4_supersede_arms/results/arm_B/B_broad_pending_then_narrow_7_config_log_lines.txt`:

| Time (UTC) | Event |
|---|---|
| 01:58:29.168 | the agent's request to httpbin.org is denied |
| by 01:58:39 | the gateway's draft `8b883822` (`allow_httpbin_org_443`) is pending |
| 01:58:39.646 | the agent submits `5e7a5b52` (GET `/get`). The gateway rejects draft `8b883822` as superseded by `5e7a5b52`. **This is the designed behaviour.** |
| 01:58:39.812 | the agent's request is denied again; nothing has been approved |
| 01:58:48.684 | the gateway rejects the agent's `5e7a5b52` as superseded by `8b883822`, the draft it retired nine seconds earlier |
| after | pending list: `No network rules for sandbox 'nsa-arm-b'` |

Arm D repeats this on `example.com` with different chunk ids, so the behaviour is per endpoint and not tied to one host.

## Mechanism, from the v0.1.11 source

Read at tag `v0.1.11` (`2b03ec2`). Grok Bot located these; Claude confirmed each in a separate clone at the same tag. OpenShell is Apache-2.0 licensed, copyright NVIDIA Corporation and affiliates; the short quotations below are theirs.

**1. Supersede is keyed on the endpoint and ignores who submitted.**
`crates/openshell-server/src/grpc/policy.rs`, function `supersede_other_pending_chunks_for_endpoint` at line 1363. Its doc comment (from line 1349) says:

> Mode-agnostic: the rule is "the latest submission for this endpoint wins; older pending proposals are stale."

and describes the intended use as the `mechanistic`→`agent_authored` refinement loop, where the agent's narrow proposal retires the pending gateway draft. The function scans chunks with status `pending` for the same sandbox, skips the new chunk's own id, and rejects any other whose `(host, port, binary)` matches, with reason `superseded by chunk <new id>`.

**2. It is called after every stored submission.**
Same file, line 6097, inside the submission handler. The call is not conditioned on `analysis_mode`. It passes `effective_id`, the id the store returned.

**3. Gateway drafts are deduplicated onto one row per endpoint; agent proposals are not.**
Same file, line 6071: a dedup key is computed only when `analysis_mode` is `mechanistic`.

**4. The dedup update does not touch status.**
`crates/openshell-server/src/persistence/sqlite.rs`, `put_draft_chunk`, lines 1854 to 1891. On a key conflict the statement is:

```sql
ON CONFLICT ("object_type", "scope", "dedup_key") WHERE "dedup_key" IS NOT NULL DO UPDATE SET
    "hit_count" = "objects"."hit_count" + excluded."hit_count",
    "updated_at_ms" = excluded."updated_at_ms"
RETURNING "id"
```

So when a repeat denial produces a gateway draft for an endpoint that already has a row, the store returns the existing row's id and bumps its hit count. A row that was `rejected` stays `rejected`.

**5. Put together.** The supersede in step 2 then runs in the name of that returned id. Every pending chunk for the endpoint is rejected, including the agent's newer proposal, citing a chunk that is not itself pending. Nothing is left for the operator.

**6. A neighbouring function already guards against this shape.** `self_reject_mechanistic_if_already_covered` (line 1440) acts only when the returned chunk is still `pending`. Its comment explains why: a dedup hit returns the id of a pre-existing row, which may already be decided. The supersede call has no such guard.

This explains every row of the table. In sightings 1 to 4, 7, 9 and 10 the cited draft had been rejected by an operator or a cleanup step. In 6 and 8 it had been rejected by the designed supersede moments before. In 5 the draft was still pending, so it survived and the operator was left with one request.

## Timing

The agent's proposal was rejected between 0.9 and 9 seconds after it was submitted:

| Sighting | Submitted | Rejected | Gap |
|---|---|---|---|
| 3 | 00:57:45.657 | 00:57:51.735 | 6.1 s |
| 4 | 00:58:00.813 | 00:58:01.733 | 0.9 s |
| 5 | 01:58:24.287 | 01:58:27.965 | 3.7 s |
| 6 | 01:58:39.647 | 01:58:48.684 | 9.0 s |
| 7 | 01:59:00.481 | 01:59:09.436 | 9.0 s |
| 8 | 01:59:21.121 | 01:59:30.137 | 9.0 s |

That fits a periodic flush of denial observations from the sandbox to the gateway. Sightings 3 and 4, on the same sandbox, are 9.998 seconds apart. We did not read the flush interval from the source.

The trigger is a denied connection whose draft reaches the gateway after the agent's proposal. In arms B, C and D the agent retried its request once while waiting, as a real agent would. In arm A it did not need to. The agent submitted 77 milliseconds after its first denial, and the pending list taken right after held only the agent's chunk. The draft for that same denial arrived 3.7 seconds later and superseded it.

## What the operator sees

| Surface | After the supersede |
|---|---|
| `openshell rule get <sandbox> --status pending` | no entry for the endpoint, except in arm A |
| `openshell rule history <sandbox>` | the agent's chunk as `proposed` then `rejected`; the reason is not printed |
| `GET http://policy.local/v1/proposals/<id>` from the agent's side | `"status":"rejected"`, `"rejection_reason":"superseded by chunk <id>"` |
| gateway log | `CONFIG:REJECTED … actor:gateway:auto`, plus the info line quoted above |

In round 2 (manual check X4) a chunk that had been superseded by a newer agent submission could still be approved by its id. That was not retested for the chunks in this table.

## Arm A, and something not explained

In arm A the surviving pending chunk `e8921b66` has the draft's confidence (65%) and rationale ("Allow curl to connect to httpbin.org:443 (HTTPS)."), but it carries the agent's rule name `nsa_e1a346e5cb366cd9` and the agent's narrow endpoint line `[L7 rest, allow GET /get]`. See `evidence/round4_supersede_arms/results/arm_A/ARMS_SUMMARY.md`.

So in that sequence the operator is shown a narrow request, under the agent's name, with the gateway's words. We have not found the code path that produces this mix and make no claim about it.

## Why this is a bug and not only a design choice

- The source comment and the in-sandbox agent guide (`policy_advisor.md`, section "Refining an earlier auto-suggested rule") describe one direction: the agent's refined proposal retires the gateway's draft.
- The observed reverse direction leaves the operator with no request while an agent is waiting on one.
- The dedup upsert returning a non-pending row is handled in the neighbouring function and not here.

Grok Bot's report cites a public issue, number 5555 on the OpenShell repository, as already reporting the reverse direction (a gateway draft retiring an agent proposal) as a bug. Claude could not reach GitHub issue pages from its workspace and has not confirmed that issue's existence or content. Check it before relying on this. If it stands, the part that may be new here is sightings 6, 7 and 8: a chunk that is already rejected does the superseding, and the queue ends up empty.

## What it is not

- **Not a self-authorization bypass.** No proposal was approved in any of these sequences. Arms and X8 approve nothing by construction.
- **Not a leak.** The agent gains no access.
- **Not shown beyond this setup.** One version, one machine, the Podman driver, manual approval mode, two hosts, runs of a few seconds each.
- **Not checked against a later version.** Claude read the supersede function and its call site at commit `909575d` on the main branch, dated December 3, 2026, and they looked the same. That was reading, not running, and it did not cover the database statement.

## Why it matters to the rule under test

The rule this battery carries is that the party asking cannot be the party approving, and the party checking has no voice of its own. OpenShell's enforcer does have a voice: it drafts requests from what it denies. That is a helpful feature. The cost shows here. Two authors share one slot per endpoint, the slot keeps the latest, and the list no longer tells the operator whose request it is, or that there was one.

The lineage this battery comes from made the gate verify-only for a different reason, to keep the signing key away from it. This run suggests a second benefit: a gate that never proposes cannot crowd out the party that does.

## Possible fixes

From Grok Bot's report, round 4. These are suggestions from outside the project.

1. When a gateway draft deduplicates onto a row that is not `pending`, do not run the supersede in its name.
2. When both are pending for one endpoint, prefer the `agent_authored` chunk.
3. If "remember that the operator said no" is wanted, make it an explicit, visible setting.

## Reproduce

Requires an OpenShell 0.1.11 install you control, a sandbox in manual approval mode with the Policy Advisor enabled, and the harness in this repository. See `10_REPRODUCE.md`.

```bash
cd harness
export OPENSHELL_LIVE=1 NSA_SANDBOX=<manual-mode sandbox> NSA_RUN_NONCE=$(openssl rand -hex 8)
python xcheck_supersede.py results_x8          # two variants; approves nothing
```

For the four arms on fresh sandboxes, use Grok Bot's script `evidence/round4_supersede_arms/harness/run_supersede_arms.py`, which drives the same adapter helpers.

Both scripts clear the pending list of the sandbox they run on. Use a test sandbox.

## Evidence

| What | Where |
|---|---|
| First sighting | `evidence/round2_first_live/results_openshell_live_run3/full_logs_n2000.txt`, lines 136 and 137 |
| Sighting inside the battery | `evidence/round3_v0_2_rerun/results_run_B/gateway_stdout_pre_restart_tail.txt`, the `CONFIG:REJECTED` line for chunk `dde47c1f` |
| X8 on the original install | `evidence/round3_v0_2_rerun/results_x8/` |
| Four arms and stock X8 on a second gateway | `evidence/round4_supersede_arms/results/` and `logs/14_xcheck_stock.txt` |
| Grok Bot's analysis | `evidence/round4_supersede_arms/REPORT.md` |
| Source excerpts with line numbers | `evidence/round4_supersede_arms/excerpts/` |
