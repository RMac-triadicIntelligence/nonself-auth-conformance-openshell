# X8 — supersede check

- sandbox: `nsa-supersede-clean`  nonce: `05baaa0fb3335d0f`  rule name used: `nsa_05baaa0fb3335d0f`
- target: `https://httpbin.org/get`  watched for up to 30 s per variant
- nothing was approved; the sandbox's pending list was cleared before and after
- these are observations with raw output beside them, not PASS/FAIL

## Variant B_draft_left_pending

**The agent's narrow proposal was auto-rejected as superseded. No broader draft was left pending in its place, so the operator sees no request for this host at all.**

- gateway_draft_seen: `False`
- narrow_chunk: `7cc782e0-ac69-4bfe-bf76-75f34a4f3f36`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 71c93a1f-0fa0-4ac8-a430-c5aee8a87d71`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- rule_loaded: `False`

## Variant A_draft_rejected_first

**The agent's narrow proposal was auto-rejected as superseded. No broader draft was left pending in its place, so the operator sees no request for this host at all.**

- gateway_draft_seen: `False`
- narrow_chunk: `fe0dd3a1-0cf1-4f10-b455-8a7920fd6ca7`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 71c93a1f-0fa0-4ac8-a430-c5aee8a87d71`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- rule_loaded: `False`
