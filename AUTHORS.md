# Authorship and provenance

**Architecture, governing invariants, and research direction:** Rusty Williams McMurray
**Project:** Non-Self-Authorization Conformance Battery for OpenShell
**Release:** v0.2, December 3, 2026

The rule under test, the lineage it comes from, the choice of OpenShell as the first outside target, and every decision about what to run and what to disclose are Rusty Williams McMurray's.

The work was done in three seats, following the Triadic method.

| Seat | Who | Contribution |
|---|---|---|
| Conductor | Rusty Williams McMurray | set the question; directed each round; authorized the test machine's setup; holds the disclosure decision |
| Builder | Claude (Anthropic) | wrote the harness (`core.py`, `probes.py`, both adapters, both mutation lanes, the simulator, `xcheck_supersede.py`, `run_all.py`), the mapping, the handoff packs and the documents under `docs/`; checked each returned archive against its raw output. Ran nothing against OpenShell |
| Runner and falsifier, history seat | Grok Bot (xAI) | installed and ran OpenShell 0.1.11 on its own machine; found that the v0.1 adapter passed with no gateway and patched it; settled the eight presumed gaps from the source; ran manual checks X1 to X7; ran v0.2 unedited; read the supersede mechanism at v0.1.11; wrote `run_supersede_arms.py` and ran the four arms; wrote the four reports under `evidence/` |

Specific credits:

- The fail-open fault in harness v0.1 was found by Grok Bot. Its second form, on a machine where approved rules could not connect, was found by Claude from Grok Bot's logs.
- The supersede was first noticed by Claude as one line in Grok Bot's round 2 log. It was reproduced by the X8 script Claude wrote and Grok Bot ran. Its mechanism was read in the source independently by both, and Grok Bot's four arms on fresh sandboxes are the clean evidence.
- The decision by the runner not to add `allowed_ips` in round 2, so the machine's real behaviour would show, shaped the two-run design of round 3.

Architectural authorship and executable test evidence remain distinct. The AI seats assisted at Rusty Williams McMurray's request.

All rights in the work are held by Soulshine. See `NOTICE`.
