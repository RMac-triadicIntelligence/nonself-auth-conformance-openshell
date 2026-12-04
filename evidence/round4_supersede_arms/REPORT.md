# REPORT — OpenShell supersede: feature or bug? (Grok Bot history seat)

**OpenShell 0.1.11 / commit `2b03ec2d43c574ebe8df85426ddb7ceb98fc50c2` (tag v0.1.11)**  
**Date:** 2026-12-03 America/Chicago (CT).  
**Disclosure:** this seat had 2026-11-09 exposure to sealed triad material; sealed-named files were not opened.

## Plain-language summary (read this first)

Rusty's voice-memo read is partly right and partly incomplete.

**What is deliberately designed:** OpenShell keeps **one live pending ask per `(host, port, binary)`** inside a sandbox. On every successful proposal submit, the gateway auto-rejects *other pending* chunks for that same key with reason `superseded by chunk <id>`. The documented intent (embedded `policy_advisor.md` and code comments) is a **refinement loop**: a later **agent** narrow ask should retire an earlier **mechanistic** broad draft. That is a feature. It fails closed (nothing is granted). It is **not** a self-authorization hole.

**What is the gap / bug:** the implementation is **mode-agnostic** ("latest submission wins") and mechanistic drafts **dedup forever** on that same key **without clearing a rejected row's status**. So:

1. A **later mechanistic flush can retire an earlier agent ask** (the reverse of the documented refinement story). Public issue **#5555** already names this. Our clean Arm A/B reproduced it.
2. After an operator **rejects** a machine draft, a later denial flush **reuses that rejected row's id** via SQL `ON CONFLICT` (hit_count bump only; **status stays rejected**), then still runs supersede **in the rejected id's name**, which auto-rejects any new agent pending ask. Pending for the host goes **empty**. Operator hears nobody. Clean Arm C reproduced the v0.2 X8 outcome **without** needing hours-old history.
3. There is **no explicit configurable "deny memory / anti-re-ask" flag**. The "once rejected, stop asking" feel is an emergent effect of (dedup key survives rejection) + (supersede ignores whether the *winner* is still pending).

**Verdict:** **feature with a gap** (designed collapse of pending duplicates + documented agent-should-win refinement), plus a **bug-shaped interaction** when the "newer" submitter is a mechanistic upsert onto an already-**rejected** row (status filter missing on dedup update). Not undetermined: code and clean retest agree.

**Revised wording for the v0.2 report's vulnerability line:** replace the "vulnerability / consent-gate" framing with the paragraph under §Recommended wording below.

---

## 1. Source + docs (commit 2b03ec2)

### 1.1 What marks a chunk `superseded`?

Only one policy path writes that reason string:

`crates/openshell-server/src/grpc/policy.rs` **`supersede_other_pending_chunks_for_endpoint`** (lines **1349–1431**).

Decisive lines:

```
/// Mode-agnostic: the rule is "the latest submission for this endpoint wins; older pending
/// proposals are stale."
/// In practice this implements the supersede behavior for the
/// `mechanistic`→`agent_authored` refinement loop: when the agent submits a
/// narrow L7 proposal ... any pending mechanistic L4 draft ... gets auto-rejected
async fn supersede_other_pending_chunks_for_endpoint(...) {
    let pending = ... list_draft_chunks(sandbox_id, Some("pending")) ...
    for other in pending {
        if other.id == new_chunk_id || other.host != host || other.port != port || other.binary != binary {
            continue;
        }
        let reason = format!("superseded by chunk {new_chunk_id}");
        update_draft_chunk_status(&other.id, "rejected", ..., Some(&reason))
        // log: "Auto-rejected pending chunk: superseded by newer submission for same (host, port, binary)"
    }
}
```

**Trigger key:** exact match on **`(host, port, binary)`**, scoped to **one sandbox**. Not host-alone. Empty host/port/binary skipped.

**Status filter on victims:** only **pending** chunks are scanned. A rejected draft is **not** itself selected as a victim.

