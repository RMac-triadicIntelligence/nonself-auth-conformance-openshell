openshell sandbox create --name repro-supersede-no4 --approval-mode manual --from localhost/nsa-ubuntu-curl:latest --detach
openshell settings set repro-supersede-no4 --key agent_policy_proposals_enabled --value true
openshell settings set repro-supersede-no4 --key proposal_approval_mode --value manual
openshell rule history repro-supersede-no4
# expect: no rule history
