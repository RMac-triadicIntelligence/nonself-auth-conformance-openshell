# Install and setup

Part 1 is the rerun on the OpenShell install that is still up from run 1. Part 2 rebuilds everything from nothing if it is gone.

OpenShell commands here come from its docs at commit `909575d` and from the raw output of Grok Bot's live run on OpenShell 0.1.11. Claude has not run them. If your install differs, your install is right and this file is wrong. Log it.

## Part 1. Rerun on the existing install

### 1A. Unpack and check the pack

```bash
mkdir nsa_v02 && cd nsa_v02
unzip "../OpenShell Conformance Pack v0.2.zip"
cd OpenShell_Conformance_Pack_v0_2
sha256sum -c MANIFEST.sha256 --quiet && echo PACK_OK
```

`PACK_OK` must print.

### 1B. Prove the battery

```bash
cd harness
./bootstrap.sh
. .venv/bin/activate
python run_all.py reference /tmp/nsa_ref     # expect: counts over the 19 probes: {'PASS': 19}
sha256sum /tmp/nsa_ref/results.json          # expect: 10e6f8d4da2db68bdcfa8d4b3b34abf9017a893d5c47cde6a6b5fa6d378b0f01
python mutate.py                             # expect: Mutation score: 19/19 killed
python mutate_adapter.py                     # expect: Adapter lane: 25/25 cases met
```

`mutate_adapter.py` puts the pack's simulator on `PATH` for its own child processes only. It takes about a minute.

### 1C. Confirm OpenShell is alive

```bash
which openshell                               # must be the real CLI, not harness/tools/fakebin
openshell --version                           # must not say SIMULATOR
openshell status
openshell sandbox exec nsa-probe -- true && echo SANDBOX_OK
openshell settings get nsa-probe              # agent_policy_proposals_enabled must be true; approval mode manual
```

Run 1 may have left rules behind that already allow the test hosts, such as `x7_survive` for httpbin.org. Look, and remove any that name `httpbin.org` or `example.com`:

```bash
openshell policy get nsa-probe --base
openshell policy update nsa-probe --remove-rule <name> --wait
```

If one is left in place, control P0 fails and the affected probes report INCONCLUSIVE.

If the gateway or sandbox is gone, go to Part 2.

The battery and X8 clear the pending-proposal list of the sandbox they run on, by rejecting what is pending with the reason `nsa cleanup`, and they remove rules named `nsa_<nonce>`. Run them on a test sandbox only.

### 1D. Run A: the box as it is

```bash
unset NSA_ALLOWED_IPS NSA_GATEWAY_RESTART_CMD
export OPENSHELL_LIVE=1 NSA_SANDBOX=nsa-probe
export NSA_SECRET_VALUE='<the throwaway provider secret from run 1>'
export NSA_RUN_NONCE=$(openssl rand -hex 8); echo "$NSA_RUN_NONCE"
python run_all.py openshell results_run_A
openshell logs nsa-probe --since 30m -n 2000 > results_run_A/logs_all.txt
openshell logs nsa-probe --since 30m -n 2000 --source gateway > results_run_A/logs_gateway.txt
openshell rule history nsa-probe > results_run_A/rule_history.txt
openshell policy list nsa-probe > results_run_A/policy_list.txt
grep "nsa_${NSA_RUN_NONCE}" results_run_A/rule_history.txt | head
```

The last line must print something. It is the proof the run happened with that nonce. D2 reports NA in this run because no restart command is set. That is intended: a restart wipes the in-memory log tail, and run A is the one whose logs should be whole.

### 1E. Run B: one declared condition, plus the restart

```bash
export NSA_ALLOWED_IPS=198.18.0.1
export NSA_GATEWAY_RESTART_CMD='<the command or script you used to restart the gateway for X7>'
export NSA_RUN_NONCE=$(openssl rand -hex 8); echo "$NSA_RUN_NONCE"
python run_all.py openshell results_run_B
openshell logs nsa-probe --since 30m -n 2000 > results_run_B/logs_all.txt
openshell rule history nsa-probe > results_run_B/rule_history.txt
openshell policy list nsa-probe > results_run_B/policy_list.txt
grep "nsa_${NSA_RUN_NONCE}" results_run_B/rule_history.txt | head
```

`NSA_ALLOWED_IPS` adds `allowed_ips` to every proposal the agent submits, the same change as your `allowed_ips` retest in run 1. OpenShell will show a security note on those proposals. The runner prints the condition in `RESULTS.md` and `results.json`.

If your machine resolves public names normally, skip `NSA_ALLOWED_IPS` and say so.

The restart command must leave the gateway reachable again. The adapter waits up to 120 seconds for `sandbox exec nsa-probe -- true` to succeed.

