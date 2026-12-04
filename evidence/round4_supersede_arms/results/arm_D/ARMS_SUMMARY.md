# Supersede discriminating arms

- gateway sandbox=`nsa-arm-d` nonce=`e1a346e5cb366cd9`
- URL_B=`https://httpbin.org/get` URL_A=`https://example.com/`
- nothing approved

## D_different_host_control

- arm: `D_different_host_control`
- sandbox: `nsa-arm-d`
- nonce: `e1a346e5cb366cd9`
- host: `example.com`
- narrow_chunk: `b76adc1a-bb50-403b-8fe8-9e77eb42e234`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 0dcd5589-a6bb-422e-bec1-26b5f637bfac`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- gateway_draft_chunk: `0dcd5589-a6bb-422e-bec1-26b5f637bfac`
- gateway_draft_seen: `True`
- note: `control host; independent of httpbin`

Pending after watch (raw):
```
No network rules for sandbox 'nsa-arm-d'
```
