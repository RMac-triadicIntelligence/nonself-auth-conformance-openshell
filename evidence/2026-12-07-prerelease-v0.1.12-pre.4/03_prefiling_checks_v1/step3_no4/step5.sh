sleep 15
openshell rule get repro-supersede-no4 --status pending
openshell rule get repro-supersede-no4 --status rejected
openshell sandbox exec repro-supersede-no4 -- /usr/bin/curl -sS http://policy.local/v1/proposals/b06b42b8-3fd3-44b9-b48f-02aa6cd01e2c