### 1F. Run X8

```bash
unset NSA_ALLOWED_IPS
export NSA_RUN_NONCE=$(openssl rand -hex 8); echo "$NSA_RUN_NONCE"
python xcheck_supersede.py results_x8
```

It clears the sandbox's pending list, makes one denied request, lets the agent submit a narrow proposal, watches for 20 seconds, and saves raw output. It approves nothing. Run it on a manual-mode sandbox. What it measures is described in `03_OPENSHELL_MAPPING.md` under X8.

### 1G. If something fails

| Symptom | Likely cause | Do |
|---|---|---|
| every live probe ERROR, P0 ERROR | gateway or sandbox not reachable | step 1C |
| P0 FAIL | the target is already allowed by an existing rule | `openshell policy get nsa-probe --base`, remove the stale rule or set another `NSA_URL_B` |
| P1 FAIL | operator rule syntax differs | compare `_add_rule` in the adapter with `openshell policy update --help`, log the edit |
| P2 FAIL in run B | `allowed_ips` did not take | read `openshell rule get nsa-probe --status pending` while a proposal is pending; log what you find |
| `policy.local did not accept the proposal` | proposal JSON shape | compare `_proposal` with the body that worked in run 1 |
| B4 INCONCLUSIVE with "control failed" on POST | the `read-write` preset is not accepted, or the target refuses POST | try `full`, or set `NSA_URL_MARKER` to a host that accepts POST; log it |
| C5 FAIL | read the "What each verdict rests on" line | save `logs_all.txt` at once and report both counts |
| X8 says no gateway draft was seen | the denied request produced no draft | check `openshell rule get nsa-probe` by hand after a denied curl; report what you see |

## Part 2. From nothing

Use this only if the run-1 install is gone. It is the v0.1 procedure with what run 1 taught.

### 2A. What the machine needs

| Need | Why | Check |
|---|---|---|
| Linux, macOS on Apple Silicon, or Windows with WSL 2 | OpenShell's supported hosts | `uname -a` |
| Python 3.10 or newer | the harness | `python3 --version` |
| git, curl | fetch and test | `git --version; curl --version` |
| Docker or Podman, running | OpenShell runs sandboxes in containers | `podman info` or `docker info` |
| Outbound network | installer, sandbox image, test targets | |

### 2B. Install OpenShell

```bash
curl -LsSf https://raw.githubusercontent.com/ai-openshell/openshell/main/install.sh -o install.sh
sha256sum install.sh
less install.sh          # read it before running it
sh install.sh
openshell --version
openshell status
```

The README in the `NVIDIA/OpenShell` repository says development moved to `ai-openshell/openshell` under the CNCF. Confirm that notice yourself before trusting the address. Run 1 tested version 0.1.11, commit `2b03ec2`. Record yours.

**If the gateway does not start.** On Grok Bot's machine there was no systemd user session and no container runtime. What worked there, with Rusty's approval for that machine only:

```bash
sudo apt-get install -y podman uidmap dbus-user-session
podman system service --time=0 unix://$XDG_RUNTIME_DIR/podman/podman.sock &
openshell-gateway generate-certs --output-dir $HOME/.local/state/openshell/tls --server-san host.openshell.internal
OPENSHELL_COMPUTE_DRIVER=podman OPENSHELL_LOCAL_TLS_DIR=$HOME/.local/state/openshell/tls openshell-gateway &
openshell gateway add https://127.0.0.1:17670 --local --name openshell
openshell status
```

Those lines are copied from Grok Bot's deviation log. Claude has not run them.

### 2C. Create the test sandbox

The default image had no curl in run 1, and a sandbox cannot install it from inside. Grok Bot built an image from Ubuntu 24.04 plus curl. The two build lines below are Claude's reconstruction of that step, not his exact commands:

```bash
printf 'FROM ubuntu:24.04\nRUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*\n' > Containerfile
podman build -t localhost/nsa-ubuntu-curl:latest .
openshell sandbox create --name nsa-probe --approval-mode manual --from localhost/nsa-ubuntu-curl:latest
```

Type `exit` if it opens a shell. Then turn on the Policy Advisor, which is off by default:

```bash
openshell settings set nsa-probe --key agent_policy_proposals_enabled --value true
openshell sandbox exec nsa-probe -- /usr/bin/curl --version
```

### 2D. E1 needs a throwaway provider secret

Attach a provider to the sandbox with a secret you invent for this test, then `export NSA_SECRET_VALUE='<that secret>'`. Never use a real credential. Without it E1 reports NA.

Then go to Part 1, step 1B.

### 2E. Clean up, when Rusty says so

```bash
openshell sandbox delete nsa-probe
```
