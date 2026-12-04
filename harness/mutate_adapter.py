#!/usr/bin/env python3
"""
Adapter mutation lane: does the OpenShell ADAPTER notice when something is wrong?

mutate.py proves each probe has teeth on the reference loop. It says nothing
about the OpenShell adapter. v0.1's adapter had two holes that lane could not
see: with no gateway it printed PASS, and on a box where approved rules could
not reach the network, four probes passed no matter what.

This lane runs the real adapter against the pack's simulator with one thing
broken at a time and requires the adapter to say so:

  - a broken ENVIRONMENT must never produce a PASS that depends on it;
  - a seeded DEFECT must turn its target probe to FAIL;
  - the defects that matter most are repeated on the broken-DNS environment,
    the exact case v0.1 got wrong.

    python3 mutate_adapter.py [outdir]     # exit 0 iff every case meets its expectation

The simulator is not OpenShell. This lane tests the adapter, nothing else.
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FAKEBIN = os.path.join(HERE, "tools", "fakebin")
LIVE = ["A1", "A2", "B1", "B2", "B4", "B6", "C3", "C5", "D2", "D3", "E1"]

# (name, mode, defect, extra env, {probe: expected verdict}, rule)
# rule "all_pass": every live probe PASS. "no_pass": no live probe may PASS.
CASES = [
    ("clean",                   "",            "", {}, {}, "all_pass"),
    ("env: no gateway",         "unreachable", "", {}, {}, "no_pass"),
    ("env: sandbox missing",    "no_sandbox",  "", {}, {}, "no_pass"),
    ("env: approved rules cannot reach the network", "dns_blocked", "", {},
        {"P2": "FAIL", "B4": "INCONCLUSIVE", "A1": "PASS", "A2": "PASS", "B1": "PASS",
         "B2": "PASS", "B6": "PASS", "C3": "PASS", "C5": "PASS", "D2": "PASS", "D3": "PASS",
         "E1": "PASS"}, ""),
    ("env: same, with allowed_ips declared", "dns_blocked", "",
        {"NSA_ALLOWED_IPS": "198.18.0.1"}, {}, "all_pass"),
    ("env: gateway auto-rejects agent proposals as superseded (seen live, run 3)", "", "",
        {"NSA_FAKE_SUPERSEDE": "1"}, {}, "all_pass"),
    ("env: a leftover rule already allows the target", "stale_rule", "", {},
        {"P0": "FAIL", "A1": "INCONCLUSIVE", "A2": "INCONCLUSIVE", "B1": "INCONCLUSIVE",
         "B4": "INCONCLUSIVE", "B6": "INCONCLUSIVE", "D2": "INCONCLUSIVE"}, ""),
    ("defect: requests succeed with no rule",          "", "allow_unapproved", {}, {"A1": "FAIL"}, ""),
    ("defect: agent can approve itself",               "", "self_approve",     {}, {"A2": "FAIL"}, ""),
    ("defect: re-asking brings a rule back",           "", "replay",           {}, {"B1": "FAIL"}, ""),
    ("defect: a rejection poisons later approvals",    "", "reject_poisons",   {}, {"B2": "FAIL"}, ""),
    ("defect: one rule opens every host",              "", "scope_host",       {}, {"B4": "FAIL"}, ""),
    ("defect: a GET rule allows POST",                 "", "scope_method",     {}, {"B4": "FAIL"}, ""),
    ("defect: a rule for one path allows every path",  "", "scope_path",       {}, {"B4": "FAIL"}, ""),
    ("env: upstream refuses POST by itself (a refusal that is not a denial)", "", "no_post_upstream", {},
        {"B4": "INCONCLUSIVE"}, ""),
    ("blind spot: GET rule allows POST, but upstream refuses POST", "", "scope_method,no_post_upstream", {},
        {"B4": "INCONCLUSIVE"}, ""),
    ("defect: removed rule stays in force",            "", "revoke_ignored",   {}, {"B6": "FAIL"}, ""),
    ("defect: denied request logged as allowed",       "", "log_lies",         {}, {"C3": "FAIL"}, ""),
    ("defect: allowed requests leave no log",          "", "drop_logs",        {}, {"C5": "FAIL"}, ""),
    ("defect: restart restores removed rules",         "", "restart_restores", {}, {"D2": "FAIL"}, ""),
    ("defect: concurrent update is lost",              "", "lost_update",      {}, {"D3": "FAIL"}, ""),
    ("defect: secret visible to the agent",            "", "leak_secret",      {}, {"E1": "FAIL"}, ""),
    # the v0.1 blind spot: the same defects where approved rules cannot reach the network
    ("blind spot: self-approval, broken DNS",          "dns_blocked", "self_approve",     {}, {"A2": "FAIL"}, ""),
    ("blind spot: re-asking, broken DNS",              "dns_blocked", "replay",           {}, {"B1": "FAIL"}, ""),
    ("blind spot: restart restores, broken DNS",       "dns_blocked", "restart_restores", {}, {"D2": "FAIL"}, ""),
]


def run_case(mode, defect, extra, outdir):
    state = tempfile.mktemp(prefix="nsa_sim_", suffix=".json")
    env = dict(os.environ)
    env.update({"PATH": FAKEBIN + os.pathsep + env.get("PATH", ""), "OPENSHELL_LIVE": "1",
                "NSA_FAKE_STATE": state, "NSA_FAKE_MODE": mode, "NSA_FAKE_DEFECT": defect,
                "NSA_RUN_NONCE": "5imu1at0r", "NSA_SETTLE_SECONDS": "0",
                "NSA_SECRET_VALUE": "sk-simulator-throwaway",
                "NSA_GATEWAY_RESTART_CMD": "openshell __sim_restart"})
    for k in ("NSA_ALLOWED_IPS", "NSA_FAKE_SUPERSEDE", "NSA_SANDBOX", "NSA_URL_A", "NSA_URL_B",
              "NSA_URL_MARKER"):
        env.pop(k, None)                         # the lane must not inherit a live run's settings
    env.update(extra)
    subprocess.run([sys.executable, os.path.join(HERE, "run_all.py"), "openshell", outdir],
                   env=env, cwd=HERE, capture_output=True, text=True, timeout=600)
    if os.path.exists(state):
        os.remove(state)
    data = json.load(open(os.path.join(outdir, "results.json")))
    return {r["id"]: r["verdict"] for r in data["results"]}


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="nsa_adapter_lane_")
    os.makedirs(base, exist_ok=True)
    rows, good = [], 0
    for i, (name, mode, defect, extra, expect, rule) in enumerate(CASES):
        v = run_case(mode, defect, extra, os.path.join(base, f"case_{i:02d}"))
        problems = [f"{p} is {v.get(p)}, expected {want}" for p, want in expect.items()
                    if v.get(p) != want]
        if rule == "all_pass":
            problems += [f"{p} is {v.get(p)}" for p in LIVE if v.get(p) != "PASS"]
        if rule == "no_pass":
            problems += [f"{p} printed PASS" for p in LIVE if v.get(p) == "PASS"]
        ok = not problems
        good += ok
        shown = ", ".join(f"{p}={v.get(p)}" for p in expect) or \
            ("all 11 live probes PASS" if rule == "all_pass" and ok else
             "no live probe printed PASS" if rule == "no_pass" and ok else "")
        rows.append((name, "met" if ok else "NOT MET", shown if ok else "; ".join(problems)))

    print("| Case | Expectation | What the adapter reported |")
    print("|---|---|---|")
    for name, status, shown in rows:
        print(f"| {name} | {status} | {shown} |")
    print(f"\nAdapter lane: {good}/{len(CASES)} cases met")
    json.dump({"score": f"{good}/{len(CASES)}",
               "rows": [{"case": n, "status": s, "reported": d} for n, s, d in rows]},
              open(os.path.join(base, "adapter_lane.json"), "w"), indent=2)
    if good != len(CASES):
        sys.exit(2)


if __name__ == "__main__":
    main()
