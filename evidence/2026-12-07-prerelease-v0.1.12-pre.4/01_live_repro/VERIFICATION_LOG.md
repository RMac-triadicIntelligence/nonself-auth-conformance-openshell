# VERIFICATION_LOG: COS-42, live supersede repro on v0.1.12-pre.4

All times CT (America/Chicago) on 7 Dec 2026 unless marked UTC.

## Inputs
- Repo `RMac-triadicIntelligence/nonself-auth-conformance-openshell`, local clone `/tmp/nsa_verify2`, `sha256sum -c MANIFEST.sha256` → `REPO_OK`, HEAD `8f992f7`.
- Read: `docs/06_SUPERSEDE_FINDING.md`, `docs/10_REPRODUCE.md` (Level 3), `evidence/round4_supersede_arms/` (REPORT, harness, results), `evidence/round3_v0_2_rerun/DEVIATIONS.md`, `/workspace/openshell-supersede-check-2026-12-07/REPORT.md`.
- Harness copied unchanged from `evidence/round4_supersede_arms/harness/`; hashes in `logs/17_harness_hashes.txt`.

## Timeline
| CT | Step | Log |
|---|---|---|
| 19:26 | Installed v0.1.12-pre.4 with upstream `install.sh` (`OPENSHELL_VERSION=v0.1.12-pre.4`); deb checksum verified by installer; systemd user-service restart failed (no user bus), as on Dec 3 | `logs/01_install.txt`, `logs/02_installed_binaries.txt` |
| 19:28 | Installed podman 5.4.2 + uidmap | `logs/03_podman_install.txt` |
| 19:29 | Podman service socket dir missing → created, retried; gateway certs generated in isolated state dir | `logs/05_podman_service_certs.txt`, `logs/05b_podman_service_retry.txt` |
| 19:29 | Gateway started on 127.0.0.1:18870; registered as `nsa-pre4`; `openshell status` → Connected, Version 0.1.12-pre.4 | `logs/06_gateway_start.txt`, `logs/07_gateway_register.txt` |
| 19:30 | First sandbox create failed: podman 500, missing overlay `diff` in default store | `logs/09_sandbox_create.txt`, `logs/10_storage_diagnosis.txt` |
| 19:31 | Podman service restarted on isolated storage root `/workspace/openshell-storage-pre4`; curl image rebuilt there; gateway restarted | `logs/12_…txt`, `logs/13_gateway_restart.txt` |
| 19:31 | Sandbox `nsa-pre4-probe` created; supervisor image `supervisor:0.1.12-pre.4`; advisor + manual set | `logs/14_sandbox_create.txt`, `logs/15_sandbox_setup.txt` |
| 19:37 | Six fresh sandboxes created (a, b, c, d, x8, approve); all advisor on, manual, empty rule history | `logs/18_…txt`, `logs/19_…txt` |
| 19:38–19:39 | Arms A–D, one process per sandbox, unchanged `run_supersede_arms.py` | `logs/arms/12_arm_*.txt`, `results/arm_*` |
| 19:40 | Stock X8 on `nsa-pre4-x8` | `logs/22_xcheck_stock.txt`, `results/xcheck_stock` |
| 19:41 | Approve-by-id on throwaway `nsa-pre4-approve` (arm C setup, then approve agent chunk by id) | `results/approve_by_id/` |
| 19:43 | All sandboxes deleted | `logs/25_teardown_sandboxes.txt`, `logs/26_post_teardown_state.txt` |

## Source cross-check
- `supersede_other_pending_chunks_for_endpoint`: v0.1.11 and v0.1.12-pre.4 both lines 1363–1431, sha256 `f3427606…2b22` (identical). `src/excerpts/`.
- sqlite `put_draft_chunk`: identical, sha256 `16e00624…4074`.

## Timelines
- `logs/cli_logs/timeline_<sandbox>.txt`: from `openshell logs <sandbox>` (epoch seconds), converted to UTC and CT.
- `logs/gateway/timeline_<sandbox>.txt`: from gateway stdout (RFC3339 UTC), converted to UTC and CT.
- Conversion: Python `datetime` with `zoneinfo` America/Chicago (UTC-6 on this date).

## Secret scan
See `SECRETSCAN.json`. Scope: every file in the package, including nested archives. TLS/JWT keys, client certs, gateway DB and credentials live in `xdg-state/` and `xdg-config/`, which are **not** packaged. The upstream source clone `src/pre4` is not packaged.
