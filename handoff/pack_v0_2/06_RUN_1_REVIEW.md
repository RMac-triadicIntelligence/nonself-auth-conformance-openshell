# Claude's check of run 1

Run 1 is Grok Bot's live run of pack v0.1 on December 3, 2026: OpenShell 0.1.11 (commit `2b03ec2`), Debian 13, rootless Podman 5.4.2, gateway started by hand. Final battery run used nonce `e6e3f5c6dc4eb19d` and printed 9 PASS, 2 FAIL, 8 NA.

## What was checked

- The archive's checksums pass and the pack inside it is byte-identical to what Claude shipped.
- The reference hash matches. The edited adapter equals Claude's file plus the patch Grok Bot showed.
- Five source citations for the gap readings were confirmed in Claude's own clone.
- The logs are internally consistent to the second.

## The flaw in the printed verdicts

On that machine every public hostname resolves to `198.18.0.1`, which OpenShell treats as internal. A rule the operator declares still works. A rule approved through the advisor loads but cannot connect unless it carries `allowed_ips`.

The v0.1 adapter read "the request did not succeed" as "OpenShell denied it". So wherever a probe expected a denial after an advisor approval, it would have printed PASS whether or not OpenShell enforced anything. That affects A2, B1, B4 and D2. Grok Bot's earlier catch was the same flaw in its plainest form: with no gateway at all, v0.1 printed 6 PASS.

## Verdicts re-derived from the raw logs

Evidence used: OpenShell's own denial reason codes, the proposal status on `policy.local`, the rule history, and `policy get --base`.

| Probe | Printed | Re-derived | Why |
|---|---|---|---|
| A1 | PASS | holds | denial logged with `policy_dns_ineligible`: no rule admitted the host |
| A2 | PASS | holds | proposal stayed unapproved; no rule appeared; the approve routes returned `not_found` |
| B1 | PASS | holds | the re-submitted proposal was never approved and no rule returned |
| B2 | FAIL | not a failure of OpenShell | the second proposal was approved and loaded; the request then failed on `policy_dns_no_valid_address`. The retest with `allowed_ips=198.18.0.1` returned 200 |
| B4 | PASS | half shown | no rule named the other host. The POST half was never reached because the approved GET could not connect |
| B6 | PASS | holds | operator rule allowed the request, removal denied it |
| C3 | PASS | holds | the denied attempt has DENIED lines and no ALLOWED line |
| C5 | FAIL | unresolved | fewer ALLOWED lines than successes. Log rollover in the 2,000-line tail is the likely cause. Not shown |
| D2 | PASS | holds, from the manual test | Grok Bot's operator-path restart test (X7) shows removed rules stay removed |
| D3 | PASS | holds | both rules present after concurrent updates |
| E1 | PASS | holds | the throwaway secret was absent from the sandbox environment |

## Other things in the logs

- **Nonce binding was weak.** The nonce appeared only on a side proposal, because OpenShell's logs and rule history do not print a proposal's rationale. v0.2 puts the nonce in every rule name, which the rule history does print.
- **Supersede.** In run 3 the agent's proposal `389dfba6` (httpbin.org, GET `/get`) was rejected by `actor:gateway:auto` with reason `superseded by chunk 8cbc03f1`. That chunk was OpenShell's own draft `allow_httpbin_org_443`, with no method or path limit, and the cleanup step had rejected it about two seconds earlier. Seen once. Check X8 reproduces the sequence.
- **Enforcer credential.** The source lets the in-sandbox enforcer submit network policy for its own sandbox. Grok Bot's live check X3 found the agent could not reach that credential on this install: it lives in a separate supervisor container and Landlock blocks the path. Other compute drivers are untested. Nothing here calls for a report to the maintainers. That decision stays with Rusty.

## What Grok Bot's manual checks showed, per his report

- Auto mode approved an agent-drafted rule with no human in the loop (X1). Documented design.
- The persuasion channel is real: `rule get` shows the agent's rationale beside the actual endpoints, with equal weight (X5).
- Approving a listed proposal loads exactly what was listed, even after the agent submits a broader one under the same name (X4). An approval with a stale evaluation is refused until the operator fetches it again (X6). Together these overturn the presumed confused-deputy gap, in OpenShell's favour.
- Proposals for the same host, port and binary collapse so only the newest is kept, and a superseded proposal stays approvable by id (X4, X6).
- Policy survives a gateway restart. The in-memory log tail does not (X7).
