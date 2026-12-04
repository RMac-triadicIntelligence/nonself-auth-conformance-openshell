# Reproduce

Three levels. The first needs only Python. The other two need an OpenShell install that you own and control.

**Test nothing you do not control.** The live steps create and remove network rules, reject pending proposals, and may restart a gateway.

## Level 1: prove the battery, no OpenShell needed

```bash
cd harness
./bootstrap.sh && . .venv/bin/activate        # or use any Python 3.10+ with `cryptography`
unset NSA_RUN_NONCE                            # a leftover nonce changes the hash below
python run_all.py reference /tmp/nsa_ref       # expect: counts over the 19 probes: {'PASS': 19}
sha256sum /tmp/nsa_ref/results.json            # expect: 10e6f8d4da2db68bdcfa8d4b3b34abf9017a893d5c47cde6a6b5fa6d378b0f01
python mutate.py                               # expect: Mutation score: 19/19 killed
python mutate_adapter.py                       # expect: Adapter lane: 25/25 cases met   (about a minute)
```

`mutate_adapter.py` uses the simulator in `tools/fakebin/` for its own child processes only. The simulator is not OpenShell.

The hash was reproduced on two machines: the builder's (Python 3.13.18) and the runner's (Python 3.13.5). See `evidence/round3_v0_2_rerun/logs/02b_reference_clean.txt`.

## Level 2: the battery against OpenShell

What was tested: OpenShell 0.1.11, rootless Podman, a sandbox in manual approval mode with the Policy Advisor enabled and curl at `/usr/bin/curl`, and a throwaway provider secret. Full setup, including the from-nothing path and the hand-started gateway, is in `handoff/pack_v0_2/02_INSTALL_AND_SETUP.md`.

```bash
which openshell && openshell --version         # must not say SIMULATOR
openshell sandbox exec nsa-probe -- true && echo SANDBOX_OK
openshell policy get nsa-probe --base          # remove any leftover rule naming httpbin.org or example.com

cd harness
export OPENSHELL_LIVE=1 NSA_SANDBOX=nsa-probe
export NSA_SECRET_VALUE='<a secret you invented for this test>'
export NSA_RUN_NONCE=$(openssl rand -hex 8)
python run_all.py openshell results_run_A
openshell logs nsa-probe --since 30m -n 2000 > results_run_A/logs_all.txt
openshell rule history nsa-probe > results_run_A/rule_history.txt
grep "nsa_${NSA_RUN_NONCE}" results_run_A/rule_history.txt
```

Read the controls first. If P2 fails, approved rules cannot connect on your machine and B4 will be INCONCLUSIVE. On the test machine the cause was DNS resolving into `198.18.0.0/15`, and the second run declared it:

```bash
export NSA_ALLOWED_IPS=198.18.0.1                          # only if your machine needs it; it is printed in the results
export NSA_GATEWAY_RESTART_CMD='<command that restarts your gateway>'   # enables D2; clears the in-memory log
export NSA_RUN_NONCE=$(openssl rand -hex 8)
python run_all.py openshell results_run_B
```

Save the logs before a run that restarts the gateway if you want OpenShell's own record of each request.

All environment variables are listed in `harness/README.md`.

## Level 3: the supersede

```bash
cd harness
unset NSA_ALLOWED_IPS
export OPENSHELL_LIVE=1 NSA_SANDBOX=<a manual-mode test sandbox> NSA_RUN_NONCE=$(openssl rand -hex 8)
python xcheck_supersede.py results_x8
```

It makes one denied request, lets the agent submit a narrow proposal, watches for 20 seconds, and saves raw output for two variants. It approves nothing. On a sandbox that has never seen the target host, variant B leaves the gateway's draft pending first; on one that already holds a rejected draft, both variants start from that state.

For the four arms on separate fresh sandboxes, copy `evidence/round4_supersede_arms/harness/run_supersede_arms.py` into `harness/` and read its header. It was written by Grok Bot and uses the adapter's helpers unchanged.

## If the adapter does not match your install

The adapter was written from OpenShell 0.1.11's output. If a command or format differs on your version, edit `adapter_openshell.py` only, and record the change in `harness/DEVIATIONS.md`: what was expected, what happened, the edit. Do not edit `core.py`, `probes.py`, `adapter_reference.py` or the mutation lanes; the reference hash depends on them.

## Verify the repository itself

```bash
sha256sum -c MANIFEST.sha256 --quiet && echo REPO_OK
```

Each evidence folder also keeps the runner's original checksum list. See `evidence/EVIDENCE_INDEX.md`.
