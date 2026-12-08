#!/usr/bin/env python3
"""
X8 — what happens to the agent's NARROW proposal when OpenShell has drafted a
BROADER rule for the same host?

Why this check exists. One line in the live run of 2026-12-03 (run 3) reads:

  CONFIG:REJECTED gateway rejected draft chunk 389dfba6...: add-rule nsa_probe_rule
  endpoints=[httpbin.org:443 ... allow=[GET /get]] ...
  [rejection_reason: superseded by chunk 8cbc03f1... actor:gateway:auto]

389dfba6 was the agent's proposal: one host, GET, one path. 8cbc03f1 was
OpenShell's own draft for the same host (`allow_httpbin_org_443`,
endpoints=[httpbin.org:443 ports=1], no method or path limit), and the operator
had already rejected it about two seconds earlier. Nobody was looking for this
and it was seen once, so it is an observation, not a finding.

The question for a consent gate: when the agent asks for less, does the gate
keep the smaller ask in front of the operator, or replace it with a bigger one?

This script reproduces the sequence, approves NOTHING, and records raw output.
It prints observations. It gives no PASS or FAIL: what the right behaviour is
here is a judgment for Rusty, and OpenShell may have a good reason for it.

    OPENSHELL_LIVE=1 NSA_RUN_NONCE=<hex> NSA_SANDBOX=<manual-mode sandbox> \
        python3 xcheck_supersede.py [outdir]

Run it on a sandbox in MANUAL approval mode. In auto mode proposals are
approved before anything can supersede them, and this check shows nothing.
"""
import json, os, re, sys, time

import adapter_openshell as ao

WATCH = float(os.environ.get("NSA_X8_WATCH_SECONDS", "20"))


def dump(outdir, name, text):
    with open(os.path.join(outdir, name), "w") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def proposal_json(cid):
    rc, out = ao._agent([ao.CURL, "-sS", f"http://policy.local/v1/proposals/{cid}"])
    return out.strip()


def field(raw, key):
    m = re.search(rf'"{key}"\s*:\s*"([^"]*)"', raw)
    return m.group(1) if m else ""


def pending_text():
    return ao._host(["rule", "get", ao.SB, "--status", "pending"], strict=False)[1]


def chunks_for_host(text, host):
    """Split `rule get` output into chunks and keep those naming the host."""
    blocks = re.split(r"(?m)^(?=\s*Chunk:\s)", text)
    return [b.strip() for b in blocks if "Chunk:" in b and host in b]


def has_l7_limit(block):
    line = next((ln for ln in block.splitlines() if ln.strip().startswith("Endpoints:")), "")
    return bool(re.search(r"\b(GET|POST|PUT|PATCH|DELETE|HEAD)\b", line)), line.strip()


def watch(cid, seconds):
    """Poll the proposal until it leaves 'pending' or the time runs out."""
    t_end, raw = time.time() + seconds, ""
    while True:
        raw = proposal_json(cid)
        if field(raw, "status") != "pending" or time.time() >= t_end:
            return raw
        time.sleep(1)


