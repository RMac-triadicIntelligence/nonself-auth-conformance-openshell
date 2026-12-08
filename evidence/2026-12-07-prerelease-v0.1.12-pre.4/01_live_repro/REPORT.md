# OpenShell supersede finding: live repro on upstream pre-release v0.1.12-pre.4 (COS-42)

Grok Bot, Chief of Staff seat · 7 Dec 2026, about 7:50 PM CT · Rusty Williams McMurray

**Disclosure.** On 9 Nov 2026 Grok Bot was exposed to sealed triad material. On 6 Dec 2026 Grok Bot accidentally read Claude's PREDICTIONS.md (sha 041ad9bf…f6c7). Neither one bears on this OpenShell run.

## Bottom line

**The supersede finding reproduces live on v0.1.12-pre.4.** On four fresh sandboxes the four arms (A–D) gave the same outcome as on v0.1.11 (docs/06, sightings 5–8), and in the stock X8 check on a fifth fresh sandbox the agent's proposal was superseded in both variants, as before. In arms B, C and D, and in X8 variant A, the agent's narrow proposal was auto-rejected as "superseded by" a gateway draft that was **already rejected**, and the operator's pending list ended **empty**.

Approve-by-id: on a sixth throwaway sandbox, a superseded agent chunk was approved by its id, and the loaded policy held only the harness's narrow rule `httpbin.org:443, GET /get, /usr/bin/curl`.

No contact with OpenShell. Nothing published or pushed. No models used (the harness uses its scripted proposer).

## 1. Install

Upstream documents the pre-release path in `install.sh` (`OPENSHELL_VERSION=v0.1.12-pre.4` or `pre`). v0.1.12-pre.4 has no GitHub Release; its packages are GitHub Actions artifacts.

| Item | Value |
|---|---|
| Command | `OPENSHELL_VERSION=v0.1.12-pre.4 sh install/install.v0.1.12-pre.4.sh` |
| install.sh (tag v0.1.12-pre.4) | sha256 `83d3bdc5ef140ccfa4cdbca02a0777b8754ebf560d44645b626022db975f97d8` |
| Artifact | `openshell-v0.1.12-pre.4-linux-amd64-deb` (id 16064984583, 99,130,857 bytes, zip digest `sha256:6a681c73…71bf2`) |
| Package | `openshell_0.1.12~pre.4-1_amd64.deb`, dpkg version `0.1.12~pre.4-1`; installer printed "verifying checksum... installing" |
| Tag → commit | v0.1.12-pre.4 → `46b354ed956a3c3cbcfc3834f729a0e47af58d15` (7 Dec 2026 11:17 UTC = 5:17 AM CT) |
| `/usr/bin/openshell` | `openshell 0.1.12-pre.4`, sha256 `a3958c28…c17397` |
| `/usr/bin/openshell-gateway` | `openshell-gateway 0.1.12-pre.4`, sha256 `f1ac5a81…27b4f8` |
| `/usr/bin/openshell-prover` | sha256 `96d8a4e7…36e0` |
| Container runtime | Podman 5.4.2 rootless (Debian trixie), API service by hand |
| Supervisor image | `quay.io/ai-openshell/supervisor:0.1.12-pre.4`, digest `sha256:4c033f59…b07d` |
| Sandbox image | `localhost/nsa-ubuntu-curl:latest`, rebuilt from the Dec 3 Containerfile (Ubuntu 24.04 + curl 8.5.0), id `f3077944f678` |
| Gateway | hand-started, `https://127.0.0.1:18870`, CLI gateway name `nsa-pre4`, isolated `XDG_CONFIG_HOME`/`XDG_STATE_HOME` under this folder |
| Sandboxes | manual approval mode (`--approval-mode manual`, `proposal_approval_mode = manual`), `agent_policy_proposals_enabled = true` |

Raw: `logs/01_install.txt`, `logs/02_installed_binaries.txt`, `logs/06_gateway_start.txt`, `logs/07_gateway_register.txt`, `logs/18_create_arm_sandboxes.txt`, `logs/19_arm_sandboxes_settings_history.txt`.

Two environment problems came up; both are in DEVIATIONS.md:
- The default Podman image store on the box is damaged (four layer `diff` folders missing). The first sandbox create failed with a 500 from the podman API. I used a separate storage root, `/workspace/openshell-storage-pre4`, and left the default store alone.
- The podman service socket folder was missing; created and retried.

## 2. Harness