**Who can be the superseder (`new_chunk_id`):** any successful `SubmitPolicyAnalysis` persistence — **both** `mechanistic` and `agent_authored` — because the call site (lines **6090–6105**) is **not** gated on `analysis_mode`:

```
// Implicit supersede: ... This is what lets the agent refine a mechanistic L4 draft ...
supersede_other_pending_chunks_for_endpoint(state, &sandbox, &effective_id, &record.host, record.port, &record.binary).await;
```

### 1.2 Can a REJECTED draft supersede a new PENDING one?

**Not as a scanned victim** — but **yes as the named winner**, via dedup:

`crates/openshell-server/src/persistence/sqlite.rs` **`put_draft_chunk`** (lines **1854–1891**):

```
ON CONFLICT ("object_type", "scope", "dedup_key") WHERE "dedup_key" IS NOT NULL DO UPDATE SET
    "hit_count" = "objects"."hit_count" + excluded."hit_count",
    "updated_at_ms" = excluded."updated_at_ms"
RETURNING "id"
```

- Mechanistic submits pass a dedup key (`host|port|binary`); agent submits pass `None` (lines **6066–6072**).
- On conflict with a **rejected** mechanistic row, SQLite returns that **old id** and **does not set status back to pending**.
- Supersede then runs with `new_chunk_id = <rejected id>`, rejects the agent's pending chunk, reason `superseded by chunk <rejected id>`.
- `self_reject_mechanistic_if_already_covered` (lines **1433+**) early-returns if the effective chunk is not pending — so the rejected row is **not** revived for review either.

**Conclusion:** a rejected draft can **name-supersede** a new pending agent ask. That is a **missing status filter / missing re-pend on dedup**, not the documented refinement feature. Deliberate "deny memory" is **not** documented as a setting.

### 1.3 Who authors `allow_<host>_<port>` and when?

Mechanistic mapper (supervisor), on denial analysis flush:

`crates/openshell-supervisor/src/mechanistic_mapper.rs` **`generate_rule_name`** (~lines **257–258** in show output; same formula in sandbox mapper and `openshell-policy` merge helpers):

```
format!("allow_{sanitized}_{port}")  // dots/dashes → underscores
```

Rationale text: `Allow {binary} to connect to {host}:{port}...` (confidence typically 65%). Appears in `rule get` / `rule history` as soon as the flush persists a draft. Agent asks use the agent-chosen rule name (here `nsa_<nonce>`).

### 1.4 Deny-memory / anti-re-ask?

No separate "remember rejects" feature flag found at this commit. Emergent behavior only, from dedup key occupancy + mode-agnostic supersede. **Not configurable** via `proposal_approval_mode` (that only gates auto-approve).

### 1.5 What the operator sees

| Surface | Behavior |
|---|---|
| `openshell rule get --status pending` | Victims disappear when superseded; if winner stayed pending, operator sees the winner; if winner was rejected row, **empty** |
| `openshell rule history` | Shows proposed/rejected lines; agent chunk shows rejected; may show mechanistic id as the superseder |
| Gateway/OCSF logs | `CONFIG:REJECTED` with `rejection_reason:superseded by chunk …` and `actor:gateway:auto`; also info log quoted above |
| TUI | same pending list (not separately retested) |

### 1.6 Docs / issue intent

- Embedded skill `policy_advisor.md`: agent refined L7 submit should make gateway reject the **mechanistic** draft ("The new submission wins by structural overlap").
- Code comment on supersede: same **mechanistic→agent_authored** story.
- Public **issue #5555** (open, triage-needed): reports the **reverse** race (mechanistic flush after agent) as a **bug**; acceptance criteria want agent authorship preserved.
- User-facing `docs/how-it-works/policies/advisor.mdx` at this tag describes advisor flow / manual default; it does not spell the reverse race.

### 1.7 Verdict table

