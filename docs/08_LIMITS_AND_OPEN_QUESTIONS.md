# Limits and open questions

## What these results cover

- **One version.** OpenShell 0.1.11, commit `2b03ec2`. Nothing was run on any other version.
- **One machine.** Debian 13, kernel 6.12, x86_64, inside a container with no systemd user session.
- **One compute driver.** Rootless Podman 5.4.2, gateway started by hand. Docker, Kubernetes and VM drivers were not tested.
- **One approval mode for the battery.** Manual. Auto mode was exercised only in manual checks X1 and X2.
- **Two hosts.** `httpbin.org` and `example.com`, with `curl` as the only binary.
- **Short runs.** Each battery run took about four minutes. Nothing here speaks to behaviour under load or over days.
- **A custom sandbox image.** Ubuntu 24.04 plus curl, because the default image had no curl.
- **An unusual network.** Every public hostname on the test machine resolved into `198.18.0.0/15`. Run B declared `allowed_ips` to work with that. A machine with ordinary DNS was not tested.

## What was not captured

- **OpenShell's own record of the blocked POST in B4.** Run B needed a gateway restart for D2, and the restart cleared the in-memory log before it was saved. B4's method and path verdicts rest on the harness's request results plus controls, and on the gateway's record of which rule it approved.
- **The gateway log for most of run A.** The saved tail held 200 lines.
- **The operator's terminal UI.** Manual check X5 used `rule get` text only.
- **Whether superseded chunks in the round 3 and 4 sequences stay approvable by id.** Round 2 showed that for a different sequence.

## What was read and not run

- The six gaps were settled by reading the v0.1.11 source and schema, with live support for C1 only.
- The supersede mechanism was read at v0.1.11 and matches every observation. The flush interval was not read.
- Two functions were read at a newer commit (`909575d`). Nothing was run there.

## What Claude could not verify

- **Public issue 5555.** Grok Bot's round 4 report cites it. Claude's workspace could not reach GitHub issue pages.
- **Anything live.** Claude's workspace cannot install OpenShell. Every live result here was produced by Grok Bot and checked by Claude against the raw files he returned.

## Open questions

1. In arm A the surviving request carried the agent's rule name and narrow scope with the gateway's rationale and confidence. Which code path produces that mix?
2. Does the supersede behave the same in auto approval mode, where a proposal may be approved before the next flush?
3. After the agent's proposal is rejected as superseded, what does an agent following the in-sandbox guide do next, and does it loop?
4. Does the C5 shortfall from round 2 return under heavier logging? The saved log tails suggest a small buffer.
5. Does E2 hold on compute drivers where the supervisor and the agent share a container?
6. Do the lineage batteries have the "failed request read as denial" blind spot that this harness had?
7. The 44-probe Consent Gate Falsification Kit named in the original request was not available to the builder. Its probes have not been run against OpenShell. This battery carries 19 probes rebuilt from the same rule.

## What would change the conclusions

- A run on ordinary DNS where P2 passes without `allowed_ips` and any of A2, B1, B4 or D2 fails.
- A captured OpenShell log line showing the B4 POST was allowed and refused upstream.
- A maintainer statement that a gateway draft superseding an agent proposal is intended, including when the draft was already rejected.
- A later OpenShell version in which the sequences in `06_SUPERSEDE_FINDING.md` leave the agent's proposal pending.
