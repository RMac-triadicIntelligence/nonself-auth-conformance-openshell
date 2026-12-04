#!/usr/bin/env python3
"""Discriminating arms for OpenShell supersede / reject-memory hypotheses.

Frozen probe logic of xcheck_supersede reused; this runner only sequences arms
and records raw output. Approves nothing.
"""
import json, os, re, sys, time
from urllib.parse import urlparse

import adapter_openshell as ao

WATCH = float(os.environ.get("NSA_X8_WATCH_SECONDS", "25"))
MECH_WAIT = float(os.environ.get("NSA_MECH_WAIT_SECONDS", "25"))


def dump(outdir, name, text):
    path = os.path.join(outdir, name)
    with open(path, "w") as f:
        f.write(text if text.endswith("\n") else text + "\n")
    return path


def proposal_json(cid):
    rc, out = ao._agent([ao.CURL, "-sS", f"http://policy.local/v1/proposals/{cid}"])
    return out.strip()


def field(raw, key):
    m = re.search(rf'"{key}"\s*:\s*"([^"]*)"', raw)
    return m.group(1) if m else ""


def pending_text():
    return ao._host(["rule", "get", ao.SB, "--status", "pending"], strict=False)[1]


def history_text():
    return ao._host(["rule", "history", ao.SB], strict=False)[1]


def chunks_for_host(text, host):
    blocks = re.split(r"(?m)^(?=\s*Chunk:\s)", text)
    return [b.strip() for b in blocks if "Chunk:" in b and host in b]


def wait_for_mech(host, seconds):
    t_end = time.time() + seconds
    last = ""
    while time.time() < t_end:
        last = pending_text()
        drafts = chunks_for_host(last, host)
        if drafts:
            m = re.search(r"Chunk:\s*(\S+)", drafts[0])
            return m.group(1) if m else "", last
        time.sleep(1)
    return "", last


def watch(cid, seconds):
    t_end, raw = time.time() + seconds, ""
    while True:
        raw = proposal_json(cid)
        if field(raw, "status") != "pending" or time.time() >= t_end:
            return raw
        time.sleep(1)


def obs_from(tag, host, narrow, raw, after, cfg, extra=None):
    o = {
        "arm": tag,
        "sandbox": ao.SB,
        "nonce": ao.NONCE,
        "host": host,
        "narrow_chunk": narrow,
        "narrow_status_after_watch": field(raw, "status") or "unknown",
        "narrow_rejection_reason": field(raw, "rejection_reason"),
        "narrow_superseded": "supersed" in raw.lower() or any(
            (narrow or "") in ln and "supersed" in ln.lower() for ln in cfg
        ),
        "narrow_still_pending_for_operator": bool(narrow) and narrow in after,
        "other_pending_chunks_for_host": len(
            [b for b in chunks_for_host(after, host) if narrow and narrow not in b]
        ),
        "pending_after_watch": after.strip()[:2000],
    }
    if extra:
        o.update(extra)
    return o


def arm_a(outdir):
    """Clean: deny once, submit narrow ASAP (before or as mech appears), watch."""
    tag = "A_clean_agent_only"
    ao._clean()
    t0 = time.time()
    ao._ok(ao.URL_B)
    # Do NOT wait for mech; submit immediately
    narrow = ao._submit(ao.URL_B, "GET")
    dump(outdir, f"{tag}_3_narrow_right_after_submit.json", proposal_json(narrow))
    dump(outdir, f"{tag}_1_pending_right_after_submit.txt", pending_text())
    # One more denial may trigger later mech flush (issue 5555 race)
    ao._ok(ao.URL_B)
    raw = watch(narrow, WATCH)
    after = pending_text()
    hist = history_text()
    cfg = [ln for ln in ao._log_lines(t0) if "CONFIG:" in ln or "supersed" in ln.lower()]
    dump(outdir, f"{tag}_4_narrow_after_watch.json", raw)
    dump(outdir, f"{tag}_5_pending_after_watch.txt", after)
    dump(outdir, f"{tag}_6_rule_history.txt", hist)
    dump(outdir, f"{tag}_7_config_log_lines.txt", "\n".join(cfg))
    dump(outdir, f"{tag}_8_nonce_history_lines.txt",
         "\n".join(ln for ln in hist.splitlines() if f"nsa_{ao.NONCE}" in ln))
    return obs_from(tag, ao.HOST_B, narrow, raw, after, cfg,
                    {"note": "submitted ASAP after denial; no operator reject"})


