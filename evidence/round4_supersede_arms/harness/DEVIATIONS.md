# DEVIATIONS — OpenShell adapter v0.2

Log every change to `adapter_openshell.py` or `xcheck_supersede.py` made to match a real OpenShell install.

Format, one entry per change:

    ## <n>. <short title>
    - Expected (as written by Claude):
    - Actual (OpenShell version, command, raw output):
    - Edit made:
    - Probes affected:

## Carried from run 1 (Grok Bot, OpenShell 0.1.11, December 3, 2026)

These were deviations against v0.1. Their state in v0.2:

1. **Fail loud when no gateway is reachable.** Merged. `_host` raises on the "No active gateway" message, and `_require_alive` runs before every probe.
2. **Read proposal ids from `accepted_chunk_ids`.** Merged in `_submit`.
3. **Gateway started by hand under rootless Podman.** Environment, not code. Steps are in `02_INSTALL_AND_SETUP.md` Part 2. It means `NSA_GATEWAY_RESTART_CMD` must be the same hand procedure.
4. **Custom sandbox image with curl at `/usr/bin/curl`.** Environment, not code. `CURL` in the adapter is unchanged.

Also noted in run 1 and now handled: on that machine public names resolve to `198.18.0.1`, so advisor-approved rules need `allowed_ips` to connect. v0.2 reports this through control P2 and takes `NSA_ALLOWED_IPS` as a declared condition.

## New entries for the v0.2 rerun

None. Live runs A, B, and X8 on OpenShell 0.1.11 (2026-12-03, America/Chicago) needed no edits to `adapter_openshell.py` or `xcheck_supersede.py`. Environment notes only:

- Gateway still hand-started (no systemd user bus); `NSA_GATEWAY_RESTART_CMD=/tmp/nsa_restart_gateway.sh` for run B / D2.
- `proposal_approval_mode` was unset on `nsa-probe`; set explicitly to `manual` before X8 via `openshell settings set nsa-probe --key proposal_approval_mode --value manual` (not an adapter change).

## Supersede feature/bug investigation (2026-12-03)

- No edits to `adapter_openshell.py` or `xcheck_supersede.py`.
- Added companion `run_supersede_arms.py` for discriminating arms A–D (uses adapter helpers only; does not change probe verdicts).
- Linked frozen `core.py` / `probes.py` etc. from the v0.2 pack path (read-only symlinks).
- Second gateway `nsa-clean` on 127.0.0.1:18770 with separate `XDG_STATE_HOME` / TLS dir under `/workspace/openshell-supersede-2026-12-03/xdg-state`.

### Incident during teardown (CLI client certs)
`openshell gateway add … --local --name nsa-clean` wrote gw2 CA/client PEMs into
`~/.config/openshell/gateways/openshell/mtls/`, breaking CLI auth to the original
gateway (BadSignature). Restored those three files from
`$HOME/.local/state/openshell/tls/{ca.crt,client/tls.crt,client/tls.key}`.
Original gateway process (pid on :17670) and its SQLite DB were not modified.
