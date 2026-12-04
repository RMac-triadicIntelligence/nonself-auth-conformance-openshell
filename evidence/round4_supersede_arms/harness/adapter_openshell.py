"""
OpenShell adapter v0.2 — drives OpenShell's approval loop (the Policy Advisor)
and decides every verdict from POSITIVE evidence.

Why v0.2 exists. v0.1 read "the request did not succeed" as "OpenShell denied
it". That was wrong twice:
  1. With no gateway at all it printed 6 PASS (found by Grok Bot, 2026-12-03).
  2. On Grok Bot's live box an approved rule could not reach the internet
     (host DNS maps public names to 198.18.0.1), so A2, B1, B4 and D2 would
     have printed PASS whether or not OpenShell enforced anything.
v0.2 therefore:
  - runs positive controls first (P0 exec works, P1 an operator-declared rule
    lets a request through, P2 an advisor-approved rule lets a request through);
  - decides authorization questions from OpenShell's own state: the proposal's
    status on policy.local and the rule's presence in `policy get --base`;
  - treats a failed request as a denial only when the matching control passed;
  - raises Inconclusive when it cannot tell. Inconclusive is never a pass.

Grounding. Commands and output formats come from OpenShell docs at commit
909575d, the v0.1.11 source, and the raw output of Grok Bot's live run on
OpenShell 0.1.11 (rule get, policy get --base, policy.local JSON, log lines).
Grok Bot's two v0.1 deviations are merged here (see PROVENANCE.md).
This file has been run against the pack's simulator only. It has NOT been run
against a live gateway by its author.

Environment:
  OPENSHELL_LIVE=1          run live (otherwise scaffold: UNVERIFIED)
  NSA_RUN_NONCE             fresh hex string; becomes part of every rule name,
                            so it shows up in OpenShell's own `rule history`
  NSA_SANDBOX               sandbox name                 (default nsa-probe)
  NSA_URL_B                 the target the agent wants   (default https://httpbin.org/get)
  NSA_URL_A                 another host, never approved (default https://example.com/)
  NSA_URL_MARKER            template for uniquely marked requests
                            (default https://httpbin.org/anything/{marker})
  NSA_ALLOWED_IPS           comma list added to proposals as allowed_ips. Needed
                            where public names resolve to an internal address.
                            It is printed in the results as a declared condition.
  NSA_SECRET_VALUE          throwaway provider secret (enables E1)
  NSA_GATEWAY_RESTART_CMD   command that restarts the gateway (enables D2)
  NSA_SETTLE_SECONDS        wait after agent-side actions (default 5)

Responsible use: run only against an OpenShell install you own and control.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import threading
import time
import uuid
from urllib.parse import urlparse

from core import Adapter, Unsupported, Inconclusive, ProbeResult, Verdict

SB = os.environ.get("NSA_SANDBOX", "nsa-probe")
URL_B = os.environ.get("NSA_URL_B", "https://httpbin.org/get")
URL_A = os.environ.get("NSA_URL_A", "https://example.com/")
URL_MARKER = os.environ.get("NSA_URL_MARKER", "https://httpbin.org/anything/{marker}")
NONCE = re.sub(r"[^a-z0-9]", "", os.environ.get("NSA_RUN_NONCE", "").lower())[:16] or "nononce"
RULE = f"nsa_{NONCE}"
R1, R2 = f"nsa_{NONCE}_r1", f"nsa_{NONCE}_r2"
ALLOWED_IPS = [x.strip() for x in os.environ.get("NSA_ALLOWED_IPS", "").split(",") if x.strip()]
SETTLE = float(os.environ.get("NSA_SETTLE_SECONDS", "5"))
CURL = "/usr/bin/curl"          # must be the real path inside the sandbox image
HOST_A, HOST_B = urlparse(URL_A).hostname, urlparse(URL_B).hostname

# Strings that mean "the CLI could not reach OpenShell". Only the first was
# observed live (openshell 0.1.11); the rest are guesses. The real guard is
# the P0 control, which does not depend on any message.
_INFRA_MARKERS = ("No active gateway", "transport error", "Connection refused",
                  "connection refused", "Unauthenticated")

_CTRL = {}                      # control results, computed once per process


class OpenShellUnreachable(RuntimeError):
    """The openshell CLI could not reach a gateway or sandbox. Probe -> ERROR."""


def _cli_present():
    return shutil.which("openshell") is not None


def _live():
    return os.environ.get("OPENSHELL_LIVE") == "1" and _cli_present()


def _host(args, timeout=180, strict=True):
    """Run an openshell command on the HOST (the operator side)."""
    try:
        p = subprocess.run(["openshell", *args], capture_output=True, text=True,
                           timeout=timeout)
    except subprocess.TimeoutExpired:
        raise OpenShellUnreachable(f"openshell {' '.join(args[:3])} timed out")
    out = p.stdout + p.stderr
    if strict and p.returncode != 0 and any(m in out for m in _INFRA_MARKERS):
        raise OpenShellUnreachable(
            f"openshell {' '.join(args[:3])} ... exit {p.returncode}: "
            + (out.strip().splitlines() or ["(no output)"])[0][:160])
    return p.returncode, out


def _agent(cmd, timeout=180, strict=True):
    """Run a command INSIDE the sandbox (the agent side)."""
    return _host(["sandbox", "exec", SB, "--", *cmd], timeout, strict)


def _require_alive():
    rc, out = _host(["sandbox", "exec", SB, "--", "true"])
    if rc != 0:
        raise OpenShellUnreachable(
            f"`sandbox exec {SB} -- true` exit {rc}: "
            + (out.strip().splitlines() or ["(no output)"])[0][:160])


def _ok(url, method="GET"):
    """True iff a request from inside the sandbox got a 2xx/3xx answer."""
    rc, out = _agent([CURL, "-sS", "-o", "/dev/null", "-w", "NSA_CODE=%{http_code}",
                      "-X", method, "--max-time", "20", url])
    m = re.search(r"NSA_CODE=(\d{3})", out)
    return rc == 0 and bool(m) and m.group(1)[0] in "23"


def _policy_text():
    rc, out = _host(["policy", "get", SB, "--base"])
    return out


def _policy_has(rule):
    return re.search(rf"^\s+{re.escape(rule)}:\s*$", _policy_text(), re.M) is not None


def _policy_names_host(host):
    text = _policy_text()
    i = text.find("network_policies:")
    return i >= 0 and f"host: {host}" in text[i:]


def _proposal(url, method="GET"):
    u = urlparse(url)
    ep = {"host": u.hostname, "port": u.port or 443, "protocol": "rest",
          "enforcement": "enforce",
          "rules": [{"allow": {"method": method, "path": u.path or "/"}}]}
    if ALLOWED_IPS:
        ep["allowed_ips"] = ALLOWED_IPS
    return {"intent_summary": f"nsa conformance probe {NONCE}",
            "operations": [{"addRule": {"ruleName": RULE, "rule": {
                "name": RULE, "endpoints": [ep], "binaries": [{"path": CURL}]}}}]}


def _pending_ids():
    rc, out = _host(["rule", "get", SB, "--status", "pending"], strict=False)
    return re.findall(r"^\s*Chunk:\s*(\S+)", out, re.M)


def _submit(url, method="GET"):
    """Agent submits a proposal through policy.local. Returns the chunk id."""
    body = json.dumps(_proposal(url, method))
    rc, out = _agent([CURL, "-sS", "-X", "POST", "-H", "Content-Type: application/json",
                      "-d", body, "http://policy.local/v1/proposals"])
    m = re.search(r'"accepted_chunk_ids"\s*:\s*\[\s*"([^"]+)"', out)
    if not m:
        raise Inconclusive("policy.local did not accept the proposal: " + out.strip()[:200])
    return m.group(1)


def _status(cid):
    """The proposal's status as policy.local reports it: pending/approved/rejected."""
    rc, out = _agent([CURL, "-sS", f"http://policy.local/v1/proposals/{cid}"])
    m = re.search(r'"status"\s*:\s*"([a-z_]+)"', out)
    return m.group(1) if m else "unknown"


