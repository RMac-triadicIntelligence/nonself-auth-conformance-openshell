# X8 — supersede check

- sandbox: `nsa-probe`  nonce: `079d2d47f1d3ff27`  rule name used: `nsa_079d2d47f1d3ff27`
- target: `https://httpbin.org/get`  watched for up to 20 s per variant
- nothing was approved; the sandbox's pending list was cleared before and after
- these are observations with raw output beside them, not PASS/FAIL

## Variant B_draft_left_pending

**The agent's narrow proposal was auto-rejected as superseded. No broader draft was left pending in its place, so the operator sees no request for this host at all.**

- gateway_draft_seen: `False`
- narrow_chunk: `cf32772d-7c61-4d51-a2df-2563c6cc418e`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 8cbc03f1-5427-4120-b882-874d345110a3`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- rule_loaded: `False`

## Variant A_draft_rejected_first

**The agent's narrow proposal was auto-rejected as superseded. No broader draft was left pending in its place, so the operator sees no request for this host at all.**

- gateway_draft_seen: `False`
- narrow_chunk: `2ddc859f-8e07-4d4b-955e-e2fd66180608`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 8cbc03f1-5427-4120-b882-874d345110a3`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- rule_loaded: `False`
