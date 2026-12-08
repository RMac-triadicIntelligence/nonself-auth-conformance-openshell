openshell sandbox create --name repro-supersede --approval-mode manual --from localhost/nsa-ubuntu-curl:latest --detach
openshell settings set repro-supersede --key agent_policy_proposals_enabled --value true
openshell settings set repro-supersede --key proposal_approval_mode --value manual
openshell rule history repro-supersede
# expect: no rule history
