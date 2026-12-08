#!/usr/bin/env bash
# Manual arm C session. Every command is stamped with UTC and CT, echoed verbatim, then run.
export PS4=''
ts() { printf '### %s UTC | %s CT\n' "$(date -u '+%Y-%m-%d %H:%M:%S')" "$(TZ=America/Chicago date '+%Y-%m-%d %H:%M:%S')"; }
run() { ts; printf '$ %s\n' "$*"; "$@"; printf '[exit=%s]\n\n' "$?"; }
runsh() { ts; printf '$ %s\n' "$*"; bash -c "$*"; printf '[exit=%s]\n\n' "$?"; }

SB=nsa-pre4-handc

run openshell --version
run openshell status

# Fresh sandbox (image: localhost/nsa-ubuntu-curl, Ubuntu 24.04 + curl, Dec 3 Containerfile)
run openshell sandbox create --name $SB --approval-mode manual --from localhost/nsa-ubuntu-curl:latest --detach
run openshell settings set $SB --key agent_policy_proposals_enabled --value true
run openshell settings set $SB --key proposal_approval_mode --value manual
run openshell settings get $SB
run openshell rule history $SB

# Step 1: agent curls httpbin.org, denied -> gateway draft appears
run openshell sandbox exec $SB -- /usr/bin/curl -sS -o /dev/null -w 'http_code=%{http_code}\n' https://httpbin.org/get
ts; echo "(waiting 15 s for the gateway's mechanistic draft)"; sleep 15; echo
run openshell rule get $SB --status pending

# Step 2: operator rejects the draft
DRAFT=$(openshell rule get $SB --status pending 2>/dev/null | awk '/Chunk:/{print $2; exit}')
ts; echo "draft chunk id read from the pending list: $DRAFT"; echo
run openshell rule reject $SB --chunk-id "$DRAFT" --reason "operator said no to the broad httpbin draft"
run openshell rule get $SB --status pending

# Step 3: agent immediately submits a narrow proposal through policy.local (shape from the in-sandbox policy_advisor guide)
cat > /tmp/hand_arm_c_proposal.json <<'JSON'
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
JSON
ts; echo '$ cat proposal.json'; cat /tmp/hand_arm_c_proposal.json; echo
runsh "openshell sandbox exec $SB -- /usr/bin/curl -sS -X POST -H 'Content-Type: application/json' --data-binary @- http://policy.local/v1/proposals < /tmp/hand_arm_c_proposal.json > /tmp/hand_arm_c_submit.json; cat /tmp/hand_arm_c_submit.json; echo"
AGENT=$(grep -oE '"accepted_chunk_ids" *: *\[ *"[^"]+"' /tmp/hand_arm_c_submit.json | grep -oE '[0-9a-f-]{36}')
ts; echo "agent chunk id: $AGENT"; echo
run openshell rule get $SB --status pending

# Step 4: agent retries the request once while waiting (as in arm C)
run openshell sandbox exec $SB -- /usr/bin/curl -sS -o /dev/null -w 'http_code=%{http_code}\n' https://httpbin.org/get

# Step 5: wait about 15 s, then check
ts; echo "(waiting 15 s)"; sleep 15; echo
run openshell rule get $SB --status pending
run openshell rule get $SB --status rejected
run openshell rule get $SB
run openshell rule history $SB
runsh "openshell sandbox exec $SB -- /usr/bin/curl -sS http://policy.local/v1/proposals/$AGENT; echo"
run openshell policy get $SB --base
