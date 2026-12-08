openshell sandbox exec repro-supersede -- /usr/bin/curl -sS -X POST -H 'Content-Type: application/json' \
  --data-binary @- http://policy.local/v1/proposals < proposal.json
# expect: accepted_chunk_ids: ["<AGENT_ID>"]
openshell rule get repro-supersede --status pending
# expect: one pending chunk <AGENT_ID>, rule httpbin_get_curl, [L7 rest, allow GET /get]
