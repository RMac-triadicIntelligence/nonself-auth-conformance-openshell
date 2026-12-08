#!/usr/bin/env python3
"""UTC/CT timeline from `openshell logs <sandbox>` (epoch-second timestamps, sandbox + gateway sources)."""
import re, glob, os, datetime as dt
from zoneinfo import ZoneInfo
UTC = dt.timezone.utc; CT = ZoneInfo("America/Chicago")
ep = re.compile(r"^\[(\d+\.\d+)\]")
for src in sorted(glob.glob("logs/cli_logs/*_logs_all.txt")):
    sb = os.path.basename(src).replace("_logs_all.txt", "")
    out = [f"# `openshell logs {sb}` timeline: proposal / rejection / approval events",
           f"# source: {src}", "# columns: UTC | CT | raw line", ""]
    for ln in open(src, errors="replace").read().splitlines():
        m = ep.match(ln)
        if not m or not re.search(r"CONFIG:(PROPOSED|REJECTED|APPROVED)|Auto-rejected", ln):
            continue
        if "CONFIG:MERGED" in ln:
            continue
        t = dt.datetime.fromtimestamp(float(m.group(1)), UTC)
        out.append(f"{t.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]} UTC | {t.astimezone(CT).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]} CT | {ln}")
    open(f"logs/cli_logs/timeline_{sb}.txt", "w").write("\n".join(out) + "\n")
    print(sb, len(out) - 4)
