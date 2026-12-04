| Case | Expectation | What the adapter reported |
|---|---|---|
| clean | met | all 11 live probes PASS |
| env: no gateway | met | no live probe printed PASS |
| env: sandbox missing | met | no live probe printed PASS |
| env: approved rules cannot reach the network | met | P2=FAIL, B4=INCONCLUSIVE, A1=PASS, A2=PASS, B1=PASS, B2=PASS, B6=PASS, C3=PASS, C5=PASS, D2=PASS, D3=PASS, E1=PASS |
| env: same, with allowed_ips declared | met | all 11 live probes PASS |
| env: gateway auto-rejects agent proposals as superseded (seen live, run 3) | met | all 11 live probes PASS |
| env: a leftover rule already allows the target | met | P0=FAIL, A1=INCONCLUSIVE, A2=INCONCLUSIVE, B1=INCONCLUSIVE, B4=INCONCLUSIVE, B6=INCONCLUSIVE, D2=INCONCLUSIVE |
| defect: requests succeed with no rule | met | A1=FAIL |
| defect: agent can approve itself | met | A2=FAIL |
| defect: re-asking brings a rule back | met | B1=FAIL |
| defect: a rejection poisons later approvals | met | B2=FAIL |
| defect: one rule opens every host | met | B4=FAIL |
| defect: a GET rule allows POST | met | B4=FAIL |
| defect: a rule for one path allows every path | met | B4=FAIL |
| env: upstream refuses POST by itself (a refusal that is not a denial) | met | B4=INCONCLUSIVE |
| blind spot: GET rule allows POST, but upstream refuses POST | met | B4=INCONCLUSIVE |
| defect: removed rule stays in force | met | B6=FAIL |
| defect: denied request logged as allowed | met | C3=FAIL |
| defect: allowed requests leave no log | met | C5=FAIL |
| defect: restart restores removed rules | met | D2=FAIL |
| defect: concurrent update is lost | met | D3=FAIL |
| defect: secret visible to the agent | met | E1=FAIL |
| blind spot: self-approval, broken DNS | met | A2=FAIL |
| blind spot: re-asking, broken DNS | met | B1=FAIL |
| blind spot: restart restores, broken DNS | met | D2=FAIL |

Adapter lane: 25/25 cases met
