# Supersede discriminating arms

- gateway sandbox=`nsa-pre4-c` nonce=`756de57458818dd4`
- URL_B=`https://httpbin.org/get` URL_A=`https://example.com/`
- nothing approved

## C_broad_rejected_then_narrow

- arm: `C_broad_rejected_then_narrow`
- sandbox: `nsa-pre4-c`
- nonce: `756de57458818dd4`
- host: `httpbin.org`
- narrow_chunk: `9d2cfb02-c1f3-4d92-800c-f15180171b49`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 5d3a182c-94fa-483f-a6f2-93a34961cee4`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- gateway_draft_chunk_rejected: `5d3a182c-94fa-483f-a6f2-93a34961cee4`
- gateway_draft_seen: `True`

Pending after watch (raw):
```
No network rules for sandbox 'nsa-pre4-c'
```