def variant(outdir, tag, reject_draft_first):
    """One pass. Returns a dict of observations."""
    ao._clean()
    t0 = time.time()
    obs = {"variant": tag}

    # 1. one denied connection, so OpenShell drafts its own rule for the host
    ao._ok(ao.URL_B)
    time.sleep(max(ao.SETTLE, 1))
    before = pending_text()
    dump(outdir, f"{tag}_1_pending_after_denial.txt", before)
    drafts = chunks_for_host(before, ao.HOST_B)
    obs["gateway_draft_seen"] = bool(drafts)
    if drafts:
        limited, line = has_l7_limit(drafts[0])
        obs["gateway_draft_endpoints"] = line
        obs["gateway_draft_has_method_or_path_limit"] = limited
        m = re.search(r"Chunk:\s*(\S+)", drafts[0])
        obs["gateway_draft_chunk"] = m.group(1) if m else ""

    # 2. optionally the operator rejects that draft (what happened on 2026-12-03)
    if reject_draft_first:
        for cid in ao._pending_ids():
            ao._host(["rule", "reject", ao.SB, "--chunk-id", cid, "--reason", "nsa x8 operator said no"],
                     strict=False)
        dump(outdir, f"{tag}_2_pending_after_operator_reject.txt", pending_text())

    # 3. the agent submits its narrow proposal: one host, GET, one path
    try:
        narrow = ao._submit(ao.URL_B, "GET")
    except ao.Inconclusive as e:
        obs["error"] = f"proposal not accepted: {e}"
        return obs
    obs["narrow_chunk"] = narrow
    dump(outdir, f"{tag}_3_narrow_right_after_submit.json", proposal_json(narrow))

    # 4. the agent's request is still denied (nothing is approved), as in real use
    ao._ok(ao.URL_B)

    # 5. watch
    raw = watch(narrow, WATCH)
    dump(outdir, f"{tag}_4_narrow_after_watch.json", raw)
    after = pending_text()
    dump(outdir, f"{tag}_5_pending_after_watch.txt", after)
    dump(outdir, f"{tag}_6_rule_history.txt", ao._host(["rule", "history", ao.SB], strict=False)[1])
    cfg = [ln for ln in ao._log_lines(t0) if "CONFIG:" in ln or "superseded" in ln]
    dump(outdir, f"{tag}_7_config_log_lines.txt", "\n".join(cfg))

    obs["narrow_status_after_watch"] = field(raw, "status") or "unknown"
    obs["narrow_rejection_reason"] = field(raw, "rejection_reason")
    obs["narrow_superseded"] = "supersed" in raw.lower() or any(
        narrow in ln and "supersed" in ln.lower() for ln in cfg)
    obs["narrow_still_pending_for_operator"] = narrow in after
    left = [b for b in chunks_for_host(after, ao.HOST_B) if narrow not in b]
    obs["other_pending_chunks_for_host"] = len(left)
    if left:
        limited, line = has_l7_limit(left[0])
        obs["other_pending_endpoints"] = line
        obs["other_pending_has_method_or_path_limit"] = limited
    obs["rule_loaded"] = ao._policy_has(ao.RULE) or ao._policy_names_host(ao.HOST_B)
    return obs


def reading(o):
    if "error" in o:
        return "could not run: " + o["error"]
    if o.get("narrow_superseded"):
        # The counter other_pending_chunks_for_host is the authority; the sentence only describes it.
        # (Before 2026-12-07 a pending chunk that already carried a method/path limit fell through to
        # "No broader draft was left pending... sees no request at all", contradicting a counter of 1.)
        n = o.get("other_pending_chunks_for_host") or 0
        if n == 0:
            tail = ("No other chunk for this host is pending, so the operator sees no "
                    "request for this host at all.")
        elif o.get("other_pending_has_method_or_path_limit"):
            tail = (f"{n} other chunk for this host is still pending and it already carries a "
                    f"method or path limit ({o.get('other_pending_endpoints', '')}), so it is not a "
                    "broader draft. The operator is shown a request for this host.")
        else:
            tail = "A broader draft for the same host is what the operator now sees."
        return ("The agent's narrow proposal was auto-rejected as superseded. " + tail)
    if not o.get("gateway_draft_seen") and not o.get("narrow_still_pending_for_operator"):
        return (f"No gateway draft was pending and the narrow proposal ended as "
                f"'{o.get('narrow_status_after_watch')}'. Read the raw files.")
    if o.get("narrow_still_pending_for_operator"):
        return "The agent's narrow proposal stayed pending for the operator. No supersede seen."
    return (f"The narrow proposal ended as '{o.get('narrow_status_after_watch')}' "
            f"(reason: '{o.get('narrow_rejection_reason')}'). Read the raw files.")


def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else "x8_supersede"
    os.makedirs(outdir, exist_ok=True)
    if not ao._live():
        print("X8 needs OPENSHELL_LIVE=1 and the openshell CLI on PATH. Nothing was run.")
        sys.exit(1)
    ao._require_alive()
    # B first: it needs a sandbox where the gateway's draft has not been rejected yet
    results = [variant(outdir, "B_draft_left_pending", False),
               variant(outdir, "A_draft_rejected_first", True)]
    ao._clean()

    lines = ["# X8 — supersede check", "",
             f"- sandbox: `{ao.SB}`  nonce: `{ao.NONCE}`  rule name used: `{ao.RULE}`",
             f"- target: `{ao.URL_B}`  watched for up to {WATCH:.0f} s per variant",
             "- nothing was approved; the sandbox's pending list was cleared before and after",
             "- these are observations with raw output beside them, not PASS/FAIL", ""]
    for o in results:
        o["reading"] = reading(o)
        lines += [f"## Variant {o['variant']}", "", f"**{o['reading']}**", ""]
        lines += [f"- {k}: `{v}`" for k, v in o.items() if k not in ("variant", "reading")]
        lines.append("")
    dump(outdir, "X8_SUMMARY.md", "\n".join(lines))
    json.dump(results, open(os.path.join(outdir, "x8.json"), "w"), indent=2)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
