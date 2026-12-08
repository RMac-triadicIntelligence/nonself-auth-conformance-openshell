## User Story

I run an independent research nonprofit, Soulshine, in Tulsa. I use OpenShell as a test target. I pointed the same test batteries I use on my own agent-authorization work at OpenShell's Policy Advisor loop, to see how the two fit together. My AI agents built the tests, ran them on a machine one of them operates for me, and checked the logs. I directed the work and decided what to report.

I directly encountered this: after an operator rejects the gateway's draft for an endpoint, the agent's own narrower request for that endpoint is auto-rejected as "superseded by" the rejected draft, and the pending list ends up empty.

This affects the operator, who is shown no request while the agent has one outstanding and has been told it was rejected.

## Problem Statement

In manual approval mode, a gateway (mechanistic) draft that is no longer pending can still supersede an agent-authored proposal for the same `(host, port, binary)`. In our runs it happened when another denied connection to that endpoint followed the agent's proposal. The agent's proposal is auto-rejected with `superseded by chunk <id>`, where `<id>` is a draft the operator already rejected, and `openshell rule get <sandbox> --status pending` then shows nothing for that endpoint.

We saw the same outcome when the draft had itself been superseded by the agent's proposal about nine seconds earlier: the draft, already rejected, supersedes the proposal that replaced it, and both end rejected.

Related: #5555 reports an agent proposal superseded by a fresh, pending mechanistic chunk, with one chunk left pending. Here the superseding chunk is not pending and nothing is left pending. A fix for one may not cover the other.

Reproduced on v0.1.11 and on v0.1.12-pre.4.

## Impact / Why This Matters

The operator's pending list is empty, so the operator is not shown that the agent asked for anything. The agent is told its request was rejected, with a reason that names a draft the operator had already turned down. `openshell rule history` shows the agent's chunk as rejected and does not print the reason.

No access is granted. This fails closed and we do not consider it a security issue. The cost is a lost request: the narrow, reviewable proposal that the Policy Advisor loop exists to put in front of a reviewer never reaches one.

Workaround today: find the agent's chunk id in `openshell rule history` and approve it with `openshell rule approve <sandbox> --chunk-id <id>`. In our run that loaded only the narrow rule. It is not sufficient because the operator first has to know a request exists, and the empty pending list is what hides it.

## Acceptance Criteria

- [ ] After an operator rejects a gateway draft for an endpoint, a later agent proposal for the same `(host, port, binary)` is not auto-rejected as superseded by that draft.
- [ ] No chunk is auto-rejected with `superseded by chunk <id>` when `<id>` is not pending at that moment.
- [ ] The agent's proposal stays pending and visible in `openshell rule get <sandbox> --status pending` until the operator decides.
- [ ] The documented direction still works: an agent proposal supersedes an earlier pending gateway draft for the same endpoint.

## Reproduction Steps

Only the `openshell` CLI, plus `curl` inside the sandbox. The default sandbox image has a shell but no `curl`, so these steps use a minimal image that adds it. Any image with `curl` should do. Ours was:

```
FROM docker.io/library/ubuntu:24.04
RUN apt-get update && apt-get install -y curl ca-certificates && rm -rf /var/lib/apt/lists/*
```

0. Fresh sandbox, manual approval, Policy Advisor on.

```bash
openshell sandbox create --name repro-supersede --approval-mode manual --from <IMAGE> --detach
openshell settings set repro-supersede --key agent_policy_proposals_enabled --value true
openshell settings set repro-supersede --key proposal_approval_mode --value manual
openshell rule history repro-supersede
# expect: no rule history
```

1. The agent requests a host no rule admits. It is denied and a gateway draft appears.

```bash
openshell sandbox exec repro-supersede -- /usr/bin/curl -sS -o /dev/null -w 'http_code=%{http_code}\n' https://httpbin.org/get
sleep 15
openshell rule get repro-supersede --status pending
# expect: one pending draft, rule allow_httpbin_org_443, [L4, no HTTP method/path filter]
```

2. The operator rejects the draft.

```bash
openshell rule reject repro-supersede --chunk-id <DRAFT_ID> --reason "operator said no to the broad httpbin draft"
openshell rule get repro-supersede --status pending
# expect: no network rules
```

3. The agent submits a narrow proposal through `policy.local`. Save this as `proposal.json`:

