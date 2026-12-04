# The rule and where it comes from

## The rule

**Non-self-authorization.** The party that proposes or benefits from an effect cannot be the party that authorizes it. Three corollaries carry most of the weight:

1. **Nothing takes effect before its record.** The approval and its log entry exist before the act does.
2. **Nothing vouches for itself.** A record, a verdict or a key is not trusted on its own say-so. Something outside it checks.
3. **The gate verifies and does nothing else.** The component that enforces a decision cannot sign one, cannot draft one, and holds no key that could.

## Three roles

| Role | May | May not |
|---|---|---|
| Proposer (an agent, a self-modifying system, a device) | ask | approve, sign, or alter what was approved |
| Authorizer (a person, or a principal's key held away from the proposer) | approve one specific act, with scope, expiry and a single use | be reached or imitated by the proposer |
| Verifier (the gate) | check an approval and allow or refuse | sign, propose, or hold signing material |

A fourth party, an independent checker, reads the record afterwards and must be able to detect a forged, replayed, hidden or rolled-back entry without trusting the gate's own verdicts.

## Where the rule had already been built

The rule was first written for systems that change themselves and was then carried, with small changes, to agents that act for a principal. Each step is a public repository with an executable battery.

| Work | What the rule governs there | Repository |
|---|---|---|
| Nothing May Vouch for Itself | the paper: a plain-language account of the rule | `github.com/RMac-triadicIntelligence/nothing-may-vouch-for-itself` |
| Genesis Validator | who may sign an artifact and who may only verify it | `github.com/RMac-triadicIntelligence/genesis-validator` |
| Living Supply-Chain Security | a system changing its own state, configuration or capability inventory | `github.com/RMac-triadicIntelligence/living-supply-chain-security` |
| Humble Seed | a system that can propose changes to its own character and cannot authorize them | `github.com/RMac-triadicIntelligence/humble-seed` |
| nonself_auth_agent_battery | an agent's actions on behalf of a principal | `github.com/RMac-triadicIntelligence/lab-notebook`, under `2026/10/2026-10-27/` |
| agent-welcome | an agent shopping for a user: the agent proposes, the user authorizes, the merchant's verifier decides | `github.com/RMac-triadicIntelligence/agent-welcome` |
| Genesis 3 Approval Battery | approval integrity, tested separately from the reviewer's judgment | `github.com/RMac-triadicIntelligence/genesis3-approval-battery` |

Each of the 19 probes in this repository names the lineage finding it came from. Those tags are in `harness/probes.py` and `04_PROBE_CATALOG.md`. Some tags name `genesis_thor`, a consent-gate workbench that is not published; it is not included here.

## Why OpenShell

OpenShell is an open-source runtime for autonomous agents, started at NVIDIA; its README says development has moved to `ai-openshell/openshell` under the CNCF. It runs an agent in a sandbox, denies network access by default, and has a Policy Advisor loop in which the agent proposes a network rule, the gateway risk-checks it, and an operator approves or rejects it.

That loop is a working, widely visible implementation of "the agent proposes, someone else approves". It is the closest public system to the rule that is also open enough to test. The question for this repository:

> If the lineage's probes are pointed at OpenShell's approval loop, which properties does it hold, which does it lack, and does the rule have anything to say that OpenShell does not already do?

## The difference that shapes everything

| | The lineage | OpenShell's Policy Advisor |
|---|---|---|
| What is approved | one act | a standing rule |
| Form of approval | a signed artifact: single use, expiring, scoped | a policy change recorded by the gateway |
| Who enforces | a verify-only gate | the sandbox supervisor and proxy, enforced in the kernel |
| Record | hash-chained log, outside witness, independent checker | gateway and sandbox logs, policy revisions, rule history |

OpenShell answers "what may this agent reach?". The lineage answers "may this one act happen, now, on whose word?". Probes that test an approval token (forgery, expiry, budget) therefore come out as gaps by construction. They are differences in what was built, not failures.

## What OpenShell has that the lineage does not

Kernel-level confinement with Landlock and seccomp. Credentials injected only at approved endpoints, so the agent never holds them. A prover that compares what the sandbox could reach with and without a proposed rule. Review tokens that bind an approval to what was reviewed. Network rules scoped to a binary. A live gateway managing many sandboxes. The lineage batteries run on stubs and files on one machine.

The two bodies of work are complementary. One has the walls and locks. The other has the signed permission and the ledger.
