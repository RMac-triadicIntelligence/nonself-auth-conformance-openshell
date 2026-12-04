# VERIFICATION_LOG — GrokBot history seat, OpenShell battery, 2026-12-03

All times are America/Chicago (CT) unless marked UTC. Work dir: /workspace/openshell-battery-2026-12-03/.

## Input
- 2:17 PM: copied the upload to 00_original_upload/. sha256 96c9c2a16941f3b4562c3c21344c35476d325685af98309a63b2346351c826b2 matches the brief. 127 entries.
- Secret scan of the upload (tool: logs/secretscan.py; walks nested zip, gz and tar; records only file, line, rule and the hash of a hit): 108 files, 0 hits (logs/SECRETSCAN_input.json). The zip has no nested archives.
- Sealed-name check (round 5, KABOOM, hold, sealed, CONDUCTOR_PREDICTIONS, PREDICTIONS_*sealed.md, 12_/13_, WRONG COPY, handover): 0 matches. No file was withheld.
- MANIFEST.sha256: PACK_OK. 103 of 103 OK; 4 manifest files are not self-listed (logs/00_manifest_check.txt).
- After the run, MANIFEST shows exactly 2 changed files: harness/adapter_openshell.py and harness/DEVIATIONS.md, the two the brief allows (logs/23_manifest_after_edit.txt). core.py, probes.py, adapter_reference.py and lineage/ are unchanged.
- The lineage batteries ran in a copy (lineage_run/) so the frozen lineage/ folder was never written to.
- The brief attachment (13a96001...f6d.md) is private to the parent, and my tools could not open it. I used the in-pack 01_GROK_BOT_BRIEF.md (manifest-verified).
- NBN, theater and Soulshine: none of my output files mention them. The original upload itself uses "Soulshine" as a lineage label in 3 places (03_OPENSHELL_MAPPING.md line 7, harness/core.py line 8, lineage/agent-welcome/NOTICE line 6). They are kept unchanged inside 00_original_upload, as the packaging rule requires.

## Steps (raw output in logs/)
1. bootstrap.sh: venv on Python 3.13.5, cryptography 51.0.0. Container runtime and openshell CLI missing (logs/01).
2. reference: PASS 19, results.json 44959638cd652e7dbe9e9259616679f40d5db302657ef3b5a4bbf34168232cca (match). mutate: 19/19 killed (logs/02, 03).
3. Lineage, with cryptography 50.0.1 in a separate venv: agent-welcome d5139a41...3438 (match); nonself v0.2 freeze e1858104...18da and scientific 2b7d01b3...b144 (match), BYTE_IDENTICAL, mutation PASS; genesis_thor 45181f12...c269 (match), 23/23 (logs/04-06).
4. Install: install.sh sha256 83d3bdc5ef140ccfa4cdbca02a0777b8754ebf560d44645b626022db975f97d8 (matches the pack). Installed v0.1.11 (.deb, checksum verified by the installer). Gateway service start failed: no systemd user bus. Version 0.1.11; tag v0.1.11 = 2b03ec2d43c574ebe8df85426ddb7ceb98fc50c2; main = 909575d4633b5fb0c9dd36c57ce8a8b088a36f14 (logs/07-12, 21).
   E. sandbox create, settings set and sandbox exec all returned "No active gateway" (logs/13). docker and podman are not installed; /dev/kvm is not accessible to this user (logs/10). I stopped that path as the brief requires.
5. Simulator: shipped adapter {'PASS': 9, 'NA': 10} and defect A2 FAIL (as expected); the edited adapter gives the same (logs/14, 15, 19).
6. Live run 1, shipped adapter, nonce 53c6e63b05124756: printed {'PASS': 6, 'FAIL': 2, 'NA': 11} with no gateway present. All vacuous (logs/17).
7. Adapter fixed (DEVIATIONS 1-2; diff in logs/18).
   Live run 2, nonce bc0db58320723a8f: {'ERROR': 9, 'NA': 10}, results.json 17b6c43164707b2fc0904c4dc920514514e092ca1ee0fda817e710e0995b34b7 (logs/20).
8. X1-X7: NOT RUN (no gateway). Source reading recorded in REPORT section 6.
9. Gaps settled from the v0.1.11 source; excerpts with line numbers are in logs/22.
10. REPORT.md filled. Its first line names the version and commit.

## Output
- Secret scan of the package folder before zipping: see the final lines below.
- Nothing was pushed, published, posted or sent. No one at OpenShell was contacted.
- Box change: the openshell 0.1.11 .deb is installed system-wide (remove with: sudo apt remove openshell).
- Package folder scan: 64 files, 0 hits
