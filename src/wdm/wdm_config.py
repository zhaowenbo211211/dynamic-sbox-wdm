"""Centralized parameters for the WDM multi-channel extension (Phase 1).

Scenario: a WDM optical link with C = 8 wavelength channels; each channel c
carries an independent 256x256 grayscale image payload, encrypted with its
own derived sub-key ``K_c`` (see ``channel_keys.py``) and hence its own
dynamic S-Box pool / permutation / keystream artifacts.

All experiment parameters live in ``PARAMS`` (same convention as the parent
demo's ``run_demo.py``); re-running with unchanged PARAMS must reproduce
identical numbers.
"""

from __future__ import annotations

PARAMS = {
    "channels": 8,                  # C: number of WDM wavelength channels
    "itu_base_thz": 193.10,         # ITU-T grid anchor frequency (THz)
    "itu_step_thz": 0.05,           # 50 GHz channel spacing
    "key_hex": "2b7e151628aed2a6abf7158809cf4f3c",  # 128-bit master key (demo key)
    "global_seed": 20260914,        # sole seed source for metric sampling
    "p_main": 16,                   # main fixed-point precision
    "p_control": 8,                 # control precision (comparison)
    "r_min": 0.05,                  # key schedule safe interval (demo default)
    "r_max": 0.95,
    "delta_max": 10,                # S-Box differential-uniformity filter
    "corr_pairs": 5000,             # adjacent pixel pairs per direction
    "npcr_flips": 3,                # single-pixel flips per channel (NPCR/UACI)
    # payload image per channel, in channel order c = 0..7; the first three
    # live in ../images/ (demo set), the remaining five in ./images/
    # (provenance and SHA256: ./SOURCES.md and ../images/SOURCES.md).
    "images": ["lena", "baboon", "peppers", "airplane",
               "sailboat", "splash", "house", "couple"],
}


def itu_frequency_thz(channel: int) -> float:
    """Nominal ITU-grid frequency of channel ``channel`` in THz.

    f_c = 193.10 + 0.05 * c  (THz), c = 0 .. C-1  ->  193.10 .. 193.45 THz.
    """
    if not 0 <= channel < PARAMS["channels"]:
        raise ValueError(f"channel must be in [0, {PARAMS['channels']})")
    return PARAMS["itu_base_thz"] + PARAMS["itu_step_thz"] * channel


def self_test() -> None:
    assert PARAMS["channels"] == 8
    assert len(PARAMS["images"]) == PARAMS["channels"]
    freqs = [itu_frequency_thz(c) for c in range(PARAMS["channels"])]
    assert abs(freqs[0] - 193.10) < 1e-12
    assert abs(freqs[-1] - 193.45) < 1e-12
    assert len(set(freqs)) == 8
    print("wdm_config self-test OK")
    for c, f in enumerate(freqs):
        print(f"  ch{c}: {f:.2f} THz -> {PARAMS['images'][c]}")


if __name__ == "__main__":
    self_test()
