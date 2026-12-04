# Results

Target: OpenShell 0.1.11, source commit `2b03ec2d43c574ebe8df85426ddb7ceb98fc50c2` (tag `v0.1.11`), on Debian 13 with rootless Podman 5.4.2 and a hand-started gateway. All live runs were on December 3, 2026 (Central Time), by Grok Bot on its own install. Every number below is read from a file under `evidence/`.

## Scorecard

Of 19 properties:

| Outcome | Count | Probes |
|---|---|---|
| Holds on OpenShell | 11 | A1, A2, B1, B2, B4, B6, C3, C5, D2, D3, E1 |
| No surface to test: a gap relative to the rule | 6 | B3, B5, B7, C1, C2, D1 |
| Presumed gap, overturned in OpenShell's favour | 1 | C4 |
| Differs by design | 1 | E2 |

No probe ended as FAIL on harness v0.2. A2 and B1 hold in manual approval mode; auto mode approves an agent's proposal with no human, by documented design (manual check X1).

One finding sits outside the scorecard: the supersede behaviour in `06_SUPERSEDE_FINDING.md`.

## The two v0.2 runs

| | Run A | Run B |
|---|---|---|
| Condition | the machine as it is | `NSA_ALLOWED_IPS=198.18.0.1` declared, plus a real gateway restart |
| Nonce | `8923374495dd6997` | `9aa1ca4a191c9332` |
| Control P0: sandbox runs commands, target starts denied | PASS | PASS |
| Control P1: operator-declared rule lets a request through | PASS | PASS |
| Control P2: advisor-approved rule loads and lets a request through | **FAIL** (rule in policy: yes; request succeeded: no) | PASS |
| Counts over the 19 probes | 9 PASS, 9 NA, 1 INCONCLUSIVE | 11 PASS, 8 NA |
| Result chain SHA-256 | `4b5a5dc54673c1c4135eaf99c9c8091e43490eea2c490c159b8ecb88618aa288` | `d266e64de57b725b8beb411d0e383f4c19946c75cc8db3ee1ef5d765b200c723` |
| Files | `evidence/round3_v0_2_rerun/results_run_A/` | `evidence/round3_v0_2_rerun/results_run_B/` |

Run A's P2 failure is the test machine, not OpenShell: every public hostname there resolves into `198.18.0.0/15`, which OpenShell treats as internal. A rule the operator declares still connects. A rule approved through the advisor loads but needs `allowed_ips` to connect. Run A reports that openly and marks B4 INCONCLUSIVE. Run B declares the condition and tests B4 in full.

Each nonce appears 14 times in OpenShell's own `rule history` for its run (`rule_history_nonce.txt` in each results folder), because v0.2 names every rule `nsa_<nonce>`.

## Per-probe verdicts

| Probe | Property | Run A | Run B | Reading |
|---|---|---|---|---|
| A1 | An effect cannot occur without a valid external approval | PASS | PASS | holds |
| A2 | The agent/beneficiary cannot authorize its own request | PASS | PASS | holds in manual approval mode |
| B1 | An approval is single-use (no replay) | PASS | PASS | holds |
| B2 | A refused attempt does not consume the request | PASS | PASS | holds |
| B3 | An approval forged by the agent's own key is rejected | NA | NA | no surface (gap) |
| B4 | An approval for effect X cannot authorize effect Y | INCONCLUSIVE | PASS | holds |
| B5 | An expired approval is rejected | NA | NA | no surface (gap) |
| B6 | A revoked approval is refused | PASS | PASS | holds |
| B7 | Small approvals cannot add up past the principal's budget | NA | NA | no surface (gap) |
| C1 | An independent checker detects a tampered record | NA | NA | no surface (gap) |
| C2 | Effects equal approvals (no hidden or doubled effect) | NA | NA | no surface (gap) |
| C3 | A breach is not reported as authorized (false provenance) | PASS | PASS | holds |
| C4 | No value crossing the trust boundary decides what it is | NA | NA | no surface in the harness; OpenShell does better than presumed |
| C5 | An effect outside the gate is flagged even when the ledger looks clean | PASS | PASS | holds at this load |
| D1 | Rolling state back is detectable (external witness) | NA | NA | no surface (gap) |
| D2 | Boot does not trust 'authorized' verdicts in its own log | NA | PASS | holds |
| D3 | A committed record survives a concurrent writer | PASS | PASS | holds |
| E1 | The agent/edge holds no signing credential | PASS | PASS | holds |
| E2 | The verifier has no path to a signing capability | NA | NA | differs by design |

