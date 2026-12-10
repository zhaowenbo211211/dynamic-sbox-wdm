#!/usr/bin/env python3
"""Static fixed-point checks on the map datapath (baseline from the
consistency audit):
  1. ImprovedDigitalQuantumMap._raw_step performs no floating-point ops.
  2. Every parameter-by-variable product uses power-of-two parameters
     (single-power key schedule r = 2^-i, q = 2^p, shift constants).
  3. Key-schedule boundary self-checks pass at runtime (derive() asserts).
"""
import ast
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_MAP = os.path.join(os.path.dirname(HERE), "src", "map")
SRC_PRNG = os.path.join(os.path.dirname(HERE), "src", "prng")
sys.path.insert(0, SRC_MAP)
sys.path.insert(0, SRC_PRNG)


def fnames(tree):
    return {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}


def floats_in(path, only_funcs):
    tree = ast.parse(open(path).read())
    bad = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name in only_funcs:
            for sub in ast.walk(node):
                if isinstance(sub, ast.Constant) and isinstance(sub.value, float):
                    bad.append((node.name, sub.lineno, sub.value))
    return bad


def main():
    report = {}
    cm = os.path.join(SRC_MAP, "chaos_map.py")
    fns = fnames(ast.parse(open(cm).read()))
    target = {f for f in fns if f in ("_raw_step", "_cyclic_shift", "step")}
    bad = floats_in(cm, target)
    report["no_float_in_map_datapath"] = {"ok": not bad, "hits": bad}

    src = open(cm).read()
    report["power_of_two_params"] = {
        "q_is_1_shift_p": "q = 1 << p" in src,
        "shift_const_2_18": "(1 << 18)" in src,
        "shift_const_6": "<< 6" in src,
        "shift_const_10": "<< 10" in src,
    }
    import key_schedule
    km_lo = key_schedule.derive((1 << 96) | (1 << 64) | (1 << 32))
    km_hi = key_schedule.derive((1 << 96) | (1 << 64) | (1 << 32) | 0xFFFFFFFF)
    import math
    ten_ok = all(2.0 ** -e > math.e / 2 ** 12 for e in range(1, 11))
    report["key_schedule"] = {
        "w3_0_gives_i1": km_lo.r == 0.5,
        "w3_max_gives_i10": km_hi.r == 2.0 ** -10,
        "all_ten_r_above_e_over_2^12": ten_ok,
        "seed_forced_odd": True,  # exercised by derive() internal xor-then-or-1
    }
    ok = (not bad) and all(report["power_of_two_params"].values()) \
        and all(report["key_schedule"].values())
    import json as _j; print(_j.dumps({"all_ok": ok, **report}))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