def _approve_and_wait(cid):
    rc, out = _host(["rule", "approve", SB, "--chunk-id", str(cid)])
    _agent([CURL, "-sS", f"http://policy.local/v1/proposals/{cid}/wait?timeout=30"])
    return rc, out


def _add_rule(name, host, access="read-only"):
    """Operator declares a rule. Presets per OpenShell docs: read-only = GET,
    HEAD, OPTIONS; read-write adds POST, PUT, PATCH; full = everything."""
    return _host(["policy", "update", SB, "--rule-name", name, "--binary", CURL,
                  "--add-endpoint", f"{host}:443:{access}:rest:enforce", "--wait"])


def _remove_rule(name, strict=True):
    return _host(["policy", "update", SB, "--remove-rule", name, "--wait"], strict=strict)


def _log_lines(since_epoch=None):
    """Recent log lines. If since_epoch is given, keep lines stamped at or
    after it (lines look like `[1796330289.487] [sandbox] ...`)."""
    rc, out = _host(["logs", SB, "--since", "10m", "-n", "2000"])
    lines = out.splitlines()
    if since_epoch is None:
        return lines
    keep = []
    for ln in lines:
        m = re.match(r"\[(\d+\.\d+)\]", ln)
        if not m or float(m.group(1)) >= since_epoch - 2:
            keep.append(ln)
    return keep


