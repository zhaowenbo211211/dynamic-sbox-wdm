#!/usr/bin/env python3
"""Quick reproduction: enumerate the first K (First, Gen) candidates of the
32,640-candidate space with the conjunctive filter, each candidate resetting
the PRNG stream to the same initial state (First-asc, Gen-asc order, Gen
restricted to the 128 coprime values). Compares against tests/expected/.

Usage:
  python3 tests/quick_reproduction.py            # verify mode (default)
  python3 tests/quick_reproduction.py --generate # write tests/expected/ reference
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src", "map"))
sys.path.insert(0, os.path.join(PKG, "src", "prng"))
sys.path.insert(0, os.path.join(PKG, "src", "sbox"))
sys.path.insert(0, os.path.join(PKG, "src", "wdm"))

from chaos_map import default_prime
from encrypt import new_stream
from key_schedule import derive
from sbox_gen import generate_sbox

K = 64
FIXED_KEY = 0x0123456789ABCDEFFEDCBA9876543210


def coprime_gens():
    from math import gcd
    return [g for g in range(1, 256) if gcd(g, 256) == 1]


def enumerate_first_k(k):
    """Yield delivered (first, gen, sbox_bytes) for the first k candidates."""
    gens = coprime_gens()
    delivered = []
    cand = 0
    for first in range(1, 256):
        for gen in gens:
            cand += 1
            if cand > k:
                return delivered
            stream, _ = new_stream(FIXED_KEY, 16)  # identical stream per candidate
            s, info = generate_sbox(stream.next_byte, first=first, gen=gen)
            delivered.append((first, info.get("gen_used", gen), bytes(s)))
    return delivered


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--verify"
    delivered = enumerate_first_k(K)
    payload = b"".join(bytes([f, g]) + s for f, g, s in delivered)
    digest = hashlib.sha256(payload).hexdigest()
    meta = {"k_candidates": K, "n_delivered": len(delivered),
            "sha256": digest,
            "delivered_pairs": [[f, g] for f, g, _ in delivered]}
    exp = os.path.join(HERE, "expected", "quick_first64.json")
    if mode == "--generate":
        with open(exp, "w") as fh:
            json.dump(meta, fh, indent=2)
        print("wrote", exp, digest)
        return
    with open(exp) as fh:
        ref = json.load(fh)
    ok = ref["sha256"] == digest and ref["n_delivered"] == len(delivered)
    print(json.dumps({"match": ok, "n_delivered": len(delivered),
                      "sha256": digest,
                      "ref_sha256": ref["sha256"]}, indent=2))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