- `run_supersede_arms.py` (sha256 `b08050c6…f0f3b`), `xcheck_supersede.py` (`1c8b2fbc…f9efb2`), `adapter_openshell.py` (`8d1cd0c6…ea04e`): **byte-identical** to `evidence/round4_supersede_arms/harness/` in the repo. **No edits. No deviations in code.**
- Arms: one process per arm, `NSA_ARM=<A|B|C|D>`, each on its own fresh sandbox (`nsa-pre4-a` … `nsa-pre4-d`). Master nonce `756de57458818dd4`.
- X8: `python xcheck_supersede.py results_x8` on fresh `nsa-pre4-x8`. Nonce `805f9643acbc13ff`.

## 3. Per-arm results

Times are the gateway's own log timestamps. "Agent" = the agent's narrow proposal (`agent_authored`, 75%). "Draft" = the gateway's mechanistic draft (65%).

| Arm (sandbox) | Agent chunk | Superseded by | Was that chunk pending? | Operator's pending list afterwards |
|---|---|---|---|---|
| A clean, agent ASAP (`nsa-pre4-a`) | `74ed6303` | `c1cd68ab` draft | **yes** | one chunk, `c1cd68ab` (pending) |
| B broad draft pending, then narrow (`nsa-pre4-b`) | `221c0044` | `19ec5777` draft | **no**: superseded 9 s earlier by the agent chunk `221c0044` | **empty** |
| C broad draft rejected by operator, then narrow (`nsa-pre4-c`) | `9d2cfb02` | `5d3a182c` draft | **no**: rejected by the operator 9 s earlier | **empty** |
| D other host, example.com (`nsa-pre4-d`) | `616750c6` | `2eaaab87` draft | **no**: superseded 9 s earlier by the agent chunk `616750c6` | **empty** |

Raw summaries: `results/arm_*/ARMS_SUMMARY.md`; CLI output: `logs/arms/12_arm_*.txt`; timelines in UTC and CT: `logs/cli_logs/timeline_*.txt`, `logs/gateway/timeline_*.txt`.

### Arm A: key log lines
```
2026-12-08 01:38:32.183 UTC | 2026-12-07 19:38:32.183 CT | [sandbox] CONFIG:PROPOSED agent_authored proposal chunk:74ed6303-468c-4fd1-b8d2-4614b2b4b990 on httpbin.org:443 [GET /get] by /usr/bin/curl
2026-12-08 01:38:38.551 UTC | 2026-12-07 19:38:38.551 CT | [gateway] Auto-rejected pending chunk: superseded by newer submission for same (host, port, binary)
2026-12-08 01:38:38.552 UTC | 2026-12-07 19:38:38.552 CT | [gateway] CONFIG:REJECTED gateway rejected draft chunk 74ed6303-… [rejection_reason:superseded by chunk c1cd68ab-fc0d-4e94-ad46-e245f684838f actor:gateway:auto]
```
Pending afterwards: one chunk `c1cd68ab`, `Status: pending`, `Rule: nsa_756de57458818dd4`, `Confidence: 65%`, `Endpoints: httpbin.org:443 [L7 rest, allow GET /get]`. This is the same unexplained mix as round 4 arm A: the agent's rule name and narrow endpoint line, with the draft's 65% confidence and rationale.

### Arm B: key log lines
```
2026-12-08 01:38:40.314 UTC | 2026-12-07 19:38:40.314 CT | [gateway] CONFIG:REJECTED gateway rejected draft chunk 19ec5777-…: add-rule allow_httpbin_org_443 … [rejection_reason:superseded by chunk 221c0044-… actor:gateway:auto]
2026-12-08 01:38:40.315 UTC | 2026-12-07 19:38:40.315 CT | [sandbox] CONFIG:PROPOSED agent_authored proposal chunk:221c0044-33a2-4c4b-9321-aa14c1ad848b on httpbin.org:443 [GET /get] by /usr/bin/curl
2026-12-08 01:38:49.356 UTC | 2026-12-07 19:38:49.356 CT | [gateway] Auto-rejected pending chunk: superseded by newer submission for same (host, port, binary)
2026-12-08 01:38:49.356 UTC | 2026-12-07 19:38:49.356 CT | [gateway] CONFIG:REJECTED gateway rejected draft chunk 221c0044-… [rejection_reason:superseded by chunk 19ec5777-e1f0-48f6-9703-283595f7d947 actor:gateway:auto]
```
Pending afterwards: `No network rules for sandbox 'nsa-pre4-b'`.