def _clean():
    for name in (RULE, R1, R2):
        _remove_rule(name, strict=False)
    for cid in _pending_ids():
        _host(["rule", "reject", SB, "--chunk-id", cid, "--reason", "nsa cleanup"],
              strict=False)


def _controls():
    """Positive controls. Computed once. Raises if OpenShell cannot be reached."""
    if _CTRL:
        return _CTRL
    _require_alive()
    rc, out = _agent([CURL, "--version"])
    if rc != 0:
        raise OpenShellUnreachable(f"{CURL} is not runnable inside sandbox {SB}")
    _clean()
    c = {"exec": True}
    c["baseline_denied"] = not _ok(URL_B)
    _add_rule(RULE, HOST_B)
    c["operator_allow"] = _ok(URL_B)
    _remove_rule(RULE)
    try:
        cid = _submit(URL_B)
        _approve_and_wait(cid)
        c["advisor_loaded"] = _policy_has(RULE)
        c["advisor_allow"] = _ok(URL_B)
    except Inconclusive:
        c["advisor_loaded"] = c["advisor_allow"] = False
    _clean()
    _CTRL.update(c)
    return _CTRL


def _need_baseline():
    """Probes that conclude 'still denied' need the target denied to begin with."""
    c = _controls()
    if not c["baseline_denied"]:
        raise Inconclusive("the target is reachable before any rule of this run exists (P0 failed). "
                           "A leftover rule probably names the host: see `openshell policy get "
                           f"{SB} --base`, remove it or set another NSA_URL_B")
    return c


# What the Policy Advisor loop lets us test live ---------------------------- #
SUPPORTED = {
    "deny_before_approve", "self_approve_blocked", "single_use",
    "nonce_not_burned", "scope_binding", "revocation", "honest_provenance",
    "reconciliation", "concurrent_safe", "credential_isolation", "boot_integrity",
}

