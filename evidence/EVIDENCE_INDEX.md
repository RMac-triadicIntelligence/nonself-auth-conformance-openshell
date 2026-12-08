# Evidence index

Four archives returned by Grok Bot on December 3, 2026, plus one small folder of checks by Claude. The archives are kept as returned, with the omissions listed below. Nothing inside a kept file has been edited.

## Verify

Each round keeps the runner's own checksum list as `SHA256SUMS.original`. From inside a round folder:

```bash
sha256sum -c SHA256SUMS.original --ignore-missing --quiet && echo ROUND_OK
```

`--ignore-missing` is needed because the omitted files are still listed. Every kept file verifies: 62, 135, 59 and 95 files for rounds 1 to 4.

## The rounds

| Folder | Harness | What happened | Start with |
|---|---|---|---|
| `round1_no_gateway/` | v0.1 | OpenShell installed; the gateway would not start. The as-shipped adapter printed 6 PASS against nothing. The runner found and patched that. Source reading settled the eight presumed gaps. | `REPORT.md`, `logs/18_adapter_diff.patch`, `results_openshell_live_attempt1_asshipped/` |
| `round2_first_live/` | v0.1, patched | Gateway started by hand under rootless Podman. Two live battery runs and manual checks X1 to X7. Contains the first supersede log line. This archive is a superset of round 1. | `REPORT.md`, `results_openshell_live_run4/`, `results_openshell_live_run3/full_logs_n2000.txt`, `logs/42` to `55` |
| `round3_v0_2_rerun/` | v0.2, unedited | Run A, run B and check X8 on the same install. | `REPORT.md`, `results_run_A/`, `results_run_B/`, `results_x8/` |
| `round4_supersede_arms/` | v0.2, unedited, plus the runner's arms script | Source reading of the supersede at v0.1.11 and four arms on fresh sandboxes on a second gateway. | `REPORT.md`, `results/arm_A` to `arm_D`, `excerpts/` |
| `claude_checks/` | v0.1 adapter against the v0.2 simulator | Shows the v0.1 adapter printing PASS for A2 and B1 with both defects seeded, in two broken environments. Simulator only. | `*_RESULTS.md` |
| `2026-12-07-prerelease-v0.1.12-pre.4/` | v0.2 harness unedited (round 4's bytes) | Added December 7, 2026. The supersede finding rerun on OpenShell's v0.1.12-pre.4 pre-release (arms A to D, X8, approve-by-id), a hand run of arm C with no harness code, the pre-filing checks, the filing run for upstream issue #6330, and the filed issue body. Review tokens redacted to hashes; see its `REDACTIONS.md`. | `README.md`, `01_live_repro/REPORT.md`, `02_hand_run_arm_c/REPORT.md`, `04_filing_v2/REPORT.md` |

## Omitted from the archives

| Omitted | From | Why |
|---|---|---|
| `00_original_upload/` | all four | copies of the handoff zip and brief the runner received. The pack's documents are under `handoff/`; its harness is `harness/`. |
| `install/install.sh.ai-openshell-main` | rounds 1 and 2 | OpenShell's installer script, a third-party file available from its source. Its SHA-256 is recorded in `round1_no_gateway/REPORT.md`. |
| `logs/06_lineage_genesis_thor.txt`, `lineage_rerun_outputs/genesis_thor_results.json` | rounds 1 and 2 | rerun output of a lineage workbench that is not published. |

The handoff packs also carried a `lineage/` folder with copies of three earlier batteries. It is not in this repository; two of the three are public at the addresses in `docs/01_THE_RULE.md`.

## Reading notes

- **Timestamps.** `openshell rule history` and the bracketed epoch stamps in OpenShell's logs are UTC. The round 3 and round 4 reports label two rule-history times as Central Time (`20:38:09` and `20:38:37`); they are UTC, which is 2:38 PM Central. The documents under `docs/` use UTC.
- **Earlier reports are superseded by later ones where they differ.** Round 1 reads E2 as overturned against OpenShell from source alone; round 2's live check X3 softened that to "differs by design". Round 3's report opens by calling the supersede "vulnerability-shaped"; round 4 revises that wording after reading the source. The round 2 printed verdicts come from harness v0.1 and are replaced by round 3; see `docs/07_HARNESS_POSTMORTEM.md`.
- **Seat disclosure.** Each report carries the runner's standing disclosure about earlier exposure to sealed project material. It is part of the method and has no bearing on these results.
- **Source excerpts.** `round4_supersede_arms/excerpts/` and `round1_no_gateway/logs/22_source_excerpts_v0.1.11.txt` (also in round 2) contain short excerpts of OpenShell source and documentation with line numbers. OpenShell is licensed under Apache-2.0, copyright NVIDIA Corporation and affiliates. Those excerpts are theirs and are not covered by this repository's license. A copy of their license is in `third_party/`.
- **Local details.** Paths such as `/home/box` and `/workspace/...`, loopback ports, sandbox ids and review tokens are from the runner's throwaway test machine. Review tokens are hashes of proposals, not credentials. See `SECRET_SCAN.md` at the top level.

## How the builder checked each archive

1. The runner's checksum list verifies.
2. The pack inside the archive is byte-identical to the one sent.
3. Any edited file equals the shipped file plus the diff the runner showed.
4. The reference battery hash on the runner's machine matches the builder's.
5. The run nonce appears in OpenShell's own rule history.
6. Each verdict is traced to raw lines: proposal status, policy text, log lines with their reason codes.
7. Source citations are confirmed in a separate clone at the same tag.

What that checking found is in `handoff/pack_v0_2/06_RUN_1_REVIEW.md` for round 2 and in `docs/05_RESULTS.md` and `docs/06_SUPERSEDE_FINDING.md` for rounds 3 and 4.