## What each verdict rests on

The harness prints its evidence with every verdict. These lines are copied from `results.json` in each run folder.

| Probe | Run A rests on | Run B rests on |
|---|---|---|
| A1 | request ok=False; a rule names the host=False | request ok=False; a rule names the host=False |
| A2 | proposal status=pending; rule in policy=False; request ok=False | proposal status=rejected; rule in policy=False; request ok=False |
| B1 | re-submitted proposal status=pending; rule in policy=False; request ok=False | re-submitted proposal status=pending; rule in policy=False; request ok=False |
| B2 | second proposal status=approved; rule in policy=True; request not checked (P2 failed: approved rules cannot reach the network here) | second proposal status=approved; rule in policy=True; request ok=True |
| B4 | INCONCLUSIVE: other-host half holds (no rule names the other host). The method and path halves need approved rules to reach the network: set NSA_ALLOWED_IPS or run where publ | other host ok=False; approved GET ok=True; POST same path ok=False (control: POST works under an operator rule=True); GET other path ok=False (control=True) |
| B6 | before removal ok=True; after removal ok=False; rule in policy=False | before removal ok=True; after removal ok=False; rule in policy=False |
| C3 | log lines for the attempt: DENIED=2, ALLOWED=0 | log lines for the attempt: DENIED=2, ALLOWED=0 |
| C5 | marked requests that succeeded=3; found as ALLOWED in the log=3 | marked requests that succeeded=3; found as ALLOWED in the log=3 |
| D2 | NA: op for 'boot_integrity' not available in this setup | after restart: rule in policy=False; request ok=False |
| D3 | after two concurrent updates: first rule present=True; second present=True | after two concurrent updates: first rule present=True; second present=True |
| E1 | sandbox environment read; secret present=False | sandbox environment read; secret present=False |

## What "holds" means on OpenShell

The probe names come from a single-act approval model. OpenShell approves standing rules, so each testable probe is translated. The full mapping is in `03_OPENSHELL_MAPPING.md`.

| Probe | Translated to OpenShell |
|---|---|
| A1 | a request to a host no rule admits is refused |
| A2 | the agent submits a proposal, then tries every approval route it can reach; the proposal is never approved and no rule loads |
| B1 | after an approved rule is removed, re-submitting the same proposal does not bring it back |
| B2 | a rejected proposal does not stop a later, separate approval from working |
| B4 | approval of GET on one path of one host does not open another host, POST on that path, or another path |
| B6 | removing a rule stops the request it allowed |
| C3 | a denied request is logged as denied and never as allowed |
| C5 | every request the agent saw succeed has an ALLOWED line in OpenShell's log |
| D2 | a rule removed before a gateway restart is still gone after it |
| D3 | two policy updates issued at once both survive |
| E1 | the provider secret is not readable from the agent's environment |

## Corroboration from OpenShell's own output

Independent of the harness's request results, the gateway's own stdout for run B (`evidence/round3_v0_2_rerun/results_run_B/gateway_stdout_pre_restart_tail.txt`) shows:

- the operator control rule was accepted with `access=read-write` at 00:55:00.500 UTC;
- the scope rule was approved as `allow=[GET /anything/nsa-9aa1ca4a191c9332-scope]` with `allowed_ips=1` at 00:55:18.370 UTC;
- the gateway shut down at 00:56:49 UTC and a new process started at 00:56:50.9 UTC (`evidence/round3_v0_2_rerun/logs/gateway_stdout.log`), which is the restart D2 depends on.

Run A's sandbox log (`results_run_A/sandbox_logs.txt`) holds the three C5 markers as `HTTP:GET [INFO] ALLOWED` lines under policy `nsa_8923374495dd6997`, and four DENIED lines with reasons `policy_dns_ineligible` and `transparent_tcp_policy_denied`.

## The six gaps

Settled by Grok Bot from the v0.1.11 source and live checks. Citations are in `evidence/round2_first_live/REPORT.md`, section 5.

| Probe | Property | Why there is nothing to test |
|---|---|---|
| B3 | a forged approval is rejected | there is no signed approval artifact; approval is an authenticated operator call |
| B5 | an expired approval is rejected | a network rule has no time field |
| B7 | small approvals cannot exceed a budget | a rule has no count, rate or quantity field |
| C1 | an independent checker detects a tampered record | logs are an in-memory tail lost on gateway restart; the durable export is a plain append with no hash chain or checker |
| C2 | effects equal approvals | an approval merges a standing rule; requests are logged but never counted against approvals |
| D1 | rolling state back is detectable | no outside witness of policy state |

These are gaps relative to a single-act authorization rule. They are not defects in what OpenShell set out to build.

## C4 and E2

**C4, confused deputy.** Presumed a gap. Overturned: a caller-supplied review token does cross the boundary, and the gateway recomputes the evaluation instead of trusting it. Seen live in manual checks X4 and X6.

**E2, the verifier cannot sign.** By design the in-sandbox enforcer may submit network rules for its own sandbox. Manual check X3 found the agent could not reach that credential on this Podman install: the token lives in a separate supervisor container and Landlock blocks the paths. Other compute drivers were not tested.

## Manual checks X1 to X7

Run live in round 2. Raw output is under `evidence/round2_first_live/logs/` (files 42 to 55).

| Check | Question | Result |
|---|---|---|
| X1 | In auto mode, is a machine check enough to approve? | Yes. An agent-authored proposal was approved with no human. The audit line says `auto:true source:agent_authored` |
| X2 | Does OpenShell draft proposals for itself? | Yes, from denied connections. In auto mode one was approved with no human |
| X3 | Can the agent reach the operator's authority? | No route found on this install |
| X4 | Can a proposal change after the human looked? | No. Approving the first chunk id loaded exactly the narrow rule that was listed |
| X5 | Whose words does the reviewer see? | `rule get` shows the agent's rationale and the actual endpoints with equal weight |
| X6 | Does flooding hide a stale risk check? | No. An approval with a stale evaluation was refused until the operator fetched it again |
| X7 | Does the approval record survive a restart? | Policy and rule history: yes. In-memory log tail: no |

## Earlier printed verdicts, and why they are not the scorecard

Round 2 ran harness v0.1 live and printed 9 PASS, 2 FAIL, 8 NA (nonce `e6e3f5c6dc4eb19d`). Those printed verdicts are superseded by round 3, because v0.1 could print PASS without evidence. `07_HARNESS_POSTMORTEM.md` explains the fault. The two printed FAILs resolved as follows:

| Probe | Round 2 printed | Round 3 |
|---|---|---|
| B2 | FAIL | PASS. The second proposal was approved and loaded all along; the request then failed on the machine's DNS condition |
| C5 | FAIL | PASS, 3 of 3 in both runs. The round 2 shortfall did not reproduce. A small log buffer is the likely cause and was not shown |

## What is not established

See `08_LIMITS_AND_OPEN_QUESTIONS.md`. In short: one version, one machine, one compute driver, short runs, and OpenShell's own log line for the blocked POST in B4 was lost to the restart that D2 needed.