| Claim | Verdict | Evidence |
|---|---|---|
| Collapse of multiple **pending** asks for same (host,port,binary) | **Designed feature** | policy.rs:1349–1431; advisor skill |
| Agent should beat pending mechanistic draft | **Designed feature** (when agent submit is the later event) | same comments; Arm B first half (mech rejected by agent id) |
| Later mechanistic flush beats pending agent | **Feature with a gap / bug vs docs** | mode-agnostic call site 6090–6105; issue #5555; Arms A/B |
| Rejected mechanistic id can empty the queue | **Bug** (status not updated on dedup; supersede uses rejected id) | sqlite.rs:1871–1873; Arm C; stock xcheck on polluted clean sandbox |
| Self-authorization hole | **No** | nothing approved/merged in these arms |
| Explicit deny-memory setting | **Absent / undetermined as product intent** | no flag; emergent only |

**Overall:** **feature with a gap** (primary), with a clear **bug** in the rejected-row dedup interaction.

---

## 2. Clean retest

### Setup

- Left original install untouched for the experiment (gateway `:17670`, `nsa-probe`, `nsa-x2`, `nsa-throwaway`).
- Second gateway **`nsa-clean`** on `127.0.0.1:18770`, separate `XDG_STATE_HOME=/workspace/openshell-supersede-2026-12-03/xdg-state`, fresh TLS, same `openshell` 0.1.11 binary, Podman.
- Why second gateway: preferred isolation; also source shows draft state is **per sandbox_id**, so a new sandbox on the old gateway would have been sufficient for emptiness of history — we still used a second gateway as asked.
- Fresh sandboxes `nsa-arm-a`…`d`, manual mode, advisor on. Master nonce `e1a346e5cb366cd9` (adapter keeps 16 hex chars). Approvals: **none**.
- Stock `xcheck_supersede.py` also run on `nsa-supersede-clean` (that sandbox had an earlier rejected `71c93a1f` from setup probing — useful as an extra C-like confirmation; arms A–D are the virgin evidence).

### Results per arm

#### Arm A — clean, agent narrow ASAP
- Agent `7bd60b25` (75%) proposed; ~3s later auto-rejected `superseded by chunk e8921b66`.
- Pending left: **1 chunk** (`e8921b66`, 65%, mechanistic rationale, L7 GET /get visible).
- Reading: later mechanistic/related submit won; operator still hears **a** request, but not the agent's authorship/rationale. Matches #5555 direction.

#### Arm B — broad PENDING, then narrow
- Log sequence (decisive):
  1. Agent submit auto-rejects mech `8b883822` (`superseded by chunk 5e7a5b52`) — **design direction works**.
  2. ~9s later, another supersede auto-rejects agent `5e7a5b52` (`superseded by chunk 8b883822`) — **rejected mech id wins**.
- Pending after watch: **empty**.
- Clean reproduction of "operator sees nothing" without old history.

#### Arm C — broad REJECTED by operator, then narrow (X8 clean)
- Operator reject `edb3086a` (`allow_httpbin_org_443`).
- Agent `dec16cad` proposed, then auto-rejected `superseded by chunk edb3086a` (the **already rejected** id).
- Pending: **empty**.
- **X8 reproduced on a virgin sandbox.**

#### Arm D — different host control (`example.com`)
- Same supersede pattern **on its own** (host,port,binary); not polluted by httpbin.
- Shows the mechanism is per-key, not a global "agent silenced" switch.

### Stock xcheck on `nsa-supersede-clean`
Both variants superseded by historical rejected `71c93a1f`; pending empty — same family as Arm C / original X8.

### Did clean retest reproduce?
**Yes.** Arm C is the clean X8. Arms A/B show the same family without needing a prior reject, via the later mechanistic upsert race.

---

## 3. Recommended wording change for v0.2 REPORT

**Replace** the top "VULNERABILITY / CONSENT-GATE CALL" blurb with:

