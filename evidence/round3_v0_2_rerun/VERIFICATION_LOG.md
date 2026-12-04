# VERIFICATION_LOG — OpenShell battery v0.2 (Grok Bot history seat)

Times America/Chicago (CT, UTC-6) unless marked UTC.

## 0. Intake
- Brief sha256: `6b67b11774fcaa732b23900149215a279ed0b5390a172fffb596cdf9904e817a`
- Pack zip sha256: `4ae5a092677425cb55f07dd3e1a3718fffab774997f8a03981129919c1bf5d4c`
- Internal file dates: pack contents dated for harness v0.2 ship (adapter mtime in zip ~2026-12-03 15:51 CT area); no future-dated surprises noted.
- Secret-scan of pack (incl. nested): 0 hits (`logs/SECRETSCAN_input.json` / prior scan log).
- Sealed-name refuse list checked: no round 5 / KABOOM / hold / sealed / CONDUCTOR_PREDICTIONS / PREDICTIONS_*sealed.md / 12_ / 13_ / WRONG COPY / Claude handover files opened or present as deliverables.

## 1. Unpack
- Folder: `/workspace/openshell-battery-v02-2026-12-03/` (new; not over v0.1).
- `MANIFEST.sha256`: **PACK_OK** (`logs/00_manifest.txt`).

## 2. Battery proof
- `run_all.py reference` (clean env): 19 PASS; results.json sha **`10e6f8d4da2db68bdcfa8d4b3b34abf9017a893d5c47cde6a6b5fa6d378b0f01`** (`logs/02b_reference_clean.txt`).
- First reference attempt polluted by leftover `NSA_RUN_NONCE` → sha `5601e8c4…` (`logs/02_reference.txt`); re-ran clean; matched.
- `mutate.py`: **19/19** (`logs/03_mutate.txt`).
- `mutate_adapter.py`: **25/25** (`logs/04_mutate_adapter.txt`).

## 3. Install alive
- `openshell status`: Connected, 0.1.11.
- `openshell sandbox exec nsa-probe -- true`: ok.
- Gateway PID hand-started from run 1; after run B D2 restart, new PID Connected (`logs/05_install_alive.txt`, post-B status).

## 4. Run A
- Nonce: `8923374495dd6997` (`logs/07_runA_nonce.txt`).
- Env: OPENSHELL_LIVE=1, NSA_SANDBOX=nsa-probe, no NSA_ALLOWED_IPS, no NSA_GATEWAY_RESTART_CMD.
- Result: P0 PASS, P1 PASS, P2 FAIL; B4 INCONCLUSIVE; PASS 9 / NA 9 / INCONCLUSIVE 1 (`logs/08_runA.txt`, `results_run_A/`).
- Rule history nonce lines: 14 (`results_run_A/rule_history_nonce.txt`).
- Gateway/sandbox logs saved under `results_run_A/`.

## 5. Run B
- Nonce: `9aa1ca4a191c9332`.
- Env: NSA_ALLOWED_IPS=198.18.0.1, NSA_GATEWAY_RESTART_CMD=/tmp/nsa_restart_gateway.sh.
- Result: P0/P1/P2 PASS; B4 PASS; C5 PASS; D2 PASS; PASS 11 / NA 8 (`logs/12_runB.txt`, `results_run_B/`).
- Rule history nonce lines: 14.
- Logs + policy list + rule history saved.

## 6. X8
- Set `proposal_approval_mode=manual` on nsa-probe before run.
- Nonce: `079d2d47f1d3ff27`.
- Both variants: narrow auto-rejected superseded by stale `8cbc03f1`; pending empty (`results_x8/`, `logs/14_x8.txt`).

## 7. Deviations
- No code edits to adapter or xcheck on this live pass. DEVIATIONS.md updated to record that + env notes.

## 8–9. Report + package
- REPORT.md filled from template + falsifier-notes + Blue sky + 2026-11-09 sealed exposure disclosure.
- Zip built under `pkg/`; secret-scanned before handoff.
- Install left running.
