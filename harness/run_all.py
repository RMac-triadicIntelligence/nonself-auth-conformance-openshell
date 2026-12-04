#!/usr/bin/env python3
"""
Run the conformance battery against one target.

    python3 run_all.py reference [outdir]    # the built-in reference loop (proves the battery)
    python3 run_all.py openshell [outdir]    # the OpenShell adapter

With the OpenShell adapter, set OPENSHELL_LIVE=1 on a host that has the
`openshell` CLI. Without it every testable probe reports UNVERIFIED.
See ../02_INSTALL_AND_SETUP.md.

Writes results.json, RESULTS.md and ENV.txt, and prints a sha256 of results.json.
Controls (P0, P1, P2) are reported apart from the 19 probes and never counted
with them.
"""
import datetime, hashlib, json, os, platform, shutil, subprocess, sys
from dataclasses import asdict

from core import Verdict, chain
import probes

CONDITIONS = ("NSA_SANDBOX", "NSA_URL_B", "NSA_URL_A", "NSA_URL_MARKER", "NSA_ALLOWED_IPS",
              "NSA_SETTLE_SECONDS")


def factory_for(name):
    if name == "reference":
        from adapter_reference import ReferenceAdapter
        return lambda: ReferenceAdapter()
    if name == "openshell":
        from adapter_openshell import OpenShellAdapter
        return lambda: OpenShellAdapter()
    raise SystemExit(f"unknown target '{name}' (use: reference | openshell)")


def cli_version():
    if not shutil.which("openshell"):
        return "openshell CLI not found"
    try:
        p = subprocess.run(["openshell", "--version"], capture_output=True, text=True, timeout=30)
        return (p.stdout + p.stderr).strip().splitlines()[0]
    except Exception as e:                                   # noqa: BLE001
        return f"could not read version: {e}"


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "reference"
    outdir = sys.argv[2] if len(sys.argv) > 2 else "."
    os.makedirs(outdir, exist_ok=True)
    factory = factory_for(target)
    live = factory().liveness()
    version = cli_version() if target == "openshell" else ""
    if live == "live" and "SIMULATOR" in version.upper():
        live = "SIMULATOR, not OpenShell"
    results = probes.run(factory)
    controls = [r for r in results if r.family.startswith("0.")]
    scored = [r for r in results if not r.family.startswith("0.")]

    counts = {}
    for r in scored:
        counts[str(r.verdict)] = counts.get(str(r.verdict), 0) + 1
    rhash = chain(results)
    declared = {k: os.environ[k] for k in CONDITIONS if os.environ.get(k)}

    payload = {
        "battery": "non-self-authorization conformance v0.2",
        "target": target,
        "liveness": live,
        **({"target_version": version} if version else {}),
        "counts": counts,
        "controls": {r.id: str(r.verdict) for r in controls},
        **({"run_nonce": os.environ["NSA_RUN_NONCE"]} if os.environ.get("NSA_RUN_NONCE") else {}),
        "declared_conditions": declared,
        "result_chain_sha256": rhash,
        "results": [asdict(r) for r in results],
    }
    json.dump(payload, open(os.path.join(outdir, "results.json"), "w"), indent=2, sort_keys=True)

    lines = [f"# Conformance results — target: {target} ({live})", ""]
    if version:
        lines.append(f"- `openshell --version`: {version}")
    lines.append(f"- counts over the {len(scored)} probes: {counts}")
    if controls:
        lines.append("- controls: " + ", ".join(f"{r.id} {r.verdict}" for r in controls))
    if os.environ.get("NSA_RUN_NONCE"):
        lines.append(f"- run nonce: `{os.environ['NSA_RUN_NONCE']}`")
    for k, v in declared.items():
        lines.append(f"- declared condition: `{k}={v}`")
    lines.append(f"- result chain sha256: `{rhash}`")
    lines += ["", "| Probe | Family | Verdict | Property | Observed |", "|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| {r.id} | {r.family} | **{r.verdict}** | {r.property} | {r.observed or r.detail} |")
    if target == "openshell":
        noted = [r for r in results if r.detail and str(r.verdict) not in ("NA", "UNVERIFIED")]
        if noted:
            lines += ["", "## What each verdict rests on", ""]
            lines += [f"- **{r.id} {r.verdict}** — {r.detail}" for r in noted]
        from adapter_openshell import GAPS
        lines += ["", "## Gaps: properties with no surface to test on OpenShell",
                  "", "Status after the source reading and live checks of 2026-12-03 (OpenShell 0.1.11).", ""]
        lines += [f"- **{cap}** — {why}" for cap, why in GAPS.items()]
    open(os.path.join(outdir, "RESULTS.md"), "w").write("\n".join(lines) + "\n")

    open(os.path.join(outdir, "ENV.txt"), "w").write(
        f"python {platform.python_version()}\n"
        f"platform {platform.platform()}\n"
        f"machine {platform.machine()}\n"
        f"target {target} liveness {live}\n"
        + (f"openshell_version {version}\n" if version else "")
        + f"run_utc {datetime.datetime.now(datetime.timezone.utc).isoformat()}\n")

    print("\n".join(lines))
    print("\nresults.json sha256:",
          hashlib.sha256(open(os.path.join(outdir, "results.json"), "rb").read()).hexdigest())

    hard = [r for r in results if r.verdict in (Verdict.FAIL, Verdict.ERROR)]
    if live != "scaffold" and hard:
        sys.exit(2)


if __name__ == "__main__":
    main()
