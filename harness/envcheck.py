#!/usr/bin/env python3
"""Print everything this pack needs and whether this machine has it. Changes nothing."""
import os, platform, shutil, subprocess, sys

def have(cmd):
    return shutil.which(cmd) is not None

def out(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout.strip().splitlines()[0]
    except Exception as e:
        return f"(failed: {type(e).__name__})"

rows = []
ok_py = sys.version_info >= (3, 10)
rows.append(("python >= 3.10", ok_py, platform.python_version()))
try:
    import cryptography
    rows.append(("cryptography", True, cryptography.__version__))
except Exception:
    rows.append(("cryptography", False, "missing -> pip install -r requirements.txt"))
rows.append(("OS", platform.system() in ("Linux", "Darwin"), platform.platform()))
rows.append(("git", have("git"), out(["git", "--version"]) if have("git") else "missing"))
rows.append(("curl", have("curl"), "present" if have("curl") else "missing"))
rt = [r for r in ("docker", "podman") if have(r)]
rows.append(("container runtime (docker or podman)", bool(rt), ", ".join(rt) or "missing -> needed by OpenShell"))
rows.append(("openshell CLI", have("openshell"), out(["openshell", "--version"]) if have("openshell") else "missing -> see 02_INSTALL_AND_SETUP.md"))
rows.append(("OPENSHELL_LIVE=1", os.environ.get("OPENSHELL_LIVE") == "1", os.environ.get("OPENSHELL_LIVE", "unset (scaffold mode)")))
w = max(len(r[0]) for r in rows)
for name, ok, note in rows:
    print(f"[{'ok' if ok else '--'}] {name.ljust(w)}  {note}")
ready_ref = rows[0][1] and rows[1][1]
ready_live = ready_ref and rows[6][1] and rows[5][1]
print()
print("reference + lineage batteries:", "READY" if ready_ref else "NOT READY")
print("live OpenShell run:           ", "READY (set OPENSHELL_LIVE=1)" if ready_live else "NOT READY")
