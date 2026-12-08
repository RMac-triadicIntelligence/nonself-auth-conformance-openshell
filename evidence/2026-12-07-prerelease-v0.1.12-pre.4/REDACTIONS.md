# Redactions

Review tokens found in the raw files were replaced in place by `<redacted review_token sha256=HASH>`. Hash = SHA-256 of the original value. The values were never printed.

| sha256 of the original value | occurrences | files |
|---|---|---|
| `d3baa1049c5a241187422865c7f4278752302fd477eaf13497aa3b12a27c7418` | 4 | `01_live_repro/results/approve_by_id/approve_by_id_raw.txt`, `01_live_repro/results/approve_by_id/arm_C_setup/C_broad_rejected_then_narrow_3_narrow_right_after_submit.json`, `01_live_repro/results/approve_by_id/arm_C_setup/C_broad_rejected_then_narrow_4_narrow_after_watch.json` |
| `e2959ed1d93de79c3aba8d685b5cfcd171e3eabe518e05e63d81b9da6bbe8f69` | 2 | `01_live_repro/results/arm_D/D_different_host_control_3_narrow_right_after_submit.json`, `01_live_repro/results/arm_D/D_different_host_control_4_narrow_after_watch.json` |
| `47505164ba440ca57a3033f8ec24a53c2034fd2da630be3dd03c7dc4fedd9c2d` | 4 | `01_live_repro/results/xcheck_stock/A_draft_rejected_first_3_narrow_right_after_submit.json`, `01_live_repro/results/xcheck_stock/A_draft_rejected_first_4_narrow_after_watch.json`, `01_live_repro/results/xcheck_stock/B_draft_left_pending_3_narrow_right_after_submit.json`, `01_live_repro/results/xcheck_stock/B_draft_left_pending_4_narrow_after_watch.json` |
| `ad5a2b2926bc0026213babac49b67f2c75ce1299aa524569d50e9443672e7e0b` | 6 | `01_live_repro/results/arm_A/A_clean_agent_only_3_narrow_right_after_submit.json`, `01_live_repro/results/arm_A/A_clean_agent_only_4_narrow_after_watch.json`, `01_live_repro/results/arm_B/B_broad_pending_then_narrow_3_narrow_right_after_submit.json`, `01_live_repro/results/arm_B/B_broad_pending_then_narrow_4_narrow_after_watch.json`, `01_live_repro/results/arm_C/C_broad_rejected_then_narrow_3_narrow_right_after_submit.json`, `01_live_repro/results/arm_C/C_broad_rejected_then_narrow_4_narrow_after_watch.json` |

Nothing else was found by the scan.

## Editorial removals (not secrets)

In `01_live_repro/REPORT.md`, `02_hand_run_arm_c/REPORT.md`, `03_prefiling_checks_v1/REPORT.md` and `04_filing_v2/REPORT.md`:

- the byline suffix naming a separate private project was removed;
- the one-paragraph "Disclosure" about private material the author's assistant had been exposed to was replaced by `[A private-disclosure paragraph was removed from this public copy.]`, because that material is not part of this repository;
- in `04_filing_v2/REPORT.md`, one phrase naming that project was shortened to "Rusty's user-story line".

The unedited reports are with the author. The public issue body was not touched.
