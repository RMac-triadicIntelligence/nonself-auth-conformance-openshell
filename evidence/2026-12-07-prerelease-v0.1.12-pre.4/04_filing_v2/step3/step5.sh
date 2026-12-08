sleep 15
openshell rule get repro-supersede --status pending
openshell rule get repro-supersede --status rejected
openshell sandbox exec repro-supersede -- /usr/bin/curl -sS http://policy.local/v1/proposals/385cfc5a-40dc-4f0d-ba3b-2722445ab7ca
