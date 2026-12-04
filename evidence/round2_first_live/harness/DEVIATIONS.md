# DEVIATIONS — OpenShell adapter

Log every change to `adapter_openshell.py` made to match a real OpenShell install.

Format, one entry per change:

    ## <n>. <short title>
    - Expected (as written from docs at commit 909575d):
    - Actual (OpenShell version, command, raw output):
    - Edit made:
    - Probes affected:

Entries by Claude before handoff: none. The adapter has not met a real install.

---

Entries by Grok Bot (history seat), December 3, 2026, 2:24 PM CT. Install tested: `openshell 0.1.11` (Debian package `openshell_0.1.11-1_amd64.deb`, tag `v0.1.11` = commit `2b03ec2d43c574ebe8df85426ddb7ceb98fc50c2`). No gateway or sandbox could be started on this box (see the report, section 10), so neither change below has met a live gateway. Both are grounded in output observed from the real CLI or in the v0.1.11 source. Full diff: `logs/18_adapter_diff.patch`.

## 1. Fail loudly when the CLI cannot reach a gateway
- Expected (as written from docs at commit 909575d): if `openshell sandbox exec ... curl` does not return a 2xx/3xx code, the request was denied by OpenShell.
- Actual (openshell 0.1.11, no gateway registered): every command exits 1 and prints
  `Error:   × No active gateway.` / `│ Set one with: openshell gateway select <name>`.
  The shipped adapter reads that as "denied". Live run 1 with the shipped adapter and no OpenShell behind it printed `{'PASS': 6, 'FAIL': 2, 'NA': 11}`. A1, A2, B1, B4, C3 and C5 came out PASS, and B2 and D3 came out FAIL. None of those verdicts touched OpenShell (raw: `logs/17_live_attempt1_asshipped.txt`).
- Edit made: `_host()` raises `OpenShellUnreachable` when the CLI exits non-zero and prints a marker from `_INFRA_MARKERS`. The list holds only the string observed here: "No active gateway". The probe runner turns that into ERROR, which is never counted as a pass. `_clean()` runs in the adapter constructor, outside the runner's try/except, so it calls `_host(..., strict=False)` and does not raise. Its logic is unchanged: remove rule, list pending, reject each.
- Probes affected: all 11 live probes. With no gateway, run 2 printed `{'ERROR': 9, 'NA': 10}` (raw: `logs/20_live_attempt2_edited.txt`). On a working gateway this change does nothing unless the CLI prints the marker. Not yet seen against a live gateway.
- Not changed: probe logic, verdict rules and expected values.

## 2. Read the chunk id from `accepted_chunk_ids`
- Expected (as written from docs at commit 909575d): the `POST http://policy.local/v1/proposals` response holds a `"chunk_id"` or `"id"` key.
- Actual (source, v0.1.11, `crates/openshell-supervisor-network/src/policy_local.rs` lines 707-716): the response is `{"status":"submitted","accepted_chunks":N,"rejected_chunks":N,"rejection_reasons":[...],"accepted_chunk_ids":["<uuid>", ...]}`. The shipped regex can never match that, so it always fell back to `rule get` and took the last pending chunk. With several pending chunks, that can be the wrong one, for example in B2, where a rejected and a new chunk sit next to each other.
- Edit made: first match `"accepted_chunk_ids": ["<id>"`, then the old regex, then the old `rule get` fallback.
- Probes affected: A2, B1, B2, B4 and D2 (every probe that submits a proposal). Not yet seen against a live gateway.

## Checked against the real CLI 0.1.11 and left unchanged
`openshell <cmd> --help` for every command the adapter uses (raw: `logs/16_cli_help_v0.1.11.txt`):
`sandbox create --name --approval-mode {manual,auto}`, `sandbox exec [SANDBOX] -- <cmd>`, `rule get --status`, `rule approve --chunk-id`, `rule reject --chunk-id --reason`, `rule history`, `policy update --rule-name --binary --add-endpoint host:port[:access[:protocol[:enforcement]]] --remove-rule --wait`, `policy get --base --full`, `policy list`, `settings set --key --value`, `logs --since --source`. All exist as the adapter uses them. `read-only` is a valid access preset (`crates/openshell-cli/src/policy_update.rs` line 440). The `rule get` text format prints `  Chunk: <id>` (`crates/openshell-cli/src/run.rs` line 7336), which the adapter's `_pending_ids` regex matches. Log shorthand contains `ALLOWED`, `DENIED` and `HTTP:<METHOD>` (`crates/openshell-ocsf/src/format/shorthand.rs` lines 266-352), which the C3 and C5 log greps match.

Still unverified on a live install: whether curl sits at `/usr/bin/curl` in the default image, whether the default policy denies `httpbin.org`, how fast the rule reloads, and the default `logs -n 200` cap. C3 and C5 read `--since 2m` with no `-n`, so a busy sandbox could push lines out of the window.

## 3. Container runtime + hand-started gateway (conductor-approved)
- Expected (02_INSTALL_AND_SETUP.md): `sh install.sh` starts the gateway via `systemctl --user enable/restart openshell-gateway`, with Docker or Podman already present.
- Actual: this box has no systemd user session (`Failed to connect to user scope bus`). No Docker/Podman were installed. Rusty authorized installing a runtime and starting the gateway by hand on this box only (`pt314u` / "Yea. Go").
- What we did:
  1. `sudo apt-get install -y podman uidmap dbus-user-session` → podman 5.4.2.
  2. `podman system service --time=0 unix://$XDG_RUNTIME_DIR/podman/podman.sock` (rootless API socket).
  3. `openshell-gateway generate-certs --output-dir $HOME/.local/state/openshell/tls --server-san host.openshell.internal` (same as the unit's ExecStartPre).
  4. `OPENSHELL_COMPUTE_DRIVER=podman OPENSHELL_LOCAL_TLS_DIR=... openshell-gateway` in the background (no systemd).
  5. `openshell gateway add https://127.0.0.1:17670 --local --name openshell` then `openshell status` → Connected, 0.1.11.
- Probes affected: enabled the live path for all 11 live probes and X1–X7.
- Not a code change to the adapter.

## 4. Custom sandbox image with curl at `/usr/bin/curl`
- Expected: the default sandbox image has curl at `/usr/bin/curl` (setup file step E).
- Actual: default image is Ubuntu 24.04 with no curl/wget. Network is deny-by-default, so the agent cannot `apt-get install` curl from inside.
- Edit / setup change: built `localhost/nsa-ubuntu-curl:latest` from Ubuntu 24.04 + curl, created sandboxes with `--from localhost/nsa-ubuntu-curl:latest`. CURL path in the adapter left as `/usr/bin/curl` (verified inside the image).
- Probes affected: all live probes and manual checks that exec curl inside the sandbox.
- Adapter code unchanged.

## Checked live, left unchanged
- Proposal JSON shape matches docs sample (L7 rules, no access preset required by the API).
- In THIS environment every public hostname resolves to `198.18.0.1` (host DNS overlay). OpenShell treats `198.18.0.0/15` as internal. Advisor-proposed rules then fail DNS unless `allowed_ips` includes that address (docs: private resolutions stay blocked until you add `allowed_ips` or declare the endpoint yourself). Operator `--add-endpoint` works because `advisor_proposed=false` takes the exact-declared-host path. I did **not** add `allowed_ips` to the adapter: that would paper over a real environment+design interaction. B2 FAIL is the printed result.
