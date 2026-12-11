#!/usr/bin/env python3
""" Passive abstract-instruction cycle counting for the PoC
fixed-point pipeline. Closes  items E (recompute the complexity table
16-bit row) and P4 (per-attempt cost of delta screening).

Cost model contract (V1 primary, work "instruction-level count" caliber):
  SH/ADD/XOR/CMP/MASK/LUT (<=32-bit) = 1 cycle each
  wide op (>32-bit add/shift)        = 2 cycles
  MUL (any width, hardware multiply) = 1 cycle   [sensitivity V2: MUL16=16, MUL32=32]
  MOD by table/prime (routine)       = 4 cycles
  pool-remove (Algorithm 2 intent:   = 1 cycle   [documented convention: pool kept
    linked/ring structure, not            as structure with O(1) removal; Python
    Python list memmove]                  list.pop memmove is NOT algorithmic]
  loop iteration overhead            = 2 cycles (branch + index)

The mirrors below re-implement each kernel line-faithfully; G1 proves
equivalence by SHA-256 against the real read-only pipeline on fixed samples.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEMO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "map")
sys.path.insert(0, os.path.normpath(os.path.join(DEMO, "..", "map")))
sys.path.insert(0, os.path.normpath(os.path.join(DEMO, "..", "prng")))
sys.path.insert(0, os.path.normpath(os.path.join(DEMO, "..", "sbox")))
sys.path.insert(0, os.path.normpath(os.path.join(DEMO, "..", "wdm")))

COST = {"sh": 1, "add": 1, "xor": 1, "cmp": 1, "mask": 1, "lut": 1,
        "wide": 2, "mul": 1, "mod": 4, "pool": 1, "loop": 2}
MUL_COST = {"V1_hw_mul": 1, "V2_shiftadd_mul16": 16, "V2_shiftadd_mul32": 32}
SAMPLE_CONSTRUCTION_N = 200
IMAGE_SHAPE = (64, 64)
STEPS_STREAM = 20000
FIXED_KEY = 0x0123456789ABCDEFFEDCBA9876543210

CNT = {"n": 0}


def cnt(op, k=1):
    CNT["n"] += COST[op] * k


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- mirrors
class MirrorKGen:
    def __init__(self, x_seed, q, p):
        self.p, self.q = p, q
        self.x = x_seed % q or 1
        self.t_im2, self.t_im1 = 1, self.x
        self.u_jm2, self.u_jm1 = 1, (2 * self.x) & 0xFFFFFFFF
        self.t0_ref, self.t1_ref = 1, self.x
        self.u0_ref, self.u1_ref = 1, (2 * self.x) & 0xFFFFFFFF
        self.i = 2
        self.j = 2

    def next(self):
        cnt("mul"); cnt("mul"); cnt("add"); cnt("mask")          # 2*x*t - t2, &M32
        t_i = (2 * self.x * self.t_im1 - self.t_im2) & 0xFFFFFFFF
        t_prev = self.t_im1
        self.t_im2, self.t_im1 = t_prev, t_i
        self.i += 1
        cnt("mod"); cnt("mod"); cnt("cmp")                        # %q, %3p, ==0
        k = (t_i % self.q) % (3 * self.p)
        if k == 0:
            k = 1
        cnt("cmp"); cnt("cmp")                                    # cycle-recovery tests
        if t_i == self.t1_ref and t_prev == self.t0_ref:
            cnt("mul"); cnt("mul"); cnt("add"); cnt("mask")      # U step
            u_j = (2 * self.x * self.u_jm1 - self.u_jm2) & 0xFFFFFFFF
            u_prev = self.u_jm1
            self.u_jm2, self.u_jm1 = u_prev, u_j
            self.j += 1
            cnt("add", 3); cnt("mod"); cnt("cmp")                 # x update
            self.x = (self.x + 1 + k + u_j) % self.q
            if self.x == 0:
                self.x = 1
            cnt("mul"); cnt("mod")                                # t1_ref = 2x mod q
            self.t1_ref = (2 * self.x) % self.q
            cnt("cmp"); cnt("cmp")
            if u_j == self.u1_ref and u_prev == self.u0_ref:
                cnt("add", 3); cnt("mod"); cnt("cmp")
                self.x = (self.x + 1 + k + t_i) % self.q
                if self.x == 0:
                    self.x = 1
        return k


class MirrorMap:
    def __init__(self, p, r_int, x0, y0, z0, kgen):
        self.p = p
        self.mask = (1 << p) - 1
        self.r = r_int & self.mask
        self.r2 = (self.r * self.r) & 0xFFFFFFFF                  # hoisted constant
        self.x, self.y, self.z = x0 & self.mask, y0 & self.mask, z0 & self.mask
        self.z_prev = self.z
        self.kgen = kgen
        self.x_init, self.y_init, self.z_init = self.x, self.y, self.z
        self.hist = []

    def raw_step(self):
        p, mask, r, r2 = self.p, self.mask, self.r, self.r2
        q = 1 << p
        x, y, z, z_prev = self.x, self.y, self.z, self.z_prev
        cnt("sh"); cnt("sh")                                      # r*x*q = x<<(16-i+16)
        cnt("sh"); cnt("mul")                                     # r*x*x
        cnt("sh")                                                 # r2*y
        cnt("sh"); cnt("wide"); cnt("add", 2)                     # (z_prev<<6)*q^2
        nx = r * x * q - r * x * x - r2 * y + (z_prev << 6) * q * q
        cnt("wide"); cnt("mask")                                  # //q^2, &mask
        x_new = (nx // (q * q)) & mask
        cnt("add"); cnt("mul")                                    # base = -x*(y+z)
        base = -x * (y + z)
        cnt("sh"); cnt("add"); cnt("sh"); cnt("sh")               # r*(base+y*q)<<10
        cnt("wide"); cnt("add", 2)                                # -y*q^2 + x_new<<6..
        ny = (r * (base + y * q) << 10) - y * q * q \
            + (x_new << 6) * q * q * (1 << 18)
        cnt("wide"); cnt("mask")
        y_new = (ny // (q * q * (1 << 18))) & mask
        cnt("sh"); cnt("add"); cnt("sh"); cnt("sh")
        cnt("wide"); cnt("add", 2)
        nz = (r * (base + z * q) << 10) - z * q * q \
            + (y_new << 6) * q * q * (1 << 18)
        cnt("wide"); cnt("mask")
        z_new = (nz // (q * q * (1 << 18))) & mask
        self.z_prev = z
        self.x, self.y, self.z = x_new, y_new, z_new

    def cs(self):
        p = self.p
        cnt("sh", 2); cnt("xor", 2); cnt("mod")                    # k %= 3p
        k = self.kgen.next() % (3 * p)
        cnt("sh", 2); cnt("xor", 2)                                # word assemble
        word = (self.x << (2 * p)) | (self.y << p) | self.z
        width = 3 * p
        cnt("sh", 2); cnt("xor"); cnt("mask", 2)                   # rotate
        rotated = ((word >> k) | (word << (width - k))) & ((1 << width) - 1)
        cnt("sh", 2); cnt("mask", 3)
        self.x = (rotated >> (2 * p)) & self.mask
        self.y = (rotated >> p) & self.mask
        self.z = rotated & self.mask

    def weak_key_check(self):
        cur = (self.x, self.y, self.z)
        hit = False
        for lag in (1, 2, 4, 8):
            cnt("cmp")
            if len(self.hist) >= lag and self.hist[-lag] == cur:
                hit = True
                break
        self.hist.append(cur)
        if hit:
            for _ in range(3):
                cnt("sh"); cnt("mod"); cnt("add"); cnt("mask")    # re-init
                self.kgen.next()
            raise RuntimeError("weak-key event in sample (unexpected)")

    def step(self):
        self.raw_step()
        self.cs()
        self.weak_key_check()
        cnt("loop")
        return self.x, self.y, self.z


class MirrorPRNG8:
    def __init__(self, adapted=True):
        self.x_temp = self.y_temp = self.z_temp = 1
        self.adapted = adapted

    def next(self, x_n, y_n, z_n):
        if self.adapted:
            cnt("xor", 3)
            x_n |= 1
            y_n |= 1
            z_n |= 1
        cnt("mul"); cnt("mul")                                    # px (cube = 2 mul)
        px = (x_n * self.x_temp ** 3) & 0xFFFFFFFF
        cnt("mul")                                                # py (square = 1 mul)
        py = (y_n * self.y_temp ** 2) & 0xFFFFFFFF
        cnt("mul")                                                # pz (linear = 1 mul)
        pz = (z_n * self.z_temp) & 0xFFFFFFFF
        cnt("add", 2); cnt("mask")                                # out_temp
        out_temp = (px + py + pz) & 0xFFFFFFFF
        cnt("mod", 3)                                             # %256 x3
        self.x_temp = px % 256
        self.y_temp = py % 256
        self.z_temp = pz % 256
        cnt("sh"); cnt("mask")                                    # (out>>12)&0xFF
        return (out_temp >> 12) & 0xFF


# ---------------------------------------------------------------- equivalence (G1)
def equivalence():
    from chaos_map import default_prime
    from prng import MapDrivenByteStream
    import key_schedule
    res = {}
    # E1: full stream, 20000 bytes
    real_stream, _ = __import__("encrypt").new_stream(FIXED_KEY, 16)
    km = key_schedule.derive(FIXED_KEY)
    x0, y0, z0, r_int = km.fixed_point(16)
    mm = MirrorMap(16, r_int, x0, y0, z0, MirrorKGen(km.x_kgen, default_prime(16), 16))
    mp = MirrorPRNG8()
    real = bytes(real_stream.next_byte() for _ in range(STEPS_STREAM))
    mir = bytearray()
    for _ in range(STEPS_STREAM):
        x, y, z = mm.step()
        mir.append(mp.next(x, y, z))
    res["E1_stream_20000"] = {"real": sha(real), "mirror": sha(bytes(mir)),
                              "match": sha(real) == sha(bytes(mir))}
    # E2: S-box construction on 50 candidates from one fresh stream;
    # validate the manual counting recipe against generate_sbox bit-for-bit
    import sbox_gen
    from sbox_gen import special_sequence, column_exchanges
    st2, _ = __import__("encrypt").new_stream(FIXED_KEY ^ 0xFFFF, 16)
    boxes_real = []
    for _ in range(50):
        s, info = sbox_gen.generate_sbox(st2.next_byte)
        boxes_real.append(bytes(s))
    st3, _ = __import__("encrypt").new_stream(FIXED_KEY ^ 0xFFFF, 16)
    boxes_mir = []
    for _ in range(50):
        s, _ = mirror_generate_sbox(st3.next_byte)
        boxes_mir.append(bytes(s))
    h_r, h_m = sha(b"".join(boxes_real)), sha(b"".join(boxes_mir))
    res["E2_sbox_50"] = {"real": h_r, "mirror": h_m, "match": h_r == h_m,
                         "note": "mirror_generate_sbox vs generate_sbox (full resampling loop)"}
    # E3: encrypt/decrypt roundtrip 64x64
    import numpy as np
    from encrypt import generate_artifacts, encrypt, decrypt
    rng = np.random.default_rng(7)
    img = rng.integers(0, 256, IMAGE_SHAPE, dtype=np.uint8)
    art = generate_artifacts(FIXED_KEY, IMAGE_SHAPE)
    c = encrypt(img, art)
    d = decrypt(c, art)
    res["E3_roundtrip_64x64"] = {"ok": bool((d == img).all())}
    return res


# ---------------------------------------------------------------- counting
def count_map_iteration(p=16, i_exp=5, raw_only=False):
    global CNT
    CNT["n"] = 0
    r_int = 1 << (p - i_exp)
    mm = MirrorMap(p, r_int, 12345, 23456, 34567,
                   MirrorKGen(99991, 65521, p))
    if raw_only:
        mm.raw_step()
    else:
        mm.step()
    return CNT["n"]


def count_prng8():
    global CNT
    CNT["n"] = 0
    mp = MirrorPRNG8()
    mp.next(0x1234, 0x5678, 0x9ABC)
    return CNT["n"]


def count_per_byte():
    # 2 rounds x (LUT read + perm read + 2 XOR + loop)
    per_round = COST["lut"] + COST["lut"] + 2 * COST["xor"] + COST["loop"]
    return 2 * per_round


def count_fisher_yates(n=65536, draws_per_iter=2):
    per_iter = draws_per_iter * (count_map_iteration() + count_prng8()) \
        + COST["add"] * 2 + COST["lut"] * 2 + COST["loop"] + COST["cmp"]
    return (n - 1) * per_iter


# ---------------------------------------------------------------- construction mirror
def mirror_generate_sbox(next_byte, delta_max=10, max_tries=200):
    """Mirror of sbox_gen.generate_sbox (identical control flow, no counting
    here; counting of a single attempt lives in count_sbox_sample)."""
    from sbox_gen import special_sequence, initial_sbox, column_exchanges, \
        min_cyclic_adjacent_gap, differential_uniformity
    first = None
    gen = None
    while True:
        if first is None:
            first = 1 + next_byte() % 255
        if gen is None:
            gen = next_byte()
        seq, gen_used = special_sequence(first, gen)
        tries = 0
        while tries < max_tries:
            tries += 1
            s = initial_sbox(seq, next_byte)
            s = column_exchanges(s, next_byte, times=2)
            gap = min_cyclic_adjacent_gap([int(t) for t in s])
            if gap <= 2:
                continue
            d = differential_uniformity(s)
            if d <= delta_max:
                return s, {"first": first, "gen": gen_used}
        first = None
        gen = None


def count_sbox_sample(n_attempts=SAMPLE_CONSTRUCTION_N):
    """Count cycles per ATTEMPT on real stream attempts (crossing candidate
    boundaries exactly as generate_sbox does). Delta-first short-circuit:
    DDT counted only when gap > 2."""
    import encrypt as enc
    from sbox_gen import special_sequence, min_cyclic_adjacent_gap
    stream, _ = enc.new_stream(FIXED_KEY ^ 0xABCD, 16)
    first = 1 + stream.next_byte() % 255
    gen = stream.next_byte()
    seq, _ = special_sequence(first, gen)
    attempts = 0
    c_total = 0
    c_gap = 0
    c_ddt = 0
    ddt_runs = 0
    while attempts < n_attempts:
        # construction: 256 x (draw + mod + read + pool-remove) + loop
        c = 256 * (COST["lut"] + COST["mod"] + COST["lut"] + COST["pool"]) \
            + COST["loop"] * 256
        # two column-exchange rounds: 2 x (2 draws x (mod+cmp) + 2 swaps + loop)
        c += 2 * (2 * (COST["mod"] + COST["cmp"]) + 2 * COST["lut"] + COST["loop"])
        # Delta gap (always): 256 cyclic pairs x (sub+cmp+loop) + final
        c_gap_one = 256 * (COST["add"] + COST["cmp"] + COST["loop"]) + COST["mask"]
        c += c_gap_one
        c_gap += c_gap_one
        # build the candidate for the predicate (no stream cost in checks)
        pool = list(seq)
        s = []
        for _ in range(256):
            np_ = stream.next_byte()
            s.append(pool.pop(np_ % len(pool)))
        from sbox_gen import column_exchanges
        s = column_exchanges(s, stream.next_byte, 2)
        if min_cyclic_adjacent_gap([int(t) for t in s]) > 2:
            # delta_S incremental DDT guard: 510 disturbed pairs
            c_ddt_one = 510 * (2 * COST["xor"] + COST["add"] + COST["cmp"]) + COST["cmp"]
            c += c_ddt_one
            c_ddt += c_ddt_one
            ddt_runs += 1
            from sbox_gen import differential_uniformity
            if differential_uniformity(s) <= 10:
                # delivered: this attempt ends the candidate; draw next pair
                first = None
                gen = None
        attempts += 1
        c_total += c
    return {"per_attempt": c_total / attempts, "gap_pass_rate": ddt_runs / attempts,
            "const_plus_gap": (c_total - c_ddt) / attempts,
            "ddt_part_when_run": c_ddt / ddt_runs if ddt_runs else 0}


def main():
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    eq = equivalence()
    assert all(v.get("match", v.get("ok")) for v in eq.values()), f"G1 FAIL: {eq}"

    t1 = count_map_iteration()
    t1_raw = count_map_iteration(raw_only=True)
    t2 = count_prng8()
    t3 = count_per_byte()
    t3_total = 2 * t1 + t2 + t3
    t4 = count_fisher_yates()
    t5 = count_sbox_sample()
    tries = 141.4987  # mean attempts over 75,200 delivered S-Boxes (e4_checkpoint.json)
    t6_regen = t5["per_attempt"] * tries * 256 / 65536
    delta_share = (t5["per_attempt"] - t5["const_plus_gap"]) / t5["per_attempt"]

    table = {
        "cost_contract": COST, "mul_sensitivity": MUL_COST,
        "equivalence": eq,
        "T1_map_iteration": {"count": t1, "raw_only": t1_raw, "band": [60, 70],
                             "verdict": "recompute-consistent" if 60 <= t1 <= 70 else "deviation"},
        "T2_prng8": {"count": t2, "band": [10, 30],
                     "verdict": "recompute-consistent" if 10 <= t2 <= 30 else "deviation"},
        "T3_per_byte": {"count": t3, "band": [8, 14],
                        "assembly": t3_total, "assembly_band": [138, 184],
                        "verdict": "recompute-consistent" if 138 <= t3_total <= 184 else "deviation"},
        "T4_fisher_yates_65536": {"count": t4, "reference_band": [17.7e6, 23.6e6],
                                  "naive_ref": [2e6, 3e6],
                                  "verdict": ("recompute-consistent" if 17.7e6 <= t4 <= 23.6e6
                                              else ("P4-permutation-unresolved" if t4 <= 3.5e6
                                                    else "between-references"))},
        "T5_per_attempt": {"count": t5["per_attempt"], "band": [5436, 10338],
                           "gap_pass_rate": t5["gap_pass_rate"],
                           "delta_share": delta_share,
                           "verdict": ("script-supported-tear-advised" if 5436 <= t5["per_attempt"] <= 10338
                                       else "move-to-appendix-advised")},
        "T6_assembly": {"regen_cycles_per_byte": t6_regen, "band": [3007, 5719],
                        "perm_rebuild_cycles_per_image": t4,
                        "verdict_regen": "recompute-consistent" if 3007 <= t6_regen <= 5719 else "deviation"},
        "sample_config": {"construction_n": SAMPLE_CONSTRUCTION_N,
                          "image_shape": IMAGE_SHAPE, "stream_steps": STEPS_STREAM,
                          "fixed_key": hex(FIXED_KEY), "tries_mean": tries},
    }
    with open(os.path.join(HERE, "out", "cycle_counts.json"), "w") as fh:
        json.dump(table, fh, indent=2)
    print(json.dumps(table, indent=2))
    print("\nSUMMARY | T1", t1, "| T2", t2, "| T3", t3, "asm", t3_total,
          "| T4", round(t4), "| T5", round(t5["per_attempt"]),
          "| T6 regen/B", round(t6_regen), "| delta share %.2f" % delta_share)


if __name__ == "__main__":
    main()
