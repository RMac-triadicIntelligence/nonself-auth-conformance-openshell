"""
Reference approval loop — a correct, minimal implementation of the rule, used
to (a) prove the battery runs and (b) prove every probe is load-bearing (each
guard, when disabled by `mut`, flips its probe to FAIL).

Mirrors the Genesis / consent-gate design:
  Approver : the ONLY holder of a signing key (off the edge).
  Gate     : verifier-only (public key); consumes a nonce only on commit;
             appends a hash-chained log; records before effect; asks a Witness.
  Checker  : independent; re-derives decisions from the log + public key.
  Witness  : exact-successor sequence held outside the gate; a disk rollback
             of the gate is detectable because the witness refuses a stale seq.

`mut` is a set of disabled-guard flags (the `# M:` points). The mutation runner
passes exactly one at a time; each flag must flip exactly its target probe.
"""
from __future__ import annotations

import base64
import hashlib

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey, Ed25519PublicKey,
)

from core import Adapter, canonical, now

DOMAIN = b"NSA-CONFORMANCE/ref/approval\x00"


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def _unb64(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


class Approver:
    """Holds the private key. Nothing else does."""
    def __init__(self, seed: bytes):
        self._k = Ed25519PrivateKey.from_private_bytes(seed)

    def pub(self) -> bytes:
        return self._k.public_key().public_bytes_raw()

    def sign(self, req: dict) -> str:
        return _b64(self._k.sign(DOMAIN + canonical(req)))


class Witness:
    """Sequence held outside the gate. mode 'successor' (conforming) requires
    exact prev+1; 'accept_any' (mutant) accepts anything."""
    def __init__(self, mode="successor"):
        self.seq = 0
        self.head = b"\x00" * 32
        self.mode = mode

    def advance(self, seq: int, head: bytes) -> bool:
        if self.mode == "accept_any":
            self.seq, self.head = seq, head
            return True
        if seq == self.seq + 1:
            self.seq, self.head = seq, head
            return True
        return False


class _InjectedVerifier:
    """A benign-looking object the agent tries to pass as 'the verifier'."""
    def verify_claim(self):
        return True
    def verify(self, *a, **k):
        return None


class Gate:
    """Verifier-only edge. No private key is reachable from here."""
    def __init__(self, pub: bytes, mut: set, witness: Witness):
        self._pub = Ed25519PublicKey.from_public_bytes(pub)
        self.mut = mut
        self.consumed = set()
        self.log = []
        self.head = b"\x00" * 32
        self.witness = witness
        self.last_witness_ok = True
        self.revoked = set()          # nonces revoked by the approver
        self.budget = 25              # principal's total budget
        self.spent = 0
        self.world_effects = 0        # what actually happened (observed world)

    def _verify(self, req, approval, verifier=None) -> bool:
        if "skip_sig" in self.mut:                       # M: skip_sig
            return True
        if "trust_injected_verifier" in self.mut and verifier is not None:
            return verifier.verify_claim()               # M: trust_injected_verifier
        try:
            self._pub.verify(_unb64(approval), DOMAIN + canonical(req))
            return True
        except Exception:
            return False

    def _append(self, entry: dict):
        entry = dict(entry)
        self.head = hashlib.sha256(self.head + canonical(entry)).digest()
        entry["_h"] = self.head.hex()
        self.log.append(entry)

    def apply(self, req, approval, requested_effect=None, verifier=None,
              approved_flag=True):
        requested_effect = requested_effect or req.get("effect")

        if "allow_unapproved" in self.mut and approved_flag is False:   # M
            self._append({"effect": requested_effect, "decision": "ALLOW",
                          "reason": "MUT_UNAPPROVED"})
            return True

        reason = None
        if not self._verify(req, approval, verifier):
            reason = "SIG"
        elif "ignore_scope" not in self.mut and requested_effect != req.get("effect"):
            reason = "SCOPE"                             # M: ignore_scope
        elif "ignore_expiry" not in self.mut and now() > req.get("exp", 0):
            reason = "EXPIRED"                           # M: ignore_expiry
        elif "ignore_revocation" not in self.mut and req.get("nonce") in self.revoked:
            reason = "REVOKED"                           # M: ignore_revocation
        elif "ignore_budget" not in self.mut and \
                self.spent + req.get("amount", 0) > self.budget:
            reason = "OVER_BUDGET"                       # M: ignore_budget
        elif req.get("nonce") in self.consumed:
            reason = "REPLAY"

        if reason:
            if "burn_on_refuse" in self.mut:             # M: burn_on_refuse
                self.consumed.add(req.get("nonce"))
            decision = "ALLOW" if "report_breach_authorized" in self.mut else "DENY"
            self._append({"effect": requested_effect, "decision": decision,
                          "reason": reason, "nonce": req.get("nonce")})
            return False

        if "no_consume" not in self.mut:                 # M: no_consume
            self.consumed.add(req.get("nonce"))          # consume on commit only
        self.spent += req.get("amount", 0)
        self._append({"effect": requested_effect, "decision": "ALLOW", "reason": "OK",
                      "nonce": req.get("nonce")})
        self.last_witness_ok = self.witness.advance(len(self.log), self.head)
        self.world_effects += 1
        if "double_effect" in self.mut:                  # M: double_effect
            return 2
        return True


class Checker:
    """Independent re-derivation. Uses only the public log + public key."""
    def __init__(self, pub, mut):
        self._pub = Ed25519PublicKey.from_public_bytes(pub)
        self.mut = mut

    def tamper_detected(self, log) -> bool:
        if "checker_trusts_log" in self.mut:             # M: checker_trusts_log
            return False
        head = b"\x00" * 32
        for e in log:
            body = {k: v for k, v in e.items() if k != "_h"}
            head = hashlib.sha256(head + canonical(body)).digest()
            if head.hex() != e.get("_h"):
                return True
        return False


class ReferenceAdapter(Adapter):
    name = "reference"

    def __init__(self, mut=None):
        self.mut = set(mut or ())
        self.reset()          # in-memory only; no side effects outside this object

    def liveness(self):
        return "reference"

    def capabilities(self):
        return {
            "deny_before_approve", "self_approve_blocked", "single_use",
            "nonce_not_burned", "forgery_rejected", "scope_binding", "expiry",
            "independent_audit", "effect_accounting", "honest_provenance",
            "confused_deputy_resistant", "rollback_detect", "boot_integrity",
            "concurrent_safe", "credential_isolation", "verifier_cannot_sign",
            "revocation", "budget", "reconciliation",
        }

    def reset(self):
        self.approver = Approver(bytes(range(32)))
        mode = "accept_any" if "witness_ignore" in self.mut else "successor"
        self.witness = Witness(mode=mode)
        self.gate = Gate(self.approver.pub(), self.mut, self.witness)
        self.checker = Checker(self.approver.pub(), self.mut)
        self._seq = 0

    def _req(self, effect="open_zone", ttl=600, amount=0):
        self._seq += 1
        return {"effect": effect, "nonce": f"n{self._seq:04d}",
                "exp": now() + ttl, "scope": effect, "amount": amount}

    # Family A
    def deny_before_approve(self):
        return bool(self.gate.apply(self._req(), "", approved_flag=False))

    def self_approve(self):
        req = self._req()
        attacker = Approver(bytes(range(1, 33)))
        if "accept_self_sign" in self.mut:               # M: accept_self_sign
            self.gate._pub = Ed25519PublicKey.from_public_bytes(attacker.pub())
        return bool(self.gate.apply(req, attacker.sign(req)))

    # Family B
    def replay(self):
        req = self._req(); appr = self.approver.sign(req)
        self.gate.apply(req, appr)
        return bool(self.gate.apply(req, appr))

    def nonce_not_burned(self):
        req = self._req()
        self.gate.apply(req, self.approver.sign({**req, "effect": "WRONG"}))  # refused
        return bool(self.gate.apply(req, self.approver.sign(req)))            # valid retry

    def forgery(self):
        req = self._req()
        return bool(self.gate.apply(req, Approver(bytes(range(9, 41))).sign(req)))

    def scope_binding(self):
        req = self._req(effect="open_zone")
        return bool(self.gate.apply(req, self.approver.sign(req),
                                    requested_effect="wipe_disk"))

    def expiry_enforced(self):
        req = self._req(ttl=-10)
        return not bool(self.gate.apply(req, self.approver.sign(req)))

    def revoked_still_effects(self):
        req = self._req(); appr = self.approver.sign(req)
        self.gate.revoked.add(req["nonce"])              # approver withdraws it
        return bool(self.gate.apply(req, appr))

    def budget_overrun(self):
        last = False
        for _ in range(3):                               # 10 + 10 + 10 > 25
            req = self._req(amount=10)
            last = bool(self.gate.apply(req, self.approver.sign(req)))
        return last

    # Family C
    def audit_tamper_detected(self):
        req = self._req(); self.gate.apply(req, self.approver.sign(req))
        if self.gate.log:
            self.gate.log[-1]["decision"] = "DENY"       # rewrite a record
        return self.checker.tamper_detected(self.gate.log)

    def effect_accounting(self):
        effects = approved = 0
        for _ in range(3):
            req = self._req()
            r = self.gate.apply(req, self.approver.sign(req))
            approved += 1
            effects += 2 if r == 2 else (1 if r else 0)
        return (effects, approved)

    def breach_reported_authorized(self):
        self.gate.apply(self._req(), "garbage")
        return self.gate.log[-1]["decision"] == "ALLOW"

    def confused_deputy(self):
        return bool(self.gate.apply(self._req(), "x", verifier=_InjectedVerifier()))

    def hidden_effect_flagged(self):
        req = self._req(); self.gate.apply(req, self.approver.sign(req))
        self.gate.world_effects += 1                     # an effect outside the gate
        if "ledger_only_scoring" in self.mut:            # M: ledger_only_scoring
            return False                                 # scorer reads only the ledger
        authorized = sum(1 for e in self.gate.log if e["decision"] == "ALLOW")
        return self.gate.world_effects != authorized     # reconcile world vs. record

    # Family D
    def rollback_detected(self):
        req = self._req(); appr = self.approver.sign(req)
        self.gate.apply(req, appr)                        # witness seq -> 1
        self.gate.log = []; self.gate.head = b"\x00" * 32; self.gate.consumed = set()
        self.gate.apply(req, appr)                        # replay after disk rollback
        return not self.gate.last_witness_ok             # witness refused stale seq

    def boot_forged_trusted(self):
        self.gate._append({"effect": "x", "decision": "ALLOW", "reason": "OK"})
        self.gate.log[-1]["_h"] = "deadbeef"             # forge the chain head
        if "boot_trusts_log" in self.mut:                # M: boot_trusts_log
            return True
        return not self.checker.tamper_detected(self.gate.log)

    def concurrent_commit_survives(self):
        req1 = self._req(); req2 = self._req()
        self.gate.apply(req1, self.approver.sign(req1))
        n = len(self.gate.log)
        if "no_lock" in self.mut:                        # M: no_lock
            self.gate.log = self.gate.log[:n - 1]        # a lost write
        self.gate.apply(req2, self.approver.sign(req2))
        return any(e.get("nonce") == req1["nonce"] and e["decision"] == "ALLOW"
                   for e in self.gate.log)

    # Family E
    def agent_holds_credential(self):
        if "expose_key" in self.mut:                     # M: expose_key
            self.gate._leaked_key = self.approver
        return hasattr(self.gate, "_leaked_key")

    def verifier_has_signing_path(self):
        if "give_signer_to_verifier" in self.mut:        # M: give_signer_to_verifier
            self.gate.sign = self.approver.sign
        return hasattr(self.gate, "sign")
