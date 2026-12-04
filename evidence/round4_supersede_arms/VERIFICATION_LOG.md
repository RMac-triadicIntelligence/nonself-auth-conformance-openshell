# VERIFICATION_LOG — supersede feature/bug (2026-12-03 CT)

## Intake
- v0.2 brief sha256 `6b67b11774fcaa732b23900149215a279ed0b5390a172fffb596cdf9904e817a`
- v0.2 pack sha256 `4ae5a092677425cb55f07dd3e1a3718fffab774997f8a03981129919c1bf5d4c`
- Copied to `00_original_upload/`. Secret-scan clean. No sealed-named files opened.
- 2026-11-09 sealed exposure disclosed in REPORT.

## Source
- Clone `https://github.com/NVIDIA/OpenShell.git` → checkout `2b03ec2d43c574ebe8df85426ddb7ceb98fc50c2`.
- Excerpts under `excerpts/01_*.txt` … `09_*`.
- Public issue #5555 fetched read-only.

## Original install snapshot (before)
- Connected `:17670`, sandboxes nsa-probe/nsa-x2, policy hash `15608d86…`, history 248, provider nsa-throwaway (`logs/01_original_install_before.txt`).

## Second gateway
- Certs + `openshell-gateway` on `:18770`, name `nsa-clean`, `XDG_STATE_HOME` under workspace.
- Sandboxes nsa-arm-a..d + nsa-supersede-clean created; advisor on; manual mode.
- Arms A–D via `harness/run_supersede_arms.py` (no adapter edits). Nonce master `e1a346e5cb366cd9`.
- Stock xcheck nonce `05baaa0fb3335d0f`.

## Teardown
- Deleted gw2 sandboxes; killed gw2 pid; removed `nsa-clean` registration; selected `openshell`.
- Restored CLI mTLS PEMs overwritten by `gateway add` (see DEVIATIONS).
- After: Connected, same sandboxes/hash/history 248 (`logs/19_original_install_after.txt`). Port 18770 closed.
