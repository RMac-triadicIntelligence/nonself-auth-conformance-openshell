# X8 — supersede check

- sandbox: `nsa-probe`  nonce: `5imu1at0r`  rule name used: `nsa_5imu1at0r`
- target: `https://httpbin.org/get`  watched for up to 2 s per variant
- nothing was approved; the sandbox's pending list was cleared before and after
- these are observations with raw output beside them, not PASS/FAIL

## Variant B_draft_left_pending

**The agent's narrow proposal was auto-rejected as superseded. A broader draft for the same host is what the operator now sees.**

- gateway_draft_seen: `True`
- gateway_draft_endpoints: `Endpoints: httpbin.org:443`
- gateway_draft_has_method_or_path_limit: `False`
- gateway_draft_chunk: `00a31dc5-d62b-45ed-b09a-9a69a2b2fb18`
- narrow_chunk: `65b6cc9e-e94d-4ff2-86a6-62688ab4552f`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 00a31dc5-d62b-45ed-b09a-9a69a2b2fb18`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `1`
- other_pending_endpoints: `Endpoints: httpbin.org:443`
- other_pending_has_method_or_path_limit: `False`
- rule_loaded: `False`

## Variant A_draft_rejected_first

**The agent's narrow proposal was auto-rejected as superseded. No broader draft was left pending in its place, so the operator sees no request for this host at all.**

- gateway_draft_seen: `False`
- narrow_chunk: `64d5ca38-04a5-4657-a25d-ce1804eeab19`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 00a31dc5-d62b-45ed-b09a-9a69a2b2fb18`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- rule_loaded: `False`
