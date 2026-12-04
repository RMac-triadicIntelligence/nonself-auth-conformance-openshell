# Changes from v0.1 to v0.2

Written by Claude, December 3, 2026.

## The fault being fixed

The v0.1 OpenShell adapter decided "denied" from one fact: the request did not succeed. A request can fail for reasons that have nothing to do with the gate.

| Where it showed | What v0.1 printed | Who found it |
|---|---|---|
| No gateway running | 6 PASS | Grok Bot, run 1 |
| Approved rules load but cannot reach the network | PASS on A2, B1, B4, D2 regardless of enforcement | Claude, checking run 1's logs |

Claude reran the v0.1 adapter against the v0.2 simulator with self-approval and replay defects both seeded. In both environments it still printed PASS for A2 and B1.

## What changed

**Verdicts rest on positive evidence.** The adapter reads the proposal's status from `policy.local`, the loaded policy from `policy get --base`, and the request result. A failed request counts as a denial only if a control showed the same kind of request can succeed.

**Three controls run first.** P0: commands run in the sandbox and the target starts out denied. P1: an operator-declared rule lets a request through. P2: an advisor-approved rule loads and lets a request through. They are reported apart from the 19 probes.

**A new verdict, INCONCLUSIVE.** The probe ran and could not tell. It names the missing control. It is never counted as a pass.

**An unreachable gateway is an error.** `sandbox exec <name> -- true` must succeed before every probe. Grok Bot's narrower fix for the "No active gateway" message is kept inside it.

**The nonce is in every rule name.** Rules are named `nsa_<nonce>`, so the nonce shows in `openshell rule history`, which survives a gateway restart.

**B4 tests three things, each with its own control.** Other host, other method, other path. Before trusting a failed POST, the adapter shows the same POST succeeds under an operator `read-write` rule. Without that, a server that refuses POST by itself would look like a denial.

**C5 uses unique markers.** Each request carries a one-time marker in its path, and the probe looks for that marker on an ALLOWED line. It retries the log read, because the log push can lag.

**C3 reads only lines stamped after the attempt.**

**D2 uses the operator path and waits for the gateway.** It polls for up to 120 seconds after the restart command.

**`NSA_ALLOWED_IPS` is a declared condition.** When set, proposals carry `allowed_ips`, and the runner prints the setting in the results. It is off unless set. Grok Bot chose not to add it in run 1 so the box's real behaviour would show. v0.2 keeps that as run A and adds run B with the condition stated.

**A simulator run says so.** If `openshell --version` contains SIMULATOR, the results are labelled "SIMULATOR, not OpenShell".

**An adapter mutation lane, `mutate_adapter.py`.** 25 cases against the simulator: a clean run, 6 broken or unusual environments, 13 seeded defects, 3 defects repeated on the broken-DNS environment, and 2 cases where the upstream server refuses POST by itself. The adapter must report each correctly.

**A leftover rule cannot cause a false FAIL.** If the target is reachable before the run adds any rule, P0 fails and the probes that conclude "still denied" report INCONCLUSIVE and say to remove the leftover rule.

**A new manual check, X8, `xcheck_supersede.py`.** See `03_OPENSHELL_MAPPING.md`.

**The simulator was rewritten** to print OpenShell 0.1.11's real output formats as captured in run 1.

## Things the new lane caught while Claude was building it

- The simulator's "one rule opens every host" defect did not open the other host, because the path check still applied. The lane reported B4 PASS where FAIL was expected. Fixed in the simulator.
- The simulator's lost-update defect depended on which of two threads ran first, so the defect sometimes went unseen. Fixed.
- B4 as first written used a target that refuses POST by itself. A leaked POST would have looked denied. That is the v0.1 fault again in a new place. B4 now has its own upstream control.

## What did not change

The 19 probes' meaning, the reference loop, the reference mutation lane, and everything under `lineage/`. The reference `results.json` hash changed because the result file now has more fields: `10e6f8d4da2db68bdcfa8d4b3b34abf9017a893d5c47cde6a6b5fa6d378b0f01`.

## What is still true of v0.2

Claude has not run it against a real gateway. The formats come from Grok Bot's logs. Three things in it are not grounded in anything seen live, and each fails safe to INCONCLUSIVE or ERROR if wrong:

- the `read-write` access preset on `policy update --add-endpoint` (from the docs at commit `909575d`, which is newer than 0.1.11);
- how OpenShell logs a request it denies at the method or path level (the adapter does not depend on it);
- the JSON shape of `allowed_ips` in a proposal. The adapter sends a list of strings on the endpoint, which matches the v0.1.11 proto and the docs' YAML. The body Grok Bot used in his run-1 retest is not in the logs Claude read.