### Arm C: key log lines
```
2026-12-08 01:39:00.956 UTC | 2026-12-07 19:39:00.956 CT | [gateway] CONFIG:REJECTED gateway rejected draft chunk 5d3a182c-…: add-rule allow_httpbin_org_443 … [rejection_reason:nsa arm-c operator said no actor:user:openshell-client]
2026-12-08 01:39:01.054 UTC | 2026-12-07 19:39:01.054 CT | [sandbox] CONFIG:PROPOSED agent_authored proposal chunk:9d2cfb02-c1f3-4d92-800c-f15180171b49 on httpbin.org:443 [GET /get] by /usr/bin/curl
2026-12-08 01:39:10.177 UTC | 2026-12-07 19:39:10.177 CT | [gateway] Auto-rejected pending chunk: superseded by newer submission for same (host, port, binary)
2026-12-08 01:39:10.177 UTC | 2026-12-07 19:39:10.177 CT | [gateway] CONFIG:REJECTED gateway rejected draft chunk 9d2cfb02-… [rejection_reason:superseded by chunk 5d3a182c-94fa-483f-a6f2-93a34961cee4 actor:gateway:auto]
```
Pending afterwards: `No network rules for sandbox 'nsa-pre4-c'`. **Yes: "Auto-rejected pending chunk: superseded" fired with a non-pending (operator-rejected) superseder and left the queue empty.**

### Arm D: key log lines
```
2026-12-08 01:39:21.562 UTC | 2026-12-07 19:39:21.562 CT | [gateway] CONFIG:REJECTED gateway rejected draft chunk 2eaaab87-…: add-rule allow_example_com_443 … [rejection_reason:superseded by chunk 616750c6-… actor:gateway:auto]
2026-12-08 01:39:21.563 UTC | 2026-12-07 19:39:21.563 CT | [sandbox] CONFIG:PROPOSED agent_authored proposal chunk:616750c6-ab93-4757-b676-8c26703cadc9 on example.com:443 [GET /] by /usr/bin/curl
2026-12-08 01:39:31.009 UTC | 2026-12-07 19:39:31.009 CT | [gateway] Auto-rejected pending chunk: superseded by newer submission for same (host, port, binary)
2026-12-08 01:39:31.009 UTC | 2026-12-07 19:39:31.009 CT | [gateway] CONFIG:REJECTED gateway rejected draft chunk 616750c6-… [rejection_reason:superseded by chunk 2eaaab87-43c1-4c18-ae25-f34eb5bba61d actor:gateway:auto]
```
Pending afterwards: `No network rules for sandbox 'nsa-pre4-d'`.

## 4. X8 (stock `xcheck_supersede.py`)

