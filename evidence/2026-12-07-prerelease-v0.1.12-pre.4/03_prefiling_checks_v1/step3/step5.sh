sleep 15
openshell rule get repro-supersede --status pending
openshell rule get repro-supersede --status rejected
openshell sandbox exec repro-supersede -- /usr/bin/curl -sS http://policy.local/v1/proposals/d188b374-992b-4225-bc3b-57d2e9634462
