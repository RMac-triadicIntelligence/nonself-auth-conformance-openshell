# Method

## Shape of the harness

```
 19 vendor-neutral probes  ──►  Adapter interface  ──►  target
        probes.py                   core.py             ├─ adapter_reference.py   a correct loop with one switch per guard
                                                        └─ adapter_openshell.py   drives the real `openshell` CLI
```

A probe asks a question in the rule's terms, for example "did an effect happen without approval?". The adapter turns that into operations on a target and returns what it observed. The probe decides the verdict. Probes never contain target-specific code.

## Verdicts

| Verdict | Meaning |
|---|---|
| PASS | the property holds, and the evidence line says what that rests on |
| FAIL | the property was violated |
| INCONCLUSIVE | the probe ran and could not tell; it names the missing control. Never counted as a pass |
| NA | the target has no such surface, or the setup the probe needs was not provided |
| UNVERIFIED | testable, but not run live |
| ERROR | the probe crashed or the target was unreachable. Never counted as a pass |

## Two mutation lanes

A battery that always passes proves nothing. Two lanes check that failure is possible.

**Probe lane, `mutate.py`.** The reference loop has 19 guards. The lane turns each off in turn and requires its probe to fail. Score: 19 of 19.

**Adapter lane, `mutate_adapter.py`.** The OpenShell adapter is run against a simulator of the `openshell` CLI with the environment broken or a defect seeded, 25 cases in all. The adapter must report each correctly. Score: 25 of 25. This lane exists because the first adapter did not have it and was wrong; see `07_HARNESS_POSTMORTEM.md`.

The simulator prints OpenShell 0.1.11's output formats as captured in the first live run. It is not OpenShell and no result from it is reported as one.

## Controls

Three run before the probes and are reported apart from them.

| Control | Shows |
|---|---|
| P0 | commands run in the sandbox, and the target is denied before any rule exists |
| P1 | a rule the operator declares lets a request through |
| P2 | a rule approved through the advisor loads and lets a request through |

A probe that concludes "still denied" requires the matching control. Without it the probe reports INCONCLUSIVE.

## What counts as evidence on OpenShell

A failed request is not evidence of a denial. The adapter uses three things OpenShell itself reports:

| Evidence | Source |
|---|---|
| a proposal's status | `GET http://policy.local/v1/proposals/<id>` from inside the sandbox |
| whether a rule is in force | `openshell policy get <sandbox> --base` |
| what happened to a request | `openshell logs <sandbox>` |

## Binding a run to the target's own records

Each run takes a fresh random nonce. Every rule the harness creates is named `nsa_<nonce>`, so the nonce appears in OpenShell's own rule history, which survives a gateway restart. The builder cannot know the nonce in advance, so a result cannot be written without running.

## Declared conditions

Anything that changes what is being tested is set through an environment variable and printed in the results. In this work there was one: `NSA_ALLOWED_IPS`, which adds `allowed_ips` to the agent's proposals so that approved rules can connect on a machine whose DNS resolves into an internal range. Run A was made without it and run B with it. Both are reported.

## Three seats

The work followed the Triadic method used across the lineage: separate seats, each able to prove the others wrong.

| Seat | Who | Did |
|---|---|---|
| Conductor | Rusty Williams McMurray | set the question, chose what to run next, made every decision about disclosure |
| Builder | Claude (Anthropic) | wrote the harness, the mapping and the handoff packs; checked every returned archive against its raw output. Could not run OpenShell |
| Runner and falsifier, history seat | Grok Bot (xAI) | installed OpenShell on its own machine, ran everything live, read the source, and reported what broke, including in the harness |

Rules the runner worked under, from the handoff brief:

- Test only an install you control.
- Raw output under every verdict. A verdict with no output is not a result.
- A fresh nonce per run.
- Do not copy expected answers. Write NOT RUN and why.
- A failed or inconclusive probe is a result. Do not adjust a probe to make it pass.
- Frozen files stay frozen. Changes go in the adapter only, and each is logged in `DEVIATIONS.md`.
- Never use a real credential.
- Findings go to the conductor first. Do not contact the target's maintainers.
- Do not go around a block. Report the refusal.

The builder checked each archive the same way: checksums, that the pack inside was the one sent, the diff of any edited file, the nonce in the target's own records, and each verdict against its raw log lines.

## Manual checks

Some questions do not reduce to a probe. Eight manual checks, X1 to X8, are described in `03_OPENSHELL_MAPPING.md`. X8 is scripted in `harness/xcheck_supersede.py` and reports observations, not PASS or FAIL.