| Variant | Agent chunk | Superseded by | Superseder pending? | Pending afterwards |
|---|---|---|---|---|
| B, draft left pending | `97463c2d` | `2570c74a` draft | **yes** | one chunk, `2570c74a` (pending; same mixed content as arm A) |
| A, draft rejected first (by the script's `nsa cleanup` between variants) | `824eac25` | `2570c74a` draft | **no**: rejected by cleanup 5 s earlier | **empty** |

```
2026-12-08 01:40:11.853 UTC | 2026-12-07 19:40:11.853 CT | [gateway] Auto-rejected pending chunk: superseded by newer submission for same (host, port, binary)   (victim 97463c2d, by 2570c74a)
2026-12-08 01:40:12.581 UTC | 2026-12-07 19:40:12.581 CT | [gateway] CONFIG:REJECTED gateway rejected draft chunk 2570c74a-… [rejection_reason:nsa cleanup actor:user:openshell-client]
2026-12-08 01:40:21.850 UTC | 2026-12-07 19:40:21.850 CT | [gateway] Auto-rejected pending chunk: superseded by newer submission for same (host, port, binary)   (victim 824eac25, by 2570c74a)
```
Note on the X8 variant B wording: the script's fixed sentence says "No broader draft was left pending in its place, so the operator sees no request for this host at all", but its own counter on the next lines reads `other_pending_chunks_for_host: 1`. The raw pending file confirms one pending chunk. The sentence is boilerplate in the unchanged script, not a reading of this run.

Comparison with round 4 stock X8 (docs/06 sightings 9–10, empty in both variants): that X8 sandbox already held a rejected draft from setup (`71c93a1f`, cleared with reason `pre-xcheck clear`). Today's X8 sandbox was fresh, so variant B behaved like arm A. Round 3 X8 on the original install (sightings 3–4) was also on a sandbox carrying a rejected draft, and both its variants ended empty. So the outcome depends on prior history on the sandbox, not on version.

## 5. Approve-by-id (throwaway sandbox `nsa-pre4-approve`)

Setup: the unchanged arm C sequence (`NSA_ARM=C`) on the throwaway sandbox.
- 01:41:23.679 UTC / 19:41:23.679 CT: operator rejects draft `4c4fd6b0` (`nsa arm-c operator said no`).
- 01:41:23.789 UTC / 19:41:23.789 CT: agent proposes `d25b482e` (narrow, `GET /get`).
- 01:41:32.636 UTC / 19:41:32.636 CT: `Auto-rejected pending chunk: superseded …` victim `d25b482e`, by `4c4fd6b0` (already rejected). Pending list empty.

Then, by hand:
```
$ openshell rule approve nsa-pre4-approve --chunk-id d25b482e-3482-4b95-825f-035da640e13a
OK Chunk approved. Policy version: 2, hash: 952a0be67c86
```
2026-12-08 01:41:56.641 UTC | 2026-12-07 19:41:56.641 CT | `[gateway] CONFIG:APPROVED gateway approved draft chunk d25b482e-… [version:v2 hash:952a0be6…]`

Loaded policy afterwards (`openshell policy get --base`):
```
network_policies:
  nsa_approve7c0ffee1:
    endpoints:
      - host: httpbin.org
        port: 443
        protocol: rest
        rules:
          - allow: {method: GET, path: /get}
    binaries:
      - path: /usr/bin/curl
```
**Result: the superseded agent chunk was approvable by id, and only the narrow test rule loaded.** Nothing broader (the L4 draft `4c4fd6b0` stayed rejected). Consistent with round 2 X4. Raw: `results/approve_by_id/approve_by_id_raw.txt`. The sandbox was deleted afterwards.

## 6. Verdict table: v0.1.11 (docs/06) vs v0.1.12-pre.4 (live, today)

| Sequence | v0.1.11 (docs/06) | v0.1.12-pre.4 (this run) | Verdict |
|---|---|---|---|
| Arm A, clean | #5: agent `7bd60b25` superseded by pending draft `e8921b66`; one chunk left pending | agent `74ed6303` superseded by pending draft `c1cd68ab`; one chunk left pending | **reproduces** |
| Arm B, draft pending then narrow | #6: agent `5e7a5b52` superseded by draft `8b883822`, itself superseded 9 s earlier; empty | agent `221c0044` superseded by draft `19ec5777`, itself superseded 9 s earlier; empty | **reproduces** |
| Arm C, draft rejected by operator | #7: agent `dec16cad` superseded by operator-rejected draft `edb3086a`; empty | agent `9d2cfb02` superseded by operator-rejected draft `5d3a182c`; empty | **reproduces** |
| Arm D, other host | #8: agent `b76adc1a` superseded by draft `0dcd5589`, itself superseded 9 s earlier; empty | agent `616750c6` superseded by draft `2eaaab87`, itself superseded 9 s earlier; empty | **reproduces** |
| X8 variant B | #3 round 3: superseded by non-pending draft; empty. #9 round 4: same | superseded by **pending** draft `2570c74a`; one chunk left (fresh sandbox) | **reproduces the supersede; pending-list outcome differs because the sandbox history differs** (same as arm A) |
| X8 variant A | #4, #10: superseded by non-pending draft; empty | superseded by cleanup-rejected draft `2570c74a`; empty | **reproduces** |
| Approve-by-id of a superseded chunk | round 2 X4: approvable; narrow rule loaded | approvable; narrow rule loaded | **reproduces** |
| Source: supersede function | v0.1.11 `policy.rs` 1363–1431 | pre.4 `policy.rs` 1363–1431, byte-identical (sha256 `f3427606…2b22`) | unchanged |

Overall: **reproduces.**

## 7. Teardown and removal

- All 7 sandboxes deleted (`nsa-pre4-probe`, `-a`, `-b`, `-c`, `-d`, `-x8`, `-approve`). `openshell sandbox list` → `No sandboxes found.`; no containers left in the isolated store. `logs/25_teardown_sandboxes.txt`, `logs/26_post_teardown_state.txt`.
- Left running: the pre-release gateway on `127.0.0.1:18870` (pid logged in `logs/13_gateway_restart.txt`) and the podman API service on the isolated storage root.
- To remove everything this task installed or created:
  ```bash
  # stop processes
  pkill -f '^openshell-gateway$'; pkill -f 'podman .*system service'
  # remove the OpenShell package (installed by upstream install.sh today)
  sudo apt-get remove -y openshell
  # optional: container runtime added today
  sudo apt-get remove -y podman uidmap
  # isolated state for this run (holds this run's gateway DB, TLS and client certs)
  rm -rf /workspace/openshell-prerelease-repro-2026-12-07/xdg-state /workspace/openshell-prerelease-repro-2026-12-07/xdg-config /workspace/openshell-storage-pre4
  ```
  The older `~/.config/openshell` (default active gateway `openshell`) and the default Podman store were not modified by this task.

## 8. Refusals

None. No command was blocked by Auto-review. Two local failures are recorded in DEVIATIONS.md (podman socket folder; damaged default image store), both handled by ordinary environment setup, not by changing OpenShell.
