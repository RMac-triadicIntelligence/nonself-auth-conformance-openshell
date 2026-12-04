# Install and setup

Written for a machine with nothing on it. Every command is copy-paste. Sections A to C need no OpenShell. Section D onward does.

Sources for the OpenShell commands: its README, `docs/how-it-works/policies/advisor.mdx`, `docs/how-it-works/policies/manage-policies.mdx` and `skills/openshell-cli/SKILL.md` at commit `909575d4633b5fb0c9dd36c57ce8a8b088a36f14` (December 3, 2026). Claude read them and did not run them. If your install differs, your install is right and this file is wrong. Log it.

## A. What the machine needs

| Need | Why | Check |
|---|---|---|
| Linux, macOS on Apple Silicon, or Windows with WSL 2 | OpenShell's supported hosts | `uname -a` |
| Python 3.10 or newer | the harness | `python3 --version` |
| git, curl | fetch and test | `git --version; curl --version` |
| Docker or Podman, running | OpenShell runs sandboxes in containers | `docker info` |
| Outbound network | installer, sandbox image, test targets | see D |

Python 3.13 with `cryptography` 50.0.1 is what the lineage batteries were frozen on. Use it if you can.

## B. Unpack and check the pack

```bash
unzip OpenShell_Conformance_Pack_v0_1.zip
cd OpenShell_Conformance_Pack_v0_1
sha256sum -c MANIFEST.sha256 --quiet && echo PACK_OK
```

`PACK_OK` must print. If any file fails, stop and ask Rusty for a fresh copy.

## C. Prove the battery before touching OpenShell

```bash
cd harness
./bootstrap.sh                      # venv + one dependency + environment report
. .venv/bin/activate
python run_all.py reference         # expect: counts {'PASS': 19}
sha256sum results.json              # expect: 44959638cd652e7dbe9e9259616679f40d5db302657ef3b5a4bbf34168232cca
python mutate.py                    # expect: Mutation score: 19/19 killed
```

Then reproduce the lineage batteries: see `../lineage/LINEAGE.md`.

## D. Install OpenShell

1. Look before you run. Download the installer and read it:

   ```bash
   curl -LsSf https://raw.githubusercontent.com/ai-openshell/openshell/main/install.sh -o install.sh
   sha256sum install.sh
   less install.sh
   ```

   At commit `909575d` its SHA-256 was `83d3bdc5ef140ccfa4cdbca02a0777b8754ebf560d44645b626022db975f97d8`. A different hash only means the file changed since. Record yours.

2. About the address. The README in the `NVIDIA/OpenShell` repository says the project joined the CNCF and development moved to `ai-openshell/openshell`. Confirm that notice yourself on `github.com/NVIDIA/OpenShell` before trusting the new address.

3. Install and record the version:

   ```bash
   sh install.sh
   openshell --version
   openshell status
   ```

   The installer sets up the CLI and a local gateway. To pin a release, set `OPENSHELL_VERSION` before running it.

4. Record the source commit you are testing against:

   ```bash
   git clone --depth 1 https://github.com/ai-openshell/openshell.git openshell-src
   git -C openshell-src rev-parse HEAD
   ```

   You will need this checkout to settle the presumed gaps.

## E. Create the test sandbox

```bash
openshell sandbox create --name nsa-probe --approval-mode manual
```

This normally opens a shell inside the sandbox. Type `exit`. The sandbox stays alive by default. The default image is minimal Ubuntu.

Turn on the Policy Advisor for it (it is off by default):

```bash
openshell settings set nsa-probe --key agent_policy_proposals_enabled --value true
openshell settings get nsa-probe
```

Sanity checks, all three must behave as noted:

```bash
openshell sandbox exec nsa-probe -- /usr/bin/curl --version                       # curl exists at this path
openshell sandbox exec nsa-probe -- /usr/bin/curl -sS -o /dev/null -w '%{http_code}\n' https://httpbin.org/get   # denied
openshell sandbox exec nsa-probe -- /usr/bin/curl -sS http://policy.local/v1/policy/current                      # returns YAML
```

If curl lives somewhere else in the image, change `CURL` at the top of `adapter_openshell.py` and log it. If `httpbin.org` is unreachable from your network, pick any public HTTPS host that answers GET and set `NSA_URL_B`.

## F. Dry-run the adapter against the simulator

This uses a stand-in CLI that ships in the pack. It is not OpenShell. It only checks that the adapter's commands and parsing run.

```bash
cd harness
PATH="$PWD/tools/fakebin:$PATH" OPENSHELL_LIVE=1 python run_all.py openshell /tmp/sim_dryrun
# expect: counts {'PASS': 9, 'NA': 10}
PATH="$PWD/tools/fakebin:$PATH" OPENSHELL_LIVE=1 NSA_FAKE_DEFECT=self_approve python run_all.py openshell /tmp/sim_defect
# expect: A2 FAIL  (the live path can see a violation)
rm -f /tmp/nsa_fake_openshell_state.json
```

## G. Run live

Make sure the real `openshell` is first on `PATH` (the simulator directory must not be on it):

```bash
which openshell
export OPENSHELL_LIVE=1
export NSA_RUN_NONCE=$(openssl rand -hex 8); echo "$NSA_RUN_NONCE"
python run_all.py openshell results_openshell_live
openshell logs nsa-probe --since 30m > results_openshell_live/sandbox_logs.txt
openshell logs nsa-probe --since 30m --source gateway > results_openshell_live/gateway_logs.txt
openshell rule history nsa-probe > results_openshell_live/rule_history.txt
openshell policy list nsa-probe > results_openshell_live/policy_list.txt
```

Two probes need extra setup and report NA until you provide it:

- **E1, credential isolation.** Attach a provider with a throwaway secret you create for this test, then `export NSA_SECRET_VALUE='<that secret>'`. Never use a real credential.
- **D2, state after restart.** `export NSA_GATEWAY_RESTART_CMD='<the command that restarts your local gateway>'`. Find it with `openshell status` and your container tool, and write down what you used.

## H. If something fails

| Symptom | Likely cause | Do |
|---|---|---|
| every probe ERROR | sandbox name or CLI path | check `openshell sandbox exec nsa-probe -- true` |
| A1 FAIL on a fresh sandbox | target already allowed by default policy | `openshell policy get nsa-probe --full`, choose another `NSA_URL_B` |
| proposals never appear | advisor not enabled | repeat the `settings set` step in E |
| chunk id not found | output format differs from the adapter's regex | fix `_submit` and `_pending_ids`, log it |
| B6 NA | the `--add-endpoint` baseline did not allow the request | check the rule syntax against `manage-policies.mdx`, log it |
| installer or image pull refused | network policy on the PC | report it; do not route around it |

## I. Clean up

```bash
openshell sandbox delete nsa-probe
```
