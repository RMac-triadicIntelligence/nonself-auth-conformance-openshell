# Timeline

All of it happened on one day, December 3, 2026 in Central Time. Times below are UTC, taken from the evidence files; Central Time is UTC minus 6 hours. From the first failed start to the last arm is five hours and forty minutes.

| UTC | Central | Event | Evidence |
|---|---|---|---|
| Dec 3, about 19:30 | 1:30 PM | The conductor chooses OpenShell as the first outside target. The builder writes pack v0.1: 19 probes, a reference loop, a mutation lane, an OpenShell adapter it cannot run. | `handoff/pack_v0_1/` |
| 20:19 to 20:25 | 2:19 PM | **Round 1.** OpenShell 0.1.11 installs. The gateway will not start: no systemd user session, no container runtime. The as-shipped adapter prints 6 PASS anyway. The runner patches it; the same run then gives 9 ERROR. | `evidence/round1_no_gateway/` |
| about 20:30 | 2:30 PM | The conductor authorizes Podman and a hand-started gateway on that machine. | `evidence/round2_first_live/REPORT.md`, section 3 |
| 20:38:08 | 2:38 PM | Sandbox `nsa-probe` is created. | rule history |
| 20:38:09 | | The gateway drafts `allow_httpbin_org_443` (chunk `8cbc03f1`) from a denied connection. | rule history |
| 20:38:37 | | The harness's cleanup step rejects that draft. | rule history |
| 20:38:39 | | **First supersede.** The agent's proposal `389dfba6` is rejected by `gateway:auto` as superseded by `8cbc03f1`. Nobody notices yet. | `round2_first_live/results_openshell_live_run3/full_logs_n2000.txt`, line 137 |
| 20:40:50 | 2:40 PM | Run 3 completes: 8 PASS, 1 FAIL, 10 NA. | `results_openshell_live_run3/` |
| 20:53:02 | 2:53 PM | Run 4 completes: 9 PASS, 2 FAIL, 8 NA. Manual checks X1 to X7 follow. | `results_openshell_live_run4/`, `logs/42` to `55` |
| about 21:00 to 21:20 | 3:00 PM | The builder checks the archive against its raw logs, finds that four of the printed PASS verdicts could not have failed on that machine, re-derives them from OpenShell's own records, and spots the supersede line. | `handoff/pack_v0_2/06_RUN_1_REVIEW.md` |
| 21:21 onward | 3:21 PM | The conductor says "Go". The builder writes harness v0.2: evidence-based verdicts, three controls, INCONCLUSIVE, the nonce in every rule name, an adapter test lane, and check X8. | `handoff/pack_v0_2/CHANGES_v0_2.md` |
| Dec 4, 00:49:58 to 00:53:07 | 6:49 PM | **Round 3, run A.** The machine as it is. P2 FAIL, B4 INCONCLUSIVE, 9 PASS. As designed. | `evidence/round3_v0_2_rerun/results_run_A/` |
| 00:53:47 to 00:57:22 | 6:53 PM | **Run B.** `allowed_ips` declared. All controls pass. 11 PASS, 8 NA. B4 answered in full. | `results_run_B/` |
| 00:54:21 | | The supersede fires inside run B, on probe A2's proposal. | `results_run_B/gateway_stdout_pre_restart_tail.txt` |
| 00:56:49 to 00:56:51 | | The gateway is stopped and started for D2. | `logs/gateway_stdout.log` |
| 00:57:45 to 00:58:01 | 6:57 PM | **X8.** Both variants: the agent's proposal is rejected as superseded by the draft rejected four hours earlier. Pending list empty. | `results_x8/` |
| about 01:50 | 7:50 PM | The builder traces the mechanism in the source. The runner sets up a second gateway with its own state directory and five fresh sandboxes. | `evidence/round4_supersede_arms/logs/02` to `06` |
| 01:58:24 to 01:59:30 | 7:58 PM | **Round 4.** Arms A to D. The reversal reproduces on sandboxes with no history, on two hosts. | `evidence/round4_supersede_arms/results/` |
| about 02:00 | 8:00 PM | The second gateway is torn down. Its registration had overwritten the original gateway's client certificates; the runner restores them and confirms the original install matches its earlier snapshot. | `logs/15` to `19`, `harness/DEVIATIONS.md` in that folder |

## Counts for the day

| | |
|---|---|
| Harness versions | 2 |
| Live rounds | 4 |
| Battery runs against a real gateway | 4 (two on v0.1, two on v0.2) |
| Faults found in the harness | 2, plus one near miss caught before release |
| Faults found in OpenShell by the 19 probes | 0 |
| Findings outside the probes | 1, the supersede |
| Edits the runner needed to make to the v0.2 adapter | 0 |
