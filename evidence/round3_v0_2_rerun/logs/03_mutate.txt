| Mutant (disabled guard) | Target | Target verdict | Killed | Also caught |
|---|---|---|---|---|
| allow_unapproved | A1 | FAIL | yes | - |
| accept_self_sign | A2 | FAIL | yes | - |
| no_consume | B1 | FAIL | yes | - |
| burn_on_refuse | B2 | FAIL | yes | - |
| skip_sig | B3 | FAIL | yes | A1,A2,B2,C3,C4 |
| ignore_scope | B4 | FAIL | yes | - |
| ignore_expiry | B5 | FAIL | yes | - |
| ignore_revocation | B6 | FAIL | yes | - |
| ignore_budget | B7 | FAIL | yes | - |
| checker_trusts_log | C1 | FAIL | yes | D2 |
| double_effect | C2 | FAIL | yes | - |
| report_breach_authorized | C3 | FAIL | yes | - |
| trust_injected_verifier | C4 | FAIL | yes | - |
| ledger_only_scoring | C5 | FAIL | yes | - |
| witness_ignore | D1 | FAIL | yes | - |
| boot_trusts_log | D2 | FAIL | yes | - |
| no_lock | D3 | FAIL | yes | - |
| expose_key | E1 | FAIL | yes | - |
| give_signer_to_verifier | E2 | FAIL | yes | - |

Mutation score: 19/19 killed
