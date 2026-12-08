#!/usr/bin/env python3
"""Build a UTC/CT timeline of proposal/supersede events per sandbox from the gateway stdout log.
Reads logs/gateway/gw_pre4_stdout.log; writes logs/gateway/timeline_<sandbox>.txt"""
import re, sys, os, datetime as dt
from zoneinfo import ZoneInfo
UTC = dt.timezone.utc; CT = ZoneInfo("America/Chicago")
src = "logs/gateway/gw_pre4_stdout.log"
sandboxes = {
 "nsa-pre4-a": ["74ed6303", "c1cd68ab"],
 "nsa-pre4-b": ["221c0044", "19ec5777"],
 "nsa-pre4-c": ["9d2cfb02", "5d3a182c"],
 "nsa-pre4-d": ["616750c6", "2eaaab87"],
 "nsa-pre4-x8": ["97463c2d", "824eac25", "2570c74a"],
 "nsa-pre4-approve": ["d25b482e", "4c4fd6b0"],
}
iso = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?)Z")
lines = open(src, errors="replace").read().splitlines()
os.makedirs("logs/gateway", exist_ok=True)
for sb, ids in sandboxes.items():
    out = [f"# Gateway stdout timeline for sandbox {sb}",
           f"# source: {src} (gateway stdout, RFC3339 UTC timestamps)",
           "# columns: UTC | CT | raw gateway log line (request span prefix trimmed)", ""]
    n = 0
    for ln in lines:
        m = iso.match(ln)
        if not m:
            continue
        if not re.search(r"CONFIG:(PROPOSED|REJECTED|APPROVED)|Auto-rejected|CONFIG:MERGED", ln):
            continue
        if not (any(i in ln for i in ids) or (f"sandbox:{sb}" in ln and "CONFIG:MERGED" in ln)):
            continue
        t = dt.datetime.fromisoformat(m.group(1)).replace(tzinfo=UTC)
        # trim the long request{...} span decoration for readability, keep message
        body = re.sub(r"^\S+\s+\w+\s+request\{.*?\}:\s*", "", ln)
        body = re.sub(r"^\S+\s+\w+\s+", "", body) if body == ln else body
        out.append(f"{t.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]} UTC | {t.astimezone(CT).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]} CT | {body}")
        n += 1
    open(f"logs/gateway/timeline_{sb}.txt", "w").write("\n".join(out) + "\n")
    print(sb, n)
