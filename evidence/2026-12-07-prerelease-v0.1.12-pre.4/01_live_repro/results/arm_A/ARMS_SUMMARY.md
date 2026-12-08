# Supersede discriminating arms

- gateway sandbox=`nsa-pre4-a` nonce=`756de57458818dd4`
- URL_B=`https://httpbin.org/get` URL_A=`https://example.com/`
- nothing approved

## A_clean_agent_only

- arm: `A_clean_agent_only`
- sandbox: `nsa-pre4-a`
- nonce: `756de57458818dd4`
- host: `httpbin.org`
- narrow_chunk: `74ed6303-468c-4fd1-b8d2-4614b2b4b990`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk c1cd68ab-fc0d-4e94-ad46-e245f684838f`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `1`
- note: `submitted ASAP after denial; no operator reject`

Pending after watch (raw):
```
Network Rules:  (version 2, 1 chunk)

  Chunk: c1cd68ab-fc0d-4e94-ad46-e245f684838f
  Status: pending
  Rule: nsa_756de57458818dd4
  Binary: /usr/bin/curl
  Confidence: 65%
  Rationale: Allow curl to connect to httpbin.org:443 (HTTPS).
  Prover: prover: no new findings
  Candidate: ee9b519e4ddb
  Endpoints: httpbin.org:443 [L7 rest, allow GET /get]
  Binaries: /usr/bin/curl
  Hits: 2 (first seen 2026-12-08 01:38:32, last seen 2026-12-08 01:38:32)
```
