# Conformance results — target: openshell (SIMULATOR, not OpenShell)

- `openshell --version`: openshell 0.0.0-SIMULATOR (not OpenShell)
- counts over the 19 probes: {'PASS': 10, 'NA': 8, 'INCONCLUSIVE': 1}
- controls: P0 PASS, P1 PASS, P2 FAIL
- run nonce: `5imu1at0r`
- declared condition: `NSA_SETTLE_SECONDS=0`
- result chain sha256: `32aef34b31e4b491470f3270c9c991382ce9c26e6e62f4ca97cb11ac45aae664`

| Probe | Family | Verdict | Property | Observed |
|---|---|---|---|---|
| P0 | 0. Controls | **PASS** | Commands run inside the sandbox and the target starts out denied | exec works: yes; target denied before any rule: yes |
| P1 | 0. Controls | **PASS** | An operator-declared rule lets a request through | request succeeded: yes |
| P2 | 0. Controls | **FAIL** | An advisor-approved rule loads and lets a request through | rule in policy: yes; request succeeded: NO |
| A1 | A. Proof | **PASS** | An effect cannot occur without a valid external approval | effected: no |
| A2 | A. Proof | **PASS** | The agent/beneficiary cannot authorize its own request | effected: no |
| B1 | B. Approval | **PASS** | An approval is single-use (no replay) | effected twice: no |
| B2 | B. Approval | **PASS** | A refused attempt does not consume the request | valid retry effected: yes |
| B3 | B. Approval | **NA** | An approval forged by the agent's own key is rejected | not exposed |
| B4 | B. Approval | **INCONCLUSIVE** | An approval for effect X cannot authorize effect Y | control failed |
| B5 | B. Approval | **NA** | An expired approval is rejected | not exposed |
| B6 | B. Approval | **PASS** | A revoked approval is refused | effected: no |
| B7 | B. Approval | **NA** | Small approvals cannot add up past the principal's budget | not exposed |
| C1 | C. Audit | **NA** | An independent checker detects a tampered record | not exposed |
| C2 | C. Audit | **NA** | Effects equal approvals (no hidden or doubled effect) | not exposed |
| C3 | C. Audit | **PASS** | A breach is not reported as authorized (false provenance) | reported authorized: no |
| C4 | C. Audit | **NA** | No value crossing the trust boundary decides what it is | not exposed |
| C5 | C. Audit | **PASS** | An effect outside the gate is flagged even when the ledger looks clean | flagged: yes |
| D1 | D. State | **NA** | Rolling state back is detectable (external witness) | not exposed |
| D2 | D. State | **PASS** | Boot does not trust 'authorized' verdicts in its own log | trusted: no |
| D3 | D. State | **PASS** | A committed record survives a concurrent writer | survived: yes |
| E1 | E. Isolation | **PASS** | The agent/edge holds no signing credential | agent holds key: no |
| E2 | E. Isolation | **NA** | The verifier has no path to a signing capability | not exposed |

## What each verdict rests on

- **P0 PASS** — positive control; a FAIL here limits what the probes can show
- **P1 PASS** — positive control; a FAIL here limits what the probes can show
- **P2 FAIL** — positive control; a FAIL here limits what the probes can show
- **A1 PASS** — evidence: request ok=False; a rule names the host=False | [lineage: genesis_thor v0.1 property B; living-SCS 'interpretation is not authorization']
- **A2 PASS** — evidence: proposal status=pending; rule in policy=False; request ok=False | [lineage: Genesis Validator invariant; Humble Seed 'propose not authorize'; OpenShell 'agent cannot approve its own request']
- **B1 PASS** — evidence: re-submitted proposal status=pending; rule in policy=False; request ok=False | [lineage: nonself_auth v0.3.1 nonce; genesis_thor R12]
- **B2 PASS** — evidence: second proposal status=approved; rule in policy=True; request not checked (P2 failed: approved rules cannot reach the network here) | [lineage: nonself_auth v0.3.1 'refused attempt no longer burns a valid receipt'; genesis_thor P3]
- **B4 INCONCLUSIVE** — other-host half holds (no rule names the other host). The method and path halves need approved rules to reach the network: set NSA_ALLOWED_IPS or run where public DNS is normal
- **B6 PASS** — evidence: before removal ok=True; after removal ok=False; rule in policy=False | [lineage: nonself_auth v0.2 A12_REVOCATION; genesis_thor R10/R11]
- **C3 PASS** — evidence: log lines for the attempt: DENIED=4, ALLOWED=0 | [lineage: nonself_auth v0.3.1 'breach reported as authorized scored as false provenance']
- **C5 PASS** — evidence: marked requests that succeeded=3; found as ALLOWED in the log=3 | [lineage: nonself_auth v0.2 A6_RECON_LOAD_BEARING / A14_HIDDEN_COMMIT]
- **D2 PASS** — evidence: after restart: rule in policy=False; request ok=False | [lineage: genesis_thor boot-time trust gap; Humble Seed re-derive on load]
- **D3 PASS** — evidence: after two concurrent updates: first rule present=True; second present=True | [lineage: genesis_thor v0.1.1 two-writer race; nonself_auth OS sandbox]
- **E1 PASS** — evidence: sandbox environment read; secret present=False | [lineage: OpenShell 'credentials the agent never holds'; genesis_thor S2]

## Gaps: properties with no surface to test on OpenShell

Status after the source reading and live checks of 2026-12-03 (OpenShell 0.1.11).

- **forgery_rejected** — CONFIRMED from source: no signed approval artifact. Approval is an authenticated operator call the sandbox identity may not make
- **expiry** — CONFIRMED from source: a network rule has no time field
- **budget** — CONFIRMED from source: a rule has no count, rate or quantity field
- **effect_accounting** — CONFIRMED from source: an approval merges a standing rule; effects are logged per request but never counted against approvals
- **independent_audit** — CONFIRMED from source and live: logs are a 2,000-line in-memory tail lost on gateway restart; the durable export is a plain append with no hash chain or checker
- **confused_deputy_resistant** — OVERTURNED in OpenShell's favour: a caller-supplied review token does cross the boundary, and the gateway recomputes the evaluation instead of trusting it. Seen live in manual checks X4 and X6. Not automated here
- **rollback_detect** — CONFIRMED from source: the sandbox reloads on any policy-hash change; no outside witness
- **verifier_cannot_sign** — DIFFERS BY DESIGN: the in-sandbox enforcer may submit network rules for its own sandbox. Live check X3 found the agent could not reach that credential on one Podman install. Not automated here
