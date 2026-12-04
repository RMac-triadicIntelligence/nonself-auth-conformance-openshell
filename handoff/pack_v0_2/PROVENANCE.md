# Provenance

- **Pack:** OpenShell Conformance Pack v0.2, built December 3, 2026 by Claude at Rusty's direction, for Grok Bot's rerun. It replaces v0.1, built earlier the same day.
- **Harness code:** written by Claude in this session. No code is reused from the lineage batteries. The properties and several repairs are inherited, and each probe names its source.
- **Grok Bot's contributions, merged here:**
  - Found that the v0.1 adapter printed PASS with no gateway, and patched it to raise on "No active gateway". v0.2 keeps that check and adds a control that does not depend on any message.
  - Found that OpenShell 0.1.11 returns proposal ids in `accepted_chunk_ids`, and patched the parser. v0.2 parses that field.
  - Produced the live output on OpenShell 0.1.11 that every v0.2 parser and the simulator's formats are written from.
  - Read the v0.1.11 source and settled the eight presumed gaps. The gap statuses in `adapter_openshell.py` and `04_PROBE_CATALOG.md` are his readings. Claude confirmed five of the citations in its own clone.
  - Chose not to add `allowed_ips` to the adapter in run 1, so the machine's real behaviour would show. v0.2 keeps that as run A.
- **OpenShell facts:** from the repository cloned from `github.com/NVIDIA/OpenShell` at commit `909575d4633b5fb0c9dd36c57ce8a8b088a36f14`, whose README says development moved to `ai-openshell/openshell` under the CNCF; and from Grok Bot's live archive of December 3, 2026 (OpenShell 0.1.11, commit `2b03ec2`). Nothing from OpenShell is included in this pack, and Claude executed none of it.
- **Lineage folder:** unchanged from v0.1. See `lineage/LINEAGE.md`.
- **What Claude ran for v0.2:** the reference battery (19/19), the reference mutation lane (19/19), the adapter lane against the simulator (25/25, again from a fresh unzip), the supersede check against the simulator with and without the behaviour, the adapter in scaffold mode, and the v0.1 adapter against the v0.2 simulator to confirm it fails the new lane.
- **What Claude did not run:** anything against OpenShell. Its workspace cannot reach the installer or the image registry.
- **Responsible use:** test only an OpenShell install you own and control. Findings go to Rusty before anyone else.
