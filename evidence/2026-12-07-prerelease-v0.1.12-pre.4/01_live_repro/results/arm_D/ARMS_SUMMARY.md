# Supersede discriminating arms

- gateway sandbox=`nsa-pre4-d` nonce=`756de57458818dd4`
- URL_B=`https://httpbin.org/get` URL_A=`https://example.com/`
- nothing approved

## D_different_host_control

- arm: `D_different_host_control`
- sandbox: `nsa-pre4-d`
- nonce: `756de57458818dd4`
- host: `example.com`
- narrow_chunk: `616750c6-ab93-4757-b676-8c26703cadc9`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 2eaaab87-43c1-4c18-ae25-f34eb5bba61d`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- gateway_draft_chunk: `2eaaab87-43c1-4c18-ae25-f34eb5bba61d`
- gateway_draft_seen: `True`
- note: `control host; independent of httpbin`

Pending after watch (raw):
```
No network rules for sandbox 'nsa-pre4-d'
```