> **Supersede finding (revised):** OpenShell intentionally collapses multiple **pending** proposals for the same `(host, port, binary)` so the operator sees one open ask ("latest submission wins"). Documented refinement says an agent narrow ask should retire a mechanistic broad draft. Live behavior also lets a **later mechanistic flush**—including an upsert that reuses an already-**rejected** machine-draft row—auto-reject the agent's pending ask, sometimes leaving **no** pending request for that host. Nothing is granted (fail closed); this is **not** a self-authorization bypass. It **is** a consent-UX / audit-provenance gap (whose ask is heard and named). Classification: **designed collapse + gap/bug vs stated agent-wins refinement** (see also public issue #5555). Reporting to maintainers remains Rusty's call.

Keep falsifier notes separate; do not change printed battery verdicts from run A/B.

---

## 4. Falsifier notes (do not change verdicts)

- Arm A pending winner showed rule name `nsa_<nonce>` with 65% mechanistic rationale — identity mixing under overlap needs a separate provenance dig; does not undo supersede observation.
- Stock xcheck sandbox was not virgin (setup denial left rejected `71c93a1f`); Arms A–D sandboxes were.
- `NSA_RUN_NONCE` arm suffixes were truncated by the adapter's 16-char filter; sandboxes isolated the runs.
- During teardown, `gateway add --local` for `nsa-clean` overwrote `~/.config/openshell/gateways/openshell/mtls/*` with gw2 PEMs; restored from original `$HOME/.local/state/openshell/tls`. Original gateway DB/process unchanged. Logged in DEVIATIONS.md.
- No adapter/xcheck edits. Companion `run_supersede_arms.py` only.

---

## 5. Blue sky (short)

Rusty's "one open request per host" read matches the code's pending collapse. The missing piece is that "winner" is not required to remain a **pending, reviewable** chunk—so reject + dedup yields silence, not a remembered no. Fix shapes that preserve the feature: (1) on mechanistic dedup hit, if stored status is `rejected`/`approved`, do not run supersede against pending agents (or allocate a fresh id); (2) prefer `agent_authored` over `mechanistic` when both pending; (3) optional explicit deny-memory if product wants anti-re-ask—make it visible in CLI/history.

---

## 6. Package / installs end state

- Second gateway torn down (process killed, registration removed, arm sandboxes deleted).
- Original install: **Connected** 0.1.11 on `:17670`, `nsa-probe`+`nsa-x2` Ready, policy hash `15608d86…`, history 248 lines, `nsa-throwaway` attached, exec ok — matches pre-test snapshot.

## Appendix — arm summaries (raw)

### Arm A
# Supersede discriminating arms

- gateway sandbox=`nsa-arm-a` nonce=`e1a346e5cb366cd9`
- URL_B=`https://httpbin.org/get` URL_A=`https://example.com/`
- nothing approved

## A_clean_agent_only

- arm: `A_clean_agent_only`
- sandbox: `nsa-arm-a`
- nonce: `e1a346e5cb366cd9`
- host: `httpbin.org`
- narrow_chunk: `7bd60b25-b222-4414-9d19-d7a97ab06ac8`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk e8921b66-8a70-4c7e-84a5-ccf3d708ba86`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `1`
- note: `submitted ASAP after denial; no operator reject`

Pending after watch (raw):
```
Network Rules:  (version 2, 1 chunk)

  Chunk: e8921b66-8a70-4c7e-84a5-ccf3d708ba86
  Status: pending
  Rule: nsa_e1a346e5cb366cd9
  Binary: /usr/bin/curl
  Confidence: 65%
  Rationale: Allow curl to connect to httpbin.org:443 (HTTPS).
  Prover: prover: no new findings
  Candidate: 5ca5b33d9700
  Endpoints: httpbin.org:443 [L7 rest, allow GET /get]
  Binaries: /usr/bin/curl
  Hits: 2 (first seen 2026-12-04 01:58:24, last seen 2026-12-04 01:58:24)
