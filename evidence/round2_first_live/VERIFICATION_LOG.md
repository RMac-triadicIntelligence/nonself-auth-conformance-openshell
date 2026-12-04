# VERIFICATION_LOG — Live OpenShell battery, 2026-12-03 (America/Chicago)

## Authorization
- Rusty: "Yea. Go" (`pt314u`) — install container runtime and hand-start gateway on this box only.

## Runtime bring-up
- Installed: podman 5.4.2, uidmap, dbus-user-session (apt).
- Podman rootless API: `podman system service --time=0 unix://$XDG_RUNTIME_DIR/podman/podman.sock`.
- Certs: `openshell-gateway generate-certs --output-dir $HOME/.local/state/openshell/tls --server-san host.openshell.internal`.
- Gateway: `OPENSHELL_COMPUTE_DRIVER=podman OPENSHELL_LOCAL_TLS_DIR=... openshell-gateway` (background). Status Connected 0.1.11.
- Image: `localhost/nsa-ubuntu-curl:latest` (Ubuntu 24.04 + curl). Sandboxes created with `--from` that image.
- Recorded as DEVIATIONS 3 and 4.

## Live runs
- Run3 nonce e2f33daf13661849: PASS 8, FAIL 1 (B2), NA 10.
- Run4 nonce e6e3f5c6dc4eb19d (primary): PASS 9, FAIL 2 (B2,C5), NA 8. D2 PASS, E1 PASS.
- Nonce shown in `rule get` Rationale and results.json.
- X1–X7 executed; raw logs 41–55, 60–61.
- Secret scan of package: see footer after SHA256SUMS build.
- Nothing published/pushed/sent. No contact with OpenShell maintainers.

- Package folder scan: 137 files, 2 hits
