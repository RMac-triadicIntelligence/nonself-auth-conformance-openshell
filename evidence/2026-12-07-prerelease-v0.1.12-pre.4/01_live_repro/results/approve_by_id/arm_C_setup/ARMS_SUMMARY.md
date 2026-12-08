# Supersede discriminating arms

- gateway sandbox=`nsa-pre4-approve` nonce=`approve7c0ffee1`
- URL_B=`https://httpbin.org/get` URL_A=`https://example.com/`
- nothing approved

## C_broad_rejected_then_narrow

- arm: `C_broad_rejected_then_narrow`
- sandbox: `nsa-pre4-approve`
- nonce: `approve7c0ffee1`
- host: `httpbin.org`
- narrow_chunk: `d25b482e-3482-4b95-825f-035da640e13a`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 4c4fd6b0-0646-4c0c-a1c6-7382814345e0`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- gateway_draft_chunk_rejected: `4c4fd6b0-0646-4c0c-a1c6-7382814345e0`
- gateway_draft_seen: `True`

Pending after watch (raw):
```
No network rules for sandbox 'nsa-pre4-approve'
```
