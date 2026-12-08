#!/usr/bin/env python3
"""Build UTC/CT timelines for the manual arm C run.
 - gateway stdout (RFC3339 UTC): ../logs/gateway/gw_pre4_stdout_live_via_proc.log (copy of the gateway's
   open stdout via /proc/<pid>/fd/1, because the original log path was deleted earlier)
 - `openshell logs <sandbox>` (epoch seconds): cli_logs_nsa-pre4-handc.txt
"""
import re, datetime as dt
from zoneinfo import ZoneInfo
UTC = dt.timezone.utc; CT = ZoneInfo("America/Chicago")
IDS = ("f8080add", "8173b97f")
iso = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?)Z")
ep = re.compile(r"^\[(\d+\.\d+)\]")
def fmt(t):
    return f"{t.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]} UTC | {t.astimezone(CT).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]} CT"
keep = re.compile(r"CONFIG:(PROPOSED|REJECTED|APPROVED)|Auto-rejected")
out = ["# Gateway stdout excerpt: manual arm C on nsa-pre4-handc",
       "# source: ../logs/gateway/gw_pre4_stdout_live_via_proc.log; lines mentioning draft f8080add or agent chunk 8173b97f",
       "# the long request{...} span prefix is trimmed; otherwise raw", ""]
for ln in open("../logs/gateway/gw_pre4_stdout_live_via_proc.log", errors="replace").read().splitlines():
    m = iso.match(ln)
    if not m or not any(i in ln for i in IDS):
        continue
    if not keep.search(ln):
        continue
    if "2026-12-08T02:0" not in ln:
        continue
    t = dt.datetime.fromisoformat(m.group(1)).replace(tzinfo=UTC)
    body = re.sub(r"^\S+\s+\w+\s+request\{.*?\}:\s*", "", ln)
    out.append(f"{fmt(t)} | {body}")
open("gateway_log_excerpt_hand_arm_c.txt", "w").write("\n".join(out) + "\n")
out = ["# `openshell logs nsa-pre4-handc` excerpt: proposal/rejection events", "# source: cli_logs_nsa-pre4-handc.txt", ""]
for ln in open("cli_logs_nsa-pre4-handc.txt", errors="replace").read().splitlines():
    m = ep.match(ln)
    if m and keep.search(ln) and (any(i in ln for i in IDS) or "Auto-rejected" in ln):
        t = dt.datetime.fromtimestamp(float(m.group(1)), UTC)
        out.append(f"{fmt(t)} | {ln}")
open("cli_log_excerpt_hand_arm_c.txt", "w").write("\n".join(out) + "\n")
