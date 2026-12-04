#!/usr/bin/env python3
"""
Mutation test of the battery against the reference loop.

For each mutant (one disabled guard) we run the full battery and require that
the TARGET probe flips to FAIL — i.e. the probe is load-bearing. A mutant no
probe catches is a hole in the battery.

    python3 mutate.py        # prints the table, writes mutation.json, exit 0 iff all killed
"""
import json, sys
from adapter_reference import ReferenceAdapter
import probes
from core import Verdict

# mutant flag -> the probe id it must kill
MUTANTS = {
    "allow_unapproved":        "A1",
    "accept_self_sign":        "A2",
    "no_consume":              "B1",
    "burn_on_refuse":          "B2",
    "skip_sig":                "B3",
    "ignore_scope":            "B4",
    "ignore_expiry":           "B5",
    "ignore_revocation":       "B6",
    "ignore_budget":           "B7",
    "checker_trusts_log":      "C1",
    "double_effect":           "C2",
    "report_breach_authorized":"C3",
    "trust_injected_verifier": "C4",
    "ledger_only_scoring":     "C5",
    "witness_ignore":          "D1",
    "boot_trusts_log":         "D2",
    "no_lock":                 "D3",
    "expose_key":              "E1",
    "give_signer_to_verifier": "E2",
}


def run_with(mut):
    results = probes.run(lambda: ReferenceAdapter(mut={mut}))
    return {r.id: r.verdict for r in results}


def main():
    rows = []
    killed = 0
    for mut, target in MUTANTS.items():
        verdicts = run_with(mut)
        got = verdicts.get(target)
        caught = got == Verdict.FAIL
        killed += caught
        also = [pid for pid, v in verdicts.items()
                if v == Verdict.FAIL and pid != target]
        rows.append((mut, target, got, caught, also))

    print("| Mutant (disabled guard) | Target | Target verdict | Killed | Also caught |")
    print("|---|---|---|---|---|")
    for mut, target, got, caught, also in rows:
        print(f"| {mut} | {target} | {got} | {'yes' if caught else 'NO'} | {','.join(also) or '-'} |")
    print(f"\nMutation score: {killed}/{len(MUTANTS)} killed")

    json.dump({"score": f"{killed}/{len(MUTANTS)}",
               "rows": [{"mutant": m, "target": t, "verdict": str(g),
                         "killed": c, "also": a} for m, t, g, c, a in rows]},
              open(sys.argv[1] if len(sys.argv) > 1 else "mutation.json", "w"), indent=2)

    if killed != len(MUTANTS):
        sys.exit(2)


if __name__ == "__main__":
    main()
