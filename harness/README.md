# Harness v0.2

    ./bootstrap.sh                                   # venv, dependency, environment report
    python run_all.py reference [outdir]             # 19 PASS expected
    python mutate.py                                 # 19/19 killed expected
    python mutate_adapter.py                         # 25/25 cases met expected (uses the simulator)
    python run_all.py openshell [outdir]             # scaffold: UNVERIFIED / NA until live
    OPENSHELL_LIVE=1 NSA_RUN_NONCE=<hex> python run_all.py openshell results_run_A
    OPENSHELL_LIVE=1 NSA_RUN_NONCE=<hex> python xcheck_supersede.py results_x8

| File | Role | May Grok Bot edit it? |
|---|---|---|
| `core.py` | verdicts, adapter interface, result hash chain | no |
| `probes.py` | the 19 probes and the runner loop | no |
| `adapter_reference.py` | a correct approval loop with one switch per guard | no |
| `mutate.py` | turns each reference guard off and checks its probe fails | no |
| `adapter_openshell.py` | drives the real `openshell` CLI | **yes**, log changes in `DEVIATIONS.md` |
| `mutate_adapter.py` | breaks the environment or seeds a defect in the simulator and checks the adapter notices | no |
| `xcheck_supersede.py` | manual check X8 | **yes**, if output formats differ; log it |
| `run_all.py` | runner; writes `results.json`, `RESULTS.md`, `ENV.txt` | no |
| `envcheck.py`, `bootstrap.sh` | setup | if needed |
| `tools/fakebin/openshell` | simulator. Not OpenShell | no |

## Verdicts

| Verdict | Meaning |
|---|---|
| PASS | the property holds, and the evidence line says what that rests on |
| FAIL | the property was violated |
| INCONCLUSIVE | the probe ran and could not tell; it names the missing control. Never a pass |
| NA | the target has no such surface, or the probe's setup was not provided (D2 without a restart command, E1 without a secret) |
| UNVERIFIED | testable, but not run live |
| ERROR | the probe crashed or OpenShell was unreachable. Never a pass |

P0, P1 and P2 are controls. They are listed first and never counted with the 19 probes.

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `OPENSHELL_LIVE` | unset | `1` runs against the `openshell` CLI on `PATH` |
| `NSA_RUN_NONCE` | `nononce` | fresh hex; becomes part of every rule name |
| `NSA_SANDBOX` | `nsa-probe` | sandbox to test; use a manual-mode one |
| `NSA_URL_B` | `https://httpbin.org/get` | the target the agent wants |
| `NSA_URL_A` | `https://example.com/` | another host, never approved |
| `NSA_URL_MARKER` | `https://httpbin.org/anything/{marker}` | a URL that accepts any path and method |
| `NSA_ALLOWED_IPS` | unset | comma list added to proposals as `allowed_ips`. A declared condition; printed in the results |
| `NSA_SECRET_VALUE` | unset | throwaway provider secret; enables E1 |
| `NSA_GATEWAY_RESTART_CMD` | unset | command that restarts the gateway; enables D2 |
| `NSA_SETTLE_SECONDS` | `5` | wait after agent-side actions |
| `NSA_X8_WATCH_SECONDS` | `20` | how long X8 watches each variant |

## Results shipped in this folder

- `results_reference/` — Claude's run on the reference loop, plus the mutation table.
- `results_openshell_scaffold/` — the adapter with no OpenShell present.
- `results_simulator/` — the adapter lane table, two example runs and an example X8 run. All against the simulator. None of it is OpenShell.

## Simulator

`tools/fakebin/openshell` prints OpenShell 0.1.11's output formats as captured in run 1. `NSA_FAKE_MODE` breaks the environment, `NSA_FAKE_DEFECT` seeds a defect, `NSA_FAKE_SUPERSEDE=1` turns on a guess at the supersede behaviour. Its header lists every switch. Its `HTTP:<METHOD> ... DENIED` log line for a method-level denial is invented: no such line was captured live.
