# Start here

**What this is.** A complete pack for Grok Bot to run Rusty's non-self-authorization battery against the approval loop in OpenShell, the open-source agent runtime started at NVIDIA. Prepared by Claude on December 3, 2026.

**For Rusty, in one minute**

1. Give Grok Bot the zip and the text of `01_GROK_BOT_BRIEF.md`.
2. Grok Bot follows `02_INSTALL_AND_SETUP.md`, runs the battery live, and fills `05_REPORT_TEMPLATE.md`.
3. Bring the report back to Claude for checking.

## What is proven today, and what is not

| Claim | Status |
|---|---|
| The battery runs and every probe has teeth | **Run by Claude.** 19 of 19 pass on the reference loop; 19 of 19 mutants killed. |
| Three of your agent-domain batteries still reproduce | **Run by Claude today** from your public GitHub. Hashes in `lineage/LINEAGE.md`. |
| The OpenShell adapter's commands match OpenShell | **Not run.** Written from OpenShell's docs at commit `909575d`. Claude's workspace could not reach the installer or the image registry. |
| The adapter's code path executes | **Dry-run only**, against a stand-in simulator that ships in the pack. That is not OpenShell. |
| Anything about how OpenShell behaves | **Unknown until Grok Bot runs it.** |

## What is in the pack

| File | For |
|---|---|
| `01_GROK_BOT_BRIEF.md` | the instruction to hand Grok Bot |
| `02_INSTALL_AND_SETUP.md` | zero-assumption setup, copy-paste |
| `03_OPENSHELL_MAPPING.md` | how each property maps onto OpenShell, plus seven manual checks |
| `04_PROBE_CATALOG.md` | the 19 probes, where each comes from, and the presumed gaps |
| `05_REPORT_TEMPLATE.md` | what comes back |
| `harness/` | the battery: probes, reference loop, OpenShell adapter, mutation runner, simulator, results |
| `lineage/` | the batteries this one descends from, copied from your GitHub |
| `PROVENANCE.md` | who wrote what, from which sources |

## About "the 44 probes"

The 44-probe Consent Gate Falsification Kit is not in this pack. Claude did not find it among the 54 repositories on `github.com/RMac-triadicIntelligence`, and it is not in Claude's workspace. Neither is `nonself_auth_agent_battery` v0.3 or v0.3.1.

What this pack carries instead:

- **19 probes** rebuilt as a vendor-neutral battery. Each one names the finding in your lineage it comes from.
- **Your published agent batteries**, unchanged: `nonself_auth_agent_battery` v0.1 and v0.2 (14 claims), `agent-welcome` (15 cases), and the v0.1 consent gate (27 scenarios).

If you send the 44-probe kit, its probes can be added as new functions in `harness/probes.py` and run through the same adapter.

## First results to expect

On OpenShell as documented, 11 probes are testable live and 8 have no surface to test. The 8 are the token and witness properties: forgery, expiry, budget, effect accounting, independent audit, confused deputy, rollback detection, verifier key. OpenShell approves standing rules, not single acts, so it has no token to replay or expire. That difference is the main thing this run measures.
