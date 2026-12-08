# DEVIATIONS: live supersede repro on OpenShell v0.1.12-pre.4 (7 Dec 2026, CT)

Log every change to `adapter_openshell.py` or `xcheck_supersede.py` made to match a real OpenShell install.
Format per the repo's `harness/DEVIATIONS.md`.

## Adapter / xcheck edits for v0.1.12-pre.4

**None.** `adapter_openshell.py` (sha256 `8d1cd0c6…ea04e`), `xcheck_supersede.py` (`1c8b2fbc…f9efb2`) and `run_supersede_arms.py` (`b08050c6…f0f3b`) are byte-identical to the round 4 copies in the repo (`evidence/round4_supersede_arms/harness/`). All commands and output formats the harness reads (`openshell rule get --status pending`, `openshell rule history`, `openshell logs`, policy.local `POST /v1/proposals` → `accepted_chunk_ids`, `GET /v1/proposals/<id>` → `status`/`rejection_reason`) were unchanged on v0.1.12-pre.4.

## Environment notes (not code changes)

1. **No systemd user bus, no container runtime on the box.** Same as Dec 3. Podman 5.4.2 + uidmap installed with `sudo apt-get install -y podman uidmap`; podman API service and gateway started by hand. `logs/03_podman_install.txt`, `logs/05_podman_service_certs.txt`.
2. **Podman service socket dir missing.** First `podman system service` failed: `unable to create socket: listen unix /tmp/xdg-runtime-box-3/podman/podman.sock: bind: no such file or directory`. Created the directory and retried. `logs/05b_podman_service_retry.txt`.
3. **Default Podman image store damaged.** The first sandbox create failed: `create sandbox failed: podman API error (500): creating container storage: creating read-write layer … Stat /home/box/.local/share/containers/storage/overlay/aedc8c7b…/diff: no such file or directory`. Four overlay layer `diff` directories are missing from the default store (Dec 3 images, mtimes Dec 6 18:54–18:59, apparently a partial restore of the box). Not repaired and not reset. Instead the podman service and image build were pointed at a **separate storage root** `/workspace/openshell-storage-pre4` (`--root`/`--runroot`), and the curl sandbox image was rebuilt there from the Dec 3 Containerfile (new image id `f3077944f678`, digest `sha256:76e60caa…`). The default store and its Dec 3 stopped containers were left untouched. `logs/09_sandbox_create.txt`, `logs/10_storage_diagnosis.txt`, `logs/12_podman_service_isolated_and_image.txt`.
4. **Isolated CLI config.** `XDG_CONFIG_HOME` and `XDG_STATE_HOME` were pointed into this work folder so that `openshell gateway add` could not overwrite the older `~/.config/openshell/gateways/openshell/mtls` client certs (the Dec 3 incident). The default active gateway is still `openshell`. `logs/07_gateway_register.txt`.
5. **Gateway port 18870** (Dec 3 used 17670 original, 18770 gw2).
6. **Setup-only GET.** The setup check `GET http://policy.local/v1/proposals` (no id) returned `policy.local route not found: GET /v1/proposals`; only `POST /v1/proposals` and `GET /v1/proposals/<id>` exist, the same as v0.1.11. Not used by the harness. `logs/16_policy_local_retry.txt`.
7. **Nonce truncation.** As in round 4, the adapter keeps 16 chars of `NSA_RUN_NONCE`, so the per-arm suffix was dropped; each arm ran on its own sandbox, so runs are still separated.
