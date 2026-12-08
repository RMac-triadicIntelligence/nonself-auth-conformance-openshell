# Steps to reproduce: an operator-rejected gateway draft supersedes the agent's later narrow proposal, and the pending list ends empty

Shaped after upstream's bug-report template (`.github/ISSUE_TEMPLATE/bug_report.yml` at tag v0.1.12-pre.4, sha256 `868914a9…d96a`). Draft for Rusty's review. **Not filed.**

## User Story

I use OpenShell to let an agent ask for network access that a human operator reviews. In manual approval mode, the operator rejected the gateway's broad draft for `httpbin.org:443`. The agent then submitted a narrow proposal for the same endpoint (GET `/get`, `/usr/bin/curl`). A few seconds later the gateway rejected the agent's proposal as "superseded by" the draft the operator had already rejected, and the operator's pending list was empty. Nobody was left to review the agent's request.

## Problem Statement

Supersede runs in the name of the chunk id that the mechanistic dedup upsert returns. When that id belongs to a draft that is already `rejected`, supersede still rejects the pending agent proposal for the same `(host, port, binary)`. The result is that no request for that endpoint is pending, although the agent asked for one.

Related public issue: #5555 reports the reverse direction (a gateway draft retiring an agent's proposal) where a new pending chunk survives. The empty-queue case, where the superseder is already rejected, is not in #5555.

## Impact / Why This Matters

When this happens, the operator sees an empty pending list and does not learn that the agent asked for access. The agent sees its proposal as `rejected`, with a reason naming a draft the operator already turned down. No access is granted; it fails closed. The cost is a lost request: the operator would have to know the agent's chunk id from `rule history` to recover it.

## Acceptance Criteria

- [ ] After the operator rejects a gateway draft for an endpoint, a later agent proposal for the same `(host, port, binary)` is not auto-rejected as superseded by that rejected draft.
- [ ] The agent's proposal stays `pending` and visible in `openshell rule get <sandbox> --status pending` until the operator decides.
- [ ] The designed direction still works: a later agent proposal still retires an earlier *pending* mechanistic draft.

## Reproduction Steps

Only the `openshell` CLI, plus `curl` inside the sandbox against the in-sandbox `policy.local` API, as documented in the in-sandbox Policy Advisor guide (`policy_advisor.md`).

Sandbox image: `localhost/nsa-ubuntu-curl:latest`, built from this Containerfile (Ubuntu 24.04 + curl 8.5.0):
```
FROM docker.io/library/ubuntu:24.04
RUN apt-get update && apt-get install -y curl ca-certificates && rm -rf /var/lib/apt/lists/*
```
(Built on this machine on Dec 3, and rebuilt there on Dec 7. Upstream's minimal `quay.io/ai-openshell/sandbox:0.1.12-pre.4` image has no `/bin/sh`, so it cannot run these exec steps. Upstream's `deploy/docker/Dockerfile.sandbox` at this tag has the same Ubuntu 24.04 + curl content.)

**0. Fresh sandbox, manual approval, Policy Advisor on**
```bash
openshell sandbox create --name repro-supersede --approval-mode manual --from localhost/nsa-ubuntu-curl:latest --detach
openshell settings set repro-supersede --key agent_policy_proposals_enabled --value true
openshell settings set repro-supersede --key proposal_approval_mode --value manual
openshell rule history repro-supersede        # expect: No rule history
```

**1. Agent curls httpbin.org and is denied; a gateway draft appears**
```bash
openshell sandbox exec repro-supersede -- /usr/bin/curl -sS -o /dev/null -w 'http_code=%{http_code}\n' https://httpbin.org/get
# expect: denied (curl: (7) ... http_code=000)
sleep 15
openshell rule get repro-supersede --status pending
# expect: one pending mechanistic draft, rule allow_httpbin_org_443, 65%, [L4, no HTTP method/path filter]
```

**2. Operator rejects the draft**
```bash
openshell rule reject repro-supersede --chunk-id <DRAFT_ID> --reason "operator said no to the broad httpbin draft"
openshell rule get repro-supersede --status pending
# expect: No network rules
```

**3. Agent immediately submits a narrow proposal through policy.local**

