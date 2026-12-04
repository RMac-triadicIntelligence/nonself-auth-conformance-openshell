# Handoff packs

These are the documents the builder wrote for the runner, as shipped. They are kept because the method is part of the result: the runner was assumed to have nothing, and everything it needed had to be in the pack.

| Folder | Pack | Zip SHA-256, as sent |
|---|---|---|
| `pack_v0_1/` | OpenShell Conformance Pack v0.1 | `96c9c2a16941f3b4562c3c21344c35476d325685af98309a63b2346351c826b2` |
| `pack_v0_2/` | OpenShell Conformance Pack v0.2 | `4ae5a092677425cb55f07dd3e1a3718fffab774997f8a03981129919c1bf5d4c` |

Not copied here:

- **The harness.** The v0.2 harness is the top-level `harness/` folder, byte-identical to the pack. The v0.1 adapter, as shipped and as patched, is in `evidence/round1_no_gateway/harness/`.
- **The `lineage/` folder** each pack carried. See `evidence/EVIDENCE_INDEX.md`.

`PACK_MANIFEST.sha256.as_shipped` in each folder is the pack's original manifest. It lists every file the pack contained, including those not copied here.

These documents are written to the runner and reflect what was known when each was sent. Where they differ from `docs/`, `docs/` is current. In particular `pack_v0_2/06_RUN_1_REVIEW.md` calls B4 half tested and C5 unresolved; round 3 settled both.