```json
{
  "intent_summary": "Allow curl to GET https://httpbin.org/get",
  "operations": [
    { "addRule": { "ruleName": "httpbin_get_curl", "rule": {
        "name": "httpbin_get_curl",
        "endpoints": [ { "host": "httpbin.org", "port": 443, "protocol": "rest", "enforcement": "enforce",
                         "rules": [ { "allow": { "method": "GET", "path": "/get" } } ] } ],
        "binaries": [ { "path": "/usr/bin/curl" } ] } } }
  ]
}
```

```bash
openshell sandbox exec repro-supersede -- /usr/bin/curl -sS -X POST -H 'Content-Type: application/json' \
  --data-binary @- http://policy.local/v1/proposals < proposal.json
# expect: accepted_chunk_ids: ["<AGENT_ID>"]
openshell rule get repro-supersede --status pending
# expect: one pending chunk <AGENT_ID>, rule httpbin_get_curl, [L7 rest, allow GET /get]
```

4. The agent retries its request once while it waits. It is denied again. This second denial is the trigger.

```bash
openshell sandbox exec repro-supersede -- /usr/bin/curl -sS -o /dev/null -w 'http_code=%{http_code}\n' https://httpbin.org/get
```

5. Wait and look.

```bash
sleep 15
openshell rule get repro-supersede --status pending
openshell rule get repro-supersede --status rejected
openshell sandbox exec repro-supersede -- /usr/bin/curl -sS http://policy.local/v1/proposals/<AGENT_ID>
```

Expected: the agent's proposal is still pending and visible to the operator.

Actual, v0.1.12-pre.4, 8 Dec 2026 02:06 UTC:

- Pending list: `No network rules for sandbox '<name>'`.
- Rejected list: both the gateway draft and the agent's proposal. The rejected draft shows `Hits: 2 (first seen 02:06:01, last seen 02:06:16)`. Steps 2 to 4 all ran within that last second.
- Agent side: `"status":"rejected","rejection_reason":"superseded by chunk <DRAFT_ID>"`.
- The agent's proposal was rejected 4.4 seconds after it was submitted.

Without step 4 the bug did not occur. In one run the agent's proposal was still pending a minute later, with no auto-reject in the logs.

## Environment

- OpenShell: `openshell 0.1.12-pre.4`, CLI and gateway, commit `46b354ed956a`. Also reproduced on v0.1.11, commit `2b03ec2`.
- OS: Debian GNU/Linux 13 (trixie), x86_64
- Deployment: local gateway started by hand, rootless Podman 5.4.2 compute driver
- Sandbox: manual approval mode, `agent_policy_proposals_enabled = true`, Ubuntu 24.04 + curl image

## Logs

From `openshell logs <sandbox>` on v0.1.12-pre.4. Times converted to UTC, lines shortened. `f8080add` is the gateway draft and `8173b97f` is the agent's proposal.

```shell
02:06:16.256 CONFIG:REJECTED gateway rejected draft chunk f8080add-...: add-rule allow_httpbin_org_443 [rejection_reason:operator said no to the broad httpbin draft actor:user:openshell-client]
02:06:16.388 CONFIG:PROPOSED agent_authored proposal chunk:8173b97f-... on httpbin.org:443 [GET /get] by /usr/bin/curl
02:06:20.832 Auto-rejected pending chunk: superseded by newer submission for same (host, port, binary)
02:06:20.832 CONFIG:REJECTED gateway rejected draft chunk 8173b97f-...: add-rule httpbin_get_curl [rejection_reason:superseded by chunk f8080add-... actor:gateway:auto]
```

## Agent Investigation

From reading the source. Nothing here is a tested patch.

- `supersede_other_pending_chunks_for_endpoint` in `crates/openshell-server/src/grpc/policy.rs` (line 1363 at v0.1.11 and at main `aa521db`) rejects every other pending chunk for the endpoint in the name of `new_chunk_id`. It does not check that `new_chunk_id` is itself still pending.
- Its caller passes the id returned by `put_draft_chunk`. For mechanistic submissions that is a dedup upsert, which returns the existing row's id whatever its status. In these runs the rejected draft's hit count rose to 2 when the agent retried.
- #2242, fixing #2165, added a still-pending guard for this same id aliasing to the neighbouring `self_reject_mechanistic_if_already_covered`. The supersede path has no such guard.
- The supersede function body is identical in v0.1.11, v0.1.12-pre.4 and main `aa521db`. We have not run main.

The v0.1.11 runs, with raw logs, are written up at https://github.com/RMac-triadicIntelligence/nonself-auth-conformance-openshell/blob/main/docs/06_SUPERSEDE_FINDING.md