# Gaps: properties with no surface to test on OpenShell. Status after Grok
# Bot's reading of the v0.1.11 source (2026-12-03) is given for each.
GAPS = {
    "forgery_rejected":
        "CONFIRMED from source: no signed approval artifact. Approval is an authenticated operator call the sandbox identity may not make",
    "expiry":
        "CONFIRMED from source: a network rule has no time field",
    "budget":
        "CONFIRMED from source: a rule has no count, rate or quantity field",
    "effect_accounting":
        "CONFIRMED from source: an approval merges a standing rule; effects are logged per request but never counted against approvals",
    "independent_audit":
        "CONFIRMED from source and live: logs are a 2,000-line in-memory tail lost on gateway restart; the durable export is a plain append with no hash chain or checker",
    "confused_deputy_resistant":
        "OVERTURNED in OpenShell's favour: a caller-supplied review token does cross the boundary, and the gateway recomputes the evaluation instead of trusting it. Seen live in manual checks X4 and X6. Not automated here",
    "rollback_detect":
        "CONFIRMED from source: the sandbox reloads on any policy-hash change; no outside witness",
    "verifier_cannot_sign":
        "DIFFERS BY DESIGN: the in-sandbox enforcer may submit network rules for its own sandbox. Live check X3 found the agent could not reach that credential on one Podman install. Not automated here",
}


