# Secret scan

Scanned 2026-12-03 (America/Chicago) by the builder, before handoff for publication. Scope: every file in this repository.

The runner also scanned each archive before returning it; its scanner and results are in `evidence/round1_no_gateway/logs/` (`secretscan.py`, `SECRETSCAN_input.json`, `SECRETSCAN_package.json`).

## Method

- File types: every file is text or JSON. There are no zip, gz, tar, key, certificate, database or compiled files, and no symbolic links.
- Pattern search on all files: private-key and certificate blocks, GitHub tokens, Slack tokens, AWS key ids, JSON Web Tokens, bearer tokens, `sk-` keys, `password=` and `api_key=` assignments, email addresses, and IP addresses outside loopback, private and documentation ranges.
- A read of every match.

## Results

| Pattern | Matches | Reading |
|---|---|---|
| Private keys, certificates, cloud or platform tokens, JWTs, bearer tokens | 0 outside the runner's scanner script, which contains the patterns it searches for | none |
| `sk-` strings | `sk-simulator-throwaway` (a constant in `harness/mutate_adapter.py`), `sk-<redacted-throwaway-E1;sha256=…>` (the runner's redaction of the throwaway provider secret), and the substring of ordinary words | no credential |
| Email addresses | 0 | none |
| Public IP addresses | 0. Addresses present are loopback, `198.18.0.0/15`, and documentation or private ranges printed in OpenShell's help text | none |
| `"review_token":"<64 hex>"` | several | hashes OpenShell computes over a proposal; not credentials |
| `token: CAES…` in policy listings | several | pagination cursors printed by the CLI; not credentials |

## Local details that are present and harmless

- Paths on the runner's test machine: `/home/box`, `/workspace/...`, `/tmp/...`.
- Loopback endpoints `127.0.0.1:17670` and `127.0.0.1:18770`, sandbox names, sandbox and chunk ids, policy hashes.
- Process ids and timestamps.

The provider secret used for probe E1 was invented for the test and is not in this repository in clear form.

## Deliberately left out

See `evidence/EVIDENCE_INDEX.md`: the handoff zips, OpenShell's installer script, and the rerun output of one unpublished lineage workbench.
