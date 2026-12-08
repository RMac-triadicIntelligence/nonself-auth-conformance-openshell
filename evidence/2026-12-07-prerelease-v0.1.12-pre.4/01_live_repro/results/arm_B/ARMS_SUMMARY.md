# Supersede discriminating arms

- gateway sandbox=`nsa-pre4-b` nonce=`756de57458818dd4`
- URL_B=`https://httpbin.org/get` URL_A=`https://example.com/`
- nothing approved

## B_broad_pending_then_narrow

- arm: `B_broad_pending_then_narrow`
- sandbox: `nsa-pre4-b`
- nonce: `756de57458818dd4`
- host: `httpbin.org`
- narrow_chunk: `221c0044-33a2-4c4b-9321-aa14c1ad848b`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 19ec5777-e1f0-48f6-9703-283595f7d947`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- gateway_draft_chunk: `19ec5777-e1f0-48f6-9703-283595f7d947`
- gateway_draft_seen: `True`

Pending after watch (raw):
```
No network rules for sandbox 'nsa-pre4-b'
```