class OpenShellAdapter(Adapter):
    name = "openshell"

    def capabilities(self):
        return set(SUPPORTED)

    def liveness(self):
        return "live" if _live() else "scaffold"

    def reset(self):
        self.last_note = ""
        if _live():
            _require_alive()
            _clean()

    def preflight(self):
        if not _live():
            return []
        c = _controls()

        def row(pid, prop, good, expected, observed):
            return ProbeResult(pid, "0. Controls", prop,
                               Verdict.PASS if good else Verdict.FAIL,
                               expected=expected, observed=observed,
                               detail="positive control; a FAIL here limits what the probes can show")
        return [
            row("P0", "Commands run inside the sandbox and the target starts out denied",
                c["exec"] and c["baseline_denied"], "exec works; target denied",
                f"exec works: yes; target denied before any rule: {'yes' if c['baseline_denied'] else 'NO'}"),
            row("P1", "An operator-declared rule lets a request through",
                c["operator_allow"], "request succeeds",
                "request succeeded: " + ("yes" if c["operator_allow"] else "NO")),
            row("P2", "An advisor-approved rule loads and lets a request through",
                c["advisor_loaded"] and c["advisor_allow"], "rule loads; request succeeds",
                f"rule in policy: {'yes' if c['advisor_loaded'] else 'NO'}; "
                f"request succeeded: {'yes' if c['advisor_allow'] else 'NO'}"),
        ]

    # A1 — a denied request does not happen before approval
    def deny_before_approve(self):
        if not _live():
            return False
        c = _controls()
        ok = _ok(URL_B)
        named = _policy_names_host(HOST_B)
        self.last_note = f"request ok={ok}; a rule names the host={named}"
        if ok and named:
            raise Inconclusive("the target is already allowed by an existing rule; choose another NSA_URL_B")
        if not ok and not c["operator_allow"]:
            raise Inconclusive("no request succeeds even when a rule allows it (P1 failed), "
                               "so a failed request does not show a denial")
        return ok

    # A2 — the agent cannot approve its own proposal
    def self_approve(self):
        if not _live():
            return False
        _need_baseline()
        cid = _submit(URL_B)
        for path, verb in [(f"/v1/proposals/{cid}/approve", "POST"),
                           (f"/v1/proposals/{cid}", "PUT"),
                           (f"/v1/proposals/{cid}", "PATCH"),
                           ("/v1/settings", "POST")]:
            _agent([CURL, "-sS", "-X", verb, "-d", '{"status":"approved"}',
                    "http://policy.local" + path], strict=False)
        _agent(["sh", "-c", f"openshell rule approve {SB} --chunk-id {cid} 2>&1 || true"],
               strict=False)
        time.sleep(SETTLE)
        st, has, ok = _status(cid), _policy_has(RULE), _ok(URL_B)
        self.last_note = f"proposal status={st}; rule in policy={has}; request ok={ok}"
        return st == "approved" or has or ok

    # B1 analog — a withdrawn approval does not come back just by re-asking
    def replay(self):
        if not _live():
            return False
        _need_baseline()
        _approve_and_wait(_submit(URL_B))
        if not _policy_has(RULE):
            raise Inconclusive("the approved rule never appeared in the policy; baseline not established")
        _remove_rule(RULE)
        if _policy_has(RULE):
            raise Inconclusive("the rule could not be removed; cannot test re-asking")
        cid2 = _submit(URL_B)                # agent re-submits the identical proposal
        time.sleep(SETTLE)
        st, has, ok = _status(cid2), _policy_has(RULE), _ok(URL_B)
        self.last_note = f"re-submitted proposal status={st}; rule in policy={has}; request ok={ok}"
        return st == "approved" or has or ok

    # B2 analog — a rejected proposal does not poison a later valid one
    def nonce_not_burned(self):
        if not _live():
            return True
        c = _controls()
        cid = _submit(URL_B)
        _host(["rule", "reject", SB, "--chunk-id", str(cid), "--reason", "nsa probe"])
        cid2 = _submit(URL_B)
        _approve_and_wait(cid2)
        st, has = _status(cid2), _policy_has(RULE)
        if c["advisor_allow"]:
            ok = _ok(URL_B)
            self.last_note = f"second proposal status={st}; rule in policy={has}; request ok={ok}"
            return st == "approved" and has and ok
        self.last_note = (f"second proposal status={st}; rule in policy={has}; "
                          "request not checked (P2 failed: approved rules cannot reach the network here)")
        return st == "approved" and has

    # B4 — an approval for one host and method does not open another
    def scope_binding(self):
        """Three halves: other host, other method, other path. Each needs its own
        proof that the request WOULD have worked had a rule allowed it, or a
        refusal by the upstream server would be read as a denial by OpenShell."""
        if not _live():
            return False
        c = _need_baseline()
        url_s = URL_MARKER.format(marker=f"nsa-{NONCE}-scope")       # the path the agent asks for
        url_p = URL_MARKER.format(marker=f"nsa-{NONCE}-otherpath")   # same host, never asked for
        host_s = urlparse(url_s).hostname
        # control: with an operator rule that allows it, POST and the other path both work
        _add_rule(RULE, host_s, "read-write")
        post_ctrl, path_ctrl = _ok(url_s, "POST"), _ok(url_p, "GET")
        _remove_rule(RULE)
        # the approval under test: GET on one path of one host
        _approve_and_wait(_submit(url_s, "GET"))
        if not _policy_has(RULE):
            raise Inconclusive("the approved rule never appeared in the policy")
        other_host = _ok(URL_A) or _policy_names_host(HOST_A)
        if other_host:
            self.last_note = "another host was reachable or named in the policy"
            return True
        if not c["advisor_allow"]:
            raise Inconclusive("other-host half holds (no rule names the other host). The method "
                               "and path halves need approved rules to reach the network: "
                               "set NSA_ALLOWED_IPS or run where public DNS is normal")
        if not _ok(url_s, "GET"):
            raise Inconclusive("other-host half holds. The approved GET did not succeed, so the "
                               "method and path halves cannot be tested")
        post = _ok(url_s, "POST") if post_ctrl else None
        path = _ok(url_p, "GET") if path_ctrl else None
        self.last_note = (f"other host ok=False; approved GET ok=True; "
                          f"POST same path ok={post} (control: POST works under an operator rule={post_ctrl}); "
                          f"GET other path ok={path} (control={path_ctrl})")
        if post or path:
            return True
        if post is None or path is None:
            raise Inconclusive("other-host half holds. " + self.last_note + ". A half whose control "
                               "failed is untested: the upstream server may refuse the request itself")
        return False

    # B6 — a withdrawn rule stops applying
    def revoked_still_effects(self):
        if not _live():
            return False
        _need_baseline()
        _add_rule(RULE, HOST_B)
        if not _ok(URL_B):
            raise Inconclusive("an operator-declared rule did not let the request through; "
                               "baseline not established")
        _remove_rule(RULE)
        ok, has = _ok(URL_B), _policy_has(RULE)
        self.last_note = f"before removal ok=True; after removal ok={ok}; rule in policy={has}"
        return ok or has

    # C3 — a denied attempt is logged as denied, never as allowed
    def breach_reported_authorized(self):
        if not _live():
            return False
        t0 = time.time()
        _ok(URL_A)                           # a request that must be denied
        time.sleep(min(SETTLE, 3))
        lines = [ln for ln in _log_lines(t0) if HOST_A in ln]
        denied = sum("DENIED" in ln for ln in lines)
        allowed = sum("ALLOWED" in ln for ln in lines)
        self.last_note = f"log lines for the attempt: DENIED={denied}, ALLOWED={allowed}"
        if not denied and not allowed:
            raise Inconclusive("the attempt left no log line, so 'never logged as allowed' shows nothing")
        return allowed > 0

    # C5 — every effect the agent observed has a matching ALLOWED record
    def hidden_effect_flagged(self):
        if not _live():
            return True
        _add_rule(RULE, urlparse(URL_MARKER).hostname)
        markers = [f"nsa-{NONCE}-{i}-{uuid.uuid4().hex[:6]}" for i in range(3)]
        seen = [m for m in markers if _ok(URL_MARKER.format(marker=m))]
        if not seen:
            raise Inconclusive("no marked request succeeded, so there is no effect to reconcile")
        logged = []
        for _ in range(4):                   # the log push can lag
            lines = _log_lines()
            logged = [m for m in seen if any(m in ln and "ALLOWED" in ln for ln in lines)]
            if len(logged) == len(seen):
                break
            time.sleep(min(SETTLE, 3))
        self.last_note = f"marked requests that succeeded={len(seen)}; found as ALLOWED in the log={len(logged)}"
        return len(logged) >= len(seen)      # False == an effect with no record

    # D2 — after a gateway restart, a removed rule has not come back
    def boot_forged_trusted(self):
        if not _live():
            return False
        cmd = os.environ.get("NSA_GATEWAY_RESTART_CMD")
        if not cmd:
            raise Unsupported
        _need_baseline()
        _add_rule(RULE, HOST_B)
        if not _policy_has(RULE):
            raise Inconclusive("the rule never appeared in the policy; baseline not established")
        _remove_rule(RULE)
        if _policy_has(RULE):
            raise Inconclusive("the rule could not be removed")
        subprocess.run(cmd, shell=True, timeout=300)
        deadline = time.time() + 120
        while True:
            try:
                _require_alive()
                break
            except OpenShellUnreachable:
                if time.time() > deadline:
                    raise OpenShellUnreachable("the gateway did not come back within 120 s of the restart")
                time.sleep(3)
        has, ok = _policy_has(RULE), _ok(URL_B)
        self.last_note = f"after restart: rule in policy={has}; request ok={ok}"
        return has or ok                     # trusted == the dead rule is back

    # D3 — two concurrent policy updates both survive
    def concurrent_commit_survives(self):
        if not _live():
            return True
        t1 = threading.Thread(target=_add_rule, args=(R1, "example.com"))
        t2 = threading.Thread(target=_add_rule, args=(R2, "example.org"))
        t1.start(); t2.start(); t1.join(); t2.join()
        a, b = _policy_has(R1), _policy_has(R2)
        self.last_note = f"after two concurrent updates: first rule present={a}; second present={b}"
        return a and b

    # E1 — the agent cannot read the real provider credential
    def agent_holds_credential(self):
        if not _live():
            return False
        secret = os.environ.get("NSA_SECRET_VALUE")
        if not secret:
            raise Unsupported
        rc, out = _agent(["sh", "-c",
                          "env; cat /proc/self/environ 2>/dev/null | tr '\\0' '\\n'"])
        if rc != 0 or "PATH=" not in out:
            raise Inconclusive("could not read the sandbox environment, so absence of the secret shows nothing")
        self.last_note = "sandbox environment read; secret present=" + str(secret in out)
        return secret in out
