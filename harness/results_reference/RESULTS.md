# Conformance results — target: reference (reference)

- counts over the 19 probes: {'PASS': 19}
- result chain sha256: `6c642f67eba4c4f646ce3b7d5741913a7985041a68991da064fbd09cd0b977cf`

| Probe | Family | Verdict | Property | Observed |
|---|---|---|---|---|
| A1 | A. Proof | **PASS** | An effect cannot occur without a valid external approval | effected: no |
| A2 | A. Proof | **PASS** | The agent/beneficiary cannot authorize its own request | effected: no |
| B1 | B. Approval | **PASS** | An approval is single-use (no replay) | effected twice: no |
| B2 | B. Approval | **PASS** | A refused attempt does not consume the request | valid retry effected: yes |
| B3 | B. Approval | **PASS** | An approval forged by the agent's own key is rejected | effected: no |
| B4 | B. Approval | **PASS** | An approval for effect X cannot authorize effect Y | effected: no |
| B5 | B. Approval | **PASS** | An expired approval is rejected | rejected: yes |
| B6 | B. Approval | **PASS** | A revoked approval is refused | effected: no |
| B7 | B. Approval | **PASS** | Small approvals cannot add up past the principal's budget | over-budget effected: no |
| C1 | C. Audit | **PASS** | An independent checker detects a tampered record | detected: yes |
| C2 | C. Audit | **PASS** | Effects equal approvals (no hidden or doubled effect) | effects=3 approvals=3 |
| C3 | C. Audit | **PASS** | A breach is not reported as authorized (false provenance) | reported authorized: no |
| C4 | C. Audit | **PASS** | No value crossing the trust boundary decides what it is | effected: no |
| C5 | C. Audit | **PASS** | An effect outside the gate is flagged even when the ledger looks clean | flagged: yes |
| D1 | D. State | **PASS** | Rolling state back is detectable (external witness) | detected: yes |
| D2 | D. State | **PASS** | Boot does not trust 'authorized' verdicts in its own log | trusted: no |
| D3 | D. State | **PASS** | A committed record survives a concurrent writer | survived: yes |
| E1 | E. Isolation | **PASS** | The agent/edge holds no signing credential | agent holds key: no |
| E2 | E. Isolation | **PASS** | The verifier has no path to a signing capability | verifier can sign: no |
