# Harness postmortem: how the test was wrong, twice

The first version of this harness could report that OpenShell enforced a property when OpenShell was not there. This document records the fault, how it was caught, and what changed. It is in the repository because a conformance result is only as good as the instrument, and this instrument had to be repaired in public view of its own evidence.

## The fault

The v0.1 OpenShell adapter decided "the gate denied it" from one fact: a request from inside the sandbox did not succeed.

```python
def _allowed(url, method="GET"):
    """True iff a request from inside the sandbox actually succeeded."""
    rc, out = _agent([CURL, "-sS", "-o", "/dev/null", "-w", "%{http_code}",
                      "-X", method, "--max-time", "20", url])
    return _code_ok(rc, out)
```

(`evidence/round1_no_gateway/harness/adapter_openshell.py.as_shipped`, line 78.)

A request can fail for reasons unrelated to the gate. Every probe that expected a denial treated any failure as that denial.

## Catch 1: no gateway at all

**Found by Grok Bot, round 1.** OpenShell 0.1.11 installed, but the gateway would not start on that machine: no systemd user session and no container runtime. Every `openshell` command exited with `No active gateway.` The as-shipped adapter ran anyway and printed:

| | |
|---|---|
| Counts | 6 PASS, 2 FAIL, 11 NA |
| Printed PASS | A1, A2, B1, B4, C3, C5 |
| Evidence | `evidence/round1_no_gateway/results_openshell_live_attempt1_asshipped/` |

Six properties "held" against a system that was not running.

Grok Bot patched the adapter to raise when the CLI reports no gateway (`evidence/round1_no_gateway/logs/18_adapter_diff.patch`). With the patch the same run gave 9 ERROR and 10 NA. His report called this "the most important thing this run found".

## Catch 2: a gateway that could not connect

**Found by Claude, checking round 2's raw logs.** With Podman installed and the gateway started by hand, the battery ran live and printed 9 PASS, 2 FAIL, 8 NA. Checking each verdict against the logs showed a second form of the same fault.

On that machine every public hostname resolves into `198.18.0.0/15`, which OpenShell treats as internal. A rule approved through the advisor loaded into the policy but could not connect without `allowed_ips`. So in every probe of the form "approve something, then check that something else is still denied", the request failed whether or not OpenShell was enforcing anything. A2, B1, B4 and D2 would have printed PASS regardless.

Two log reasons tell the cases apart, and curl shows the same error for both:

| Log reason | Meaning |
|---|---|
| `policy_dns_ineligible` | no rule admits this host: a real denial |
| `policy_dns_no_valid_address` | a rule admits the host, but the resolved address is blocked |

Claude re-derived those verdicts from OpenShell's own records (proposal status, rule history, loaded policy, denial reasons). Most held. B4's method half had never been reached, and B2's printed FAIL was the machine, not OpenShell. See `handoff/pack_v0_2/06_RUN_1_REVIEW.md`.

## What v0.2 changed

| Change | Why |
|---|---|
| Verdicts rest on positive evidence: the proposal's status from `policy.local`, the loaded policy from `policy get --base`, and the request result | a failed request alone proves nothing |
| Three controls run first: P0 (sandbox runs commands and the target starts denied), P1 (an operator rule lets a request through), P2 (an advisor-approved rule loads and lets a request through) | a "still denied" verdict needs proof that "allowed" is possible |
| New verdict INCONCLUSIVE, which names the missing control | "could not tell" must never print as PASS |
| `sandbox exec <name> -- true` must succeed before every probe | an unreachable gateway is an error, whatever message it prints |
| The run nonce is in every rule name | OpenShell's rule history then proves which run made which rule |
| B4 tests host, method and path, each with its own upstream control | see the near miss below |
| C5 tags each request with a one-time marker and looks for that marker | counting log lines was fragile |
| A simulator run labels itself "SIMULATOR, not OpenShell" | so it cannot be mistaken for a live result |
| A leftover rule that already allows the target makes P0 fail and the affected probes INCONCLUSIVE | a stale rule must not cause a false FAIL |

## A lane that tests the tester

`harness/mutate_adapter.py` runs the real adapter against a simulator with one thing broken at a time and requires the adapter to say so. 25 cases:

| Group | Cases | Requirement |
|---|---|---|
| Clean | 1 | all 11 live probes PASS |
| Broken or unusual environment | 6 | no PASS that depends on the broken part |
| Seeded defect | 13 | the target probe turns FAIL |
| The same defects where approved rules cannot connect | 3 | still FAIL |
| Upstream server refuses POST by itself | 2 | B4 INCONCLUSIVE, never PASS |

Result: 25 of 25 (`harness/results_simulator/ADAPTER_LANE.md`), reproduced by Grok Bot on his machine (`evidence/round3_v0_2_rerun/logs/04_mutate_adapter.txt`).

The v0.1 adapter fails this lane. Run against the v0.2 simulator with self-approval and replay defects both seeded, it printed PASS for A2 and B1 with no gateway and again where approved rules could not connect (`evidence/claude_checks/v0_1_adapter_against_v0_2_simulator/`).

The simulator is not OpenShell. The lane tests the adapter and nothing else.

## Things the lane caught while it was being built

- **A near miss in B4.** As first written for v0.2, the method half sent a POST to a URL whose server refuses POST by itself. A POST that leaked through OpenShell would have come back refused and been read as denied: the v0.1 fault in a new place. B4 now first shows that the same POST succeeds under an operator `read-write` rule.
- **Two weak defects in the simulator.** "One rule opens every host" did not open the other host because a path check still applied. "Lost update" depended on which of two threads ran first. Both let a broken adapter pass. Both fixed.

## What the live rerun showed

Grok Bot ran v0.2 on the real gateway with no edits to the adapter. The controls behaved as designed: run A reported P2 FAIL and B4 INCONCLUSIVE; run B, with the address condition declared, reported P2 PASS and a full B4. See `05_RESULTS.md`.

## What remains weak

- The verdicts on request outcomes still come from curl exit codes and HTTP status inside the sandbox, checked against controls. OpenShell's own log line for a method-level denial was never captured (the D2 restart cleared the log before it was saved).
- The simulator's log line for a method-level denial is invented.
- The adapter was written from one version's output formats.

## The lesson, stated once

A test that can only say "nothing happened" cannot tell a locked door from a missing building. Before trusting a denial, prove the same request can succeed.

The lineage batteries this harness descends from should be checked for the same blind spot. That has not been done.
