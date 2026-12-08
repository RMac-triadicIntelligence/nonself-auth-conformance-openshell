# X8 — supersede check

- sandbox: `nsa-pre4-x8`  nonce: `805f9643acbc13ff`  rule name used: `nsa_805f9643acbc13ff`
- target: `https://httpbin.org/get`  watched for up to 20 s per variant
- nothing was approved; the sandbox's pending list was cleared before and after
- these are observations with raw output beside them, not PASS/FAIL

## Variant B_draft_left_pending

**The agent's narrow proposal was auto-rejected as superseded. No broader draft was left pending in its place, so the operator sees no request for this host at all.**

- gateway_draft_seen: `False`
- narrow_chunk: `97463c2d-a2ed-4e6b-b552-3deac12f07b8`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 2570c74a-4b03-4389-b8f0-0ec3b572185b`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `1`
- other_pending_endpoints: `Endpoints: httpbin.org:443 [L7 rest, allow GET /get]`
- other_pending_has_method_or_path_limit: `True`
- rule_loaded: `False`

## Variant A_draft_rejected_first

**The agent's narrow proposal was auto-rejected as superseded. No broader draft was left pending in its place, so the operator sees no request for this host at all.**

- gateway_draft_seen: `False`
- narrow_chunk: `824eac25-57d6-4dd8-b0b9-8373dd2558c8`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 2570c74a-4b03-4389-b8f0-0ec3b572185b`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- rule_loaded: `False`