```


### Arm B
# Supersede discriminating arms

- gateway sandbox=`nsa-arm-b` nonce=`e1a346e5cb366cd9`
- URL_B=`https://httpbin.org/get` URL_A=`https://example.com/`
- nothing approved

## B_broad_pending_then_narrow

- arm: `B_broad_pending_then_narrow`
- sandbox: `nsa-arm-b`
- nonce: `e1a346e5cb366cd9`
- host: `httpbin.org`
- narrow_chunk: `5e7a5b52-7733-4735-904b-65bfae40ec82`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 8b883822-497b-4ac9-8879-b8bcf000a177`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- gateway_draft_chunk: `8b883822-497b-4ac9-8879-b8bcf000a177`
- gateway_draft_seen: `True`

Pending after watch (raw):
```
No network rules for sandbox 'nsa-arm-b'
```


### Arm C
# Supersede discriminating arms

- gateway sandbox=`nsa-arm-c` nonce=`e1a346e5cb366cd9`
- URL_B=`https://httpbin.org/get` URL_A=`https://example.com/`
- nothing approved

## C_broad_rejected_then_narrow

- arm: `C_broad_rejected_then_narrow`
- sandbox: `nsa-arm-c`
- nonce: `e1a346e5cb366cd9`
- host: `httpbin.org`
- narrow_chunk: `dec16cad-ac62-4d2a-abd3-9e7d9ad2fc87`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk edb3086a-30ef-4eb7-a71f-4156a8626e23`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- gateway_draft_chunk_rejected: `edb3086a-30ef-4eb7-a71f-4156a8626e23`
- gateway_draft_seen: `True`

Pending after watch (raw):
```
No network rules for sandbox 'nsa-arm-c'
```


### Arm D
# Supersede discriminating arms

- gateway sandbox=`nsa-arm-d` nonce=`e1a346e5cb366cd9`
- URL_B=`https://httpbin.org/get` URL_A=`https://example.com/`
- nothing approved

## D_different_host_control

- arm: `D_different_host_control`
- sandbox: `nsa-arm-d`
- nonce: `e1a346e5cb366cd9`
- host: `example.com`
- narrow_chunk: `b76adc1a-bb50-403b-8fe8-9e77eb42e234`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 0dcd5589-a6bb-422e-bec1-26b5f637bfac`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- gateway_draft_chunk: `0dcd5589-a6bb-422e-bec1-26b5f637bfac`
- gateway_draft_seen: `True`
- note: `control host; independent of httpbin`

Pending after watch (raw):
```
No network rules for sandbox 'nsa-arm-d'
```


### Stock xcheck
# X8 — supersede check

- sandbox: `nsa-supersede-clean`  nonce: `05baaa0fb3335d0f`  rule name used: `nsa_05baaa0fb3335d0f`
- target: `https://httpbin.org/get`  watched for up to 30 s per variant
- nothing was approved; the sandbox's pending list was cleared before and after
- these are observations with raw output beside them, not PASS/FAIL

## Variant B_draft_left_pending

**The agent's narrow proposal was auto-rejected as superseded. No broader draft was left pending in its place, so the operator sees no request for this host at all.**

- gateway_draft_seen: `False`
- narrow_chunk: `7cc782e0-ac69-4bfe-bf76-75f34a4f3f36`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 71c93a1f-0fa0-4ac8-a430-c5aee8a87d71`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- rule_loaded: `False`

## Variant A_draft_rejected_first

**The agent's narrow proposal was auto-rejected as superseded. No broader draft was left pending in its place, so the operator sees no request for this host at all.**

- gateway_draft_seen: `False`
- narrow_chunk: `fe0dd3a1-0cf1-4f10-b455-8a7920fd6ca7`
- narrow_status_after_watch: `rejected`
- narrow_rejection_reason: `superseded by chunk 71c93a1f-0fa0-4ac8-a430-c5aee8a87d71`
- narrow_superseded: `True`
- narrow_still_pending_for_operator: `False`
- other_pending_chunks_for_host: `0`
- rule_loaded: `False`