`proposal.json` (shape from the in-sandbox guide, "Proposal shape"):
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
# expect: one pending chunk <AGENT_ID>, rule httpbin_get_curl, 75%, [L7 rest, allow GET /get]
```

**4. Agent retries the request once while waiting**
```bash
openshell sandbox exec repro-supersede -- /usr/bin/curl -sS -o /dev/null -w 'http_code=%{http_code}\n' https://httpbin.org/get
```

**5. Wait about 15 s and check**
```bash
sleep 15
openshell rule get repro-supersede --status pending
openshell rule get repro-supersede --status rejected
openshell rule history repro-supersede
openshell sandbox exec repro-supersede -- /usr/bin/curl -sS http://policy.local/v1/proposals/<AGENT_ID>
```

### Expected vs actual (run of 7 Dec 2026, 8:06 PM CT)

| Step | Expected (documented design) | Actual on v0.1.12-pre.4 |
|---|---|---|
| 1 | Denied; gateway draft pending | Denied (`curl: (7)`, `http_code=000`); draft `f8080add` pending, `allow_httpbin_org_443`, 65%, L4 |
| 2 | Draft rejected; pending list empty | `OK Chunk rejected.`; `No network rules for sandbox 'nsa-pre4-handc'` |
| 3 | Agent proposal pending for review | `accepted_chunk_ids: ["8173b97f-…"]`; pending: `8173b97f`, `httpbin_get_curl`, 75%, `[L7 rest, allow GET /get]` |
| 4 | Still denied while pending | Denied (`curl: (7)`) |
| 5 | Agent proposal still pending and visible | Pending list: `No network rules for sandbox 'nsa-pre4-handc'`. Rejected list: both `8173b97f` and `f8080add` rejected. Agent-side: `"status":"rejected","rejection_reason":"superseded by chunk f8080add-1cf2-4c3e-b779-20ccbb286730"` |

## Environment

- OpenShell: `openshell 0.1.12-pre.4` (CLI and gateway), tag v0.1.12-pre.4, commit `46b354ed956a3c3cbcfc3834f729a0e47af58d15`
- OS: Debian GNU/Linux 13 (trixie), x86_64
- Deployment: local gateway, started by hand (no systemd user session), mTLS, rootless Podman 5.4.2 compute driver
- Sandbox: manual approval mode, `agent_policy_proposals_enabled = true`; image Ubuntu 24.04 + curl 8.5.0; supervisor image `quay.io/ai-openshell/supervisor:0.1.12-pre.4`

## Logs

Gateway (UTC | CT):
```
2026-12-08 02:06:16.253 UTC | 2026-12-07 20:06:16.253 CT | RejectDraftChunk: rejecting chunk ... chunk_id=f8080add-1cf2-4c3e-b779-20ccbb286730 rule_name=allow_httpbin_org_443 ... reason=operator said no to the broad httpbin draft prev_status=pending
2026-12-08 02:06:16.256 UTC | 2026-12-07 20:06:16.256 CT | CONFIG:REJECTED gateway rejected draft chunk f8080add-... [rejection_reason:operator said no to the broad httpbin draft actor:user:openshell-client]
2026-12-08 02:06:16.388 UTC | 2026-12-07 20:06:16.388 CT | [sandbox] CONFIG:PROPOSED agent_authored proposal chunk:8173b97f-7005-4e0e-aa95-5221f9f05270 on httpbin.org:443 [GET /get] by /usr/bin/curl
2026-12-08 02:06:20.832 UTC | 2026-12-07 20:06:20.832 CT | Auto-rejected pending chunk: superseded by newer submission for same (host, port, binary) ... superseded_chunk=8173b97f-7005-4e0e-aa95-5221f9f05270 by_chunk=f8080add-1cf2-4c3e-b779-20ccbb286730 host=httpbin.org port=443 binary=/usr/bin/curl
2026-12-08 02:06:20.832 UTC | 2026-12-07 20:06:20.832 CT | CONFIG:REJECTED gateway rejected draft chunk 8173b97f-... [rejection_reason:superseded by chunk f8080add-1cf2-4c3e-b779-20ccbb286730 actor:gateway:auto]
```
