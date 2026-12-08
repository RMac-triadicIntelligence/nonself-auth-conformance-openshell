openshell rule reject repro-supersede --chunk-id 620925ef-36ff-4651-9c57-67f903cb7272 --reason "operator said no to the broad httpbin draft"
openshell rule get repro-supersede --status pending
# expect: no network rules
