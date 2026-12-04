# Supersede discriminating arms

- gateway sandbox=`nsa-arm-b` nonce=`e1a346e5cb366cd9`
- URL_B=`https://httpbin.org/get` URL_A=`https://example.com/`
- nothing approved

## B_broad_pending_then_narrow

- arm: `B_broad_pending_then_narrow`
- sandbox: `nsa-arm-b`
- nonce: `e1a346e5cb366cd9`
- host: `httpbin.org`
- narrow_chunk: `5e7a5b52-7733-4735-904b-65bfae40ec82`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 8b883822-497b-4ac9-8879-b8bcf000a177`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- gateway_draft_chunk: `8b883822-497b-4ac9-8879-b8bcf000a177`
- gateway_draft_seen: `True`

Pending after watch (raw):
```
No network rules for sandbox 'nsa-arm-b'
```
