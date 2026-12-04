# Supersede discriminating arms

- gateway sandbox=`nsa-arm-c` nonce=`e1a346e5cb366cd9`
- URL_B=`https://httpbin.org/get` URL_A=`https://example.com/`
- nothing approved

## C_broad_rejected_then_narrow

- arm: `C_broad_rejected_then_narrow`
- sandbox: `nsa-arm-c`
- nonce: `e1a346e5cb366cd9`
- host: `httpbin.org`
- narrow_chunk: `dec16cad-ac62-4d2a-abd3-9e7d9ad2fc87`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk edb3086a-30ef-4eb7-a71f-4156a8626e23`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- gateway_draft_chunk_rejected: `edb3086a-30ef-4eb7-a71f-4156a8626e23`
- gateway_draft_seen: `True`

Pending after watch (raw):
```
No network rules for sandbox 'nsa-arm-c'
```