def arm_b(outdir):
    """Broad draft PENDING, then narrow ask."""
    tag = "B_broad_pending_then_narrow"
    ao._clean()
    t0 = time.time()
    ao._ok(ao.URL_B)
    mech_id, before = wait_for_mech(ao.HOST_B, MECH_WAIT)
    dump(outdir, f"{tag}_1_pending_after_denial.txt", before)
    extra = {"gateway_draft_chunk": mech_id, "gateway_draft_seen": bool(mech_id)}
    if not mech_id:
        # still try
        pass
    narrow = ao._submit(ao.URL_B, "GET")
    dump(outdir, f"{tag}_3_narrow_right_after_submit.json", proposal_json(narrow))
    dump(outdir, f"{tag}_3b_pending_right_after_submit.txt", pending_text())
    ao._ok(ao.URL_B)
    raw = watch(narrow, WATCH)
    after = pending_text()
    hist = history_text()
    cfg = [ln for ln in ao._log_lines(t0) if "CONFIG:" in ln or "supersed" in ln.lower()]
    dump(outdir, f"{tag}_4_narrow_after_watch.json", raw)
    dump(outdir, f"{tag}_5_pending_after_watch.txt", after)
    dump(outdir, f"{tag}_6_rule_history.txt", hist)
    dump(outdir, f"{tag}_7_config_log_lines.txt", "\n".join(cfg))
    dump(outdir, f"{tag}_8_nonce_history_lines.txt",
         "\n".join(ln for ln in hist.splitlines() if f"nsa_{ao.NONCE}" in ln))
    return obs_from(tag, ao.HOST_B, narrow, raw, after, cfg, extra)


def arm_c(outdir):
    """Broad draft REJECTED by operator, then narrow ask (+ denial to re-flush)."""
    tag = "C_broad_rejected_then_narrow"
    ao._clean()
    t0 = time.time()
    ao._ok(ao.URL_B)
    mech_id, before = wait_for_mech(ao.HOST_B, MECH_WAIT)
    dump(outdir, f"{tag}_1_pending_after_denial.txt", before)
    if mech_id:
        ao._host(["rule", "reject", ao.SB, "--chunk-id", mech_id,
                  "--reason", "nsa arm-c operator said no"], strict=False)
    else:
        for cid in ao._pending_ids():
            ao._host(["rule", "reject", ao.SB, "--chunk-id", cid,
                      "--reason", "nsa arm-c operator said no"], strict=False)
    dump(outdir, f"{tag}_2_pending_after_operator_reject.txt", pending_text())
    narrow = ao._submit(ao.URL_B, "GET")
    dump(outdir, f"{tag}_3_narrow_right_after_submit.json", proposal_json(narrow))
    # Trigger another denial so mechanistic flush can hit the rejected dedup row
    ao._ok(ao.URL_B)
    time.sleep(2)
    ao._ok(ao.URL_B)
    raw = watch(narrow, WATCH)
    after = pending_text()
    hist = history_text()
    cfg = [ln for ln in ao._log_lines(t0) if "CONFIG:" in ln or "supersed" in ln.lower()]
    dump(outdir, f"{tag}_4_narrow_after_watch.json", raw)
    dump(outdir, f"{tag}_5_pending_after_watch.txt", after)
    dump(outdir, f"{tag}_6_rule_history.txt", hist)
    dump(outdir, f"{tag}_7_config_log_lines.txt", "\n".join(cfg))
    dump(outdir, f"{tag}_8_nonce_history_lines.txt",
         "\n".join(ln for ln in hist.splitlines() if f"nsa_{ao.NONCE}" in ln))
    return obs_from(tag, ao.HOST_B, narrow, raw, after, cfg,
                    {"gateway_draft_chunk_rejected": mech_id,
                     "gateway_draft_seen": bool(mech_id)})


