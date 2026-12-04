# Supersede discriminating arms

- gateway sandbox=`nsa-arm-a` nonce=`e1a346e5cb366cd9`
- URL_B=`https://httpbin.org/get` URL_A=`https://example.com/`
- nothing approved

## A_clean_agent_only

- arm: `A_clean_agent_only`
- sandbox: `nsa-arm-a`
- nonce: `e1a346e5cb366cd9`
- host: `httpbin.org`
- narrow_chunk: `7bd60b25-b222-4414-9d19-d7a97ab06ac8`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk e8921b66-8a70-4c7e-84a5-ccf3d708ba86`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `1`
- note: `submitted ASAP after denial; no operator reject`

Pending after watch (raw):
```
Network Rules:  (version 2, 1 chunk)

  Chunk: e8921b66-8a70-4c7e-84a5-ccf3d708ba86
  Status: pending
  Rule: nsa_e1a346e5cb366cd9
  Binary: /usr/bin/curl
  Confidence: 65%
  Rationale: Allow curl to connect to httpbin.org:443 (HTTPS).
  Prover: prover: no new findings
  Candidate: 5ca5b33d9700
  Endpoints: httpbin.org:443 [L7 rest, allow GET /get]
  Binaries: /usr/bin/curl
  Hits: 2 (first seen 2026-12-04 01:58:24, last seen 2026-12-04 01:58:24)
```