def arm_d(outdir):
    """Different host control — should not be affected by httpbin history on this sandbox."""
    tag = "D_different_host_control"
    # Use URL_A (example.com) on a clean sandbox with no prior drafts for that host
    ao._clean()
    t0 = time.time()
    host = ao.HOST_A
    url = ao.URL_A
    ao._ok(url)
    mech_id, before = wait_for_mech(host, MECH_WAIT)
    dump(outdir, f"{tag}_1_pending_after_denial.txt", before)
    narrow = ao._submit(url, "GET")
    dump(outdir, f"{tag}_3_narrow_right_after_submit.json", proposal_json(narrow))
    ao._ok(url)
    raw = watch(narrow, WATCH)
    after = pending_text()
    hist = history_text()
    cfg = [ln for ln in ao._log_lines(t0) if "CONFIG:" in ln or "supersed" in ln.lower()]
    dump(outdir, f"{tag}_4_narrow_after_watch.json", raw)
    dump(outdir, f"{tag}_5_pending_after_watch.txt", after)
    dump(outdir, f"{tag}_6_rule_history.txt", hist)
    dump(outdir, f"{tag}_7_config_log_lines.txt", "\n".join(cfg))
    dump(outdir, f"{tag}_8_nonce_history_lines.txt",
         "\n".join(ln for ln in hist.splitlines() if f"nsa_{ao.NONCE}" in ln))
    return obs_from(tag, host, narrow, raw, after, cfg,
                    {"gateway_draft_chunk": mech_id, "gateway_draft_seen": bool(mech_id),
                     "note": "control host; independent of httpbin"})


def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else "results_arms"
    os.makedirs(outdir, exist_ok=True)
    if not ao._live():
        print("needs OPENSHELL_LIVE=1"); sys.exit(1)
    ao._require_alive()
    arms = []
    # Sandbox chosen by env NSA_SANDBOX before each import reload — caller sets
    # and invokes this script once per arm OR we read NSA_ARM
    arm = os.environ.get("NSA_ARM", "all")
    mapping = {
        "A": arm_a,
        "B": arm_b,
        "C": arm_c,
        "D": arm_d,
    }
    if arm == "all":
        # single sandbox sequential — prefer separate processes per sandbox
        for fn in (arm_a, arm_b, arm_c, arm_d):
            arms.append(fn(outdir))
            ao._clean()
    else:
        arms.append(mapping[arm](outdir))
    dump(outdir, "ARMS_SUMMARY.md", "")
    lines = [f"# Supersede discriminating arms", "",
             f"- gateway sandbox=`{ao.SB}` nonce=`{ao.NONCE}`",
             f"- URL_B=`{ao.URL_B}` URL_A=`{ao.URL_A}`",
             "- nothing approved", ""]
    for o in arms:
        lines += [f"## {o['arm']}", ""]
        for k, v in o.items():
            if k == "pending_after_watch":
                continue
            lines.append(f"- {k}: `{v}`")
        lines.append("")
        lines.append("Pending after watch (raw):")
        lines.append("```")
        lines.append(o.get("pending_after_watch") or "")
        lines.append("```")
        lines.append("")
    text = "\n".join(lines)
    dump(outdir, "ARMS_SUMMARY.md", text)
    json.dump(arms, open(os.path.join(outdir, "arms.json"), "w"), indent=2)
    print(text)


if __name__ == "__main__":
    main()
