"""Image encryption quality metrics (revision plan Phase C2).

* histogram chi-square against the uniform distribution;
* adjacent-pixel correlation in the horizontal / vertical / diagonal
  directions, each estimated from a fixed number of randomly sampled pixel
  pairs with an explicit seed;
* Shannon entropy of the 256-bin histogram;
* NPCR and UACI between two cipher images.
"""

from __future__ import annotations

import numpy as np


def histogram_chi2(img: np.ndarray) -> float:
    """Chi-square statistic of the 256-bin histogram vs. uniform."""
    n = img.size
    expected = n / 256.0
    hist = np.bincount(img.reshape(-1), minlength=256).astype(np.float64)
    return float(np.sum((hist - expected) ** 2) / expected)


def sample_pairs(img: np.ndarray, direction: str, n_pairs: int = 5000,
                 seed: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """Sample ``n_pairs`` adjacent pixel pairs (explicit seed).

    direction in {"H", "V", "D"} (horizontal, vertical, diagonal).
    Returns the two value arrays (a, b) forming the pairs.
    """
    h, w = img.shape
    flat = img.astype(np.float64)
    rng = np.random.default_rng(seed)
    if direction == "H":
        rows = rng.integers(0, h, size=n_pairs)
        cols = rng.integers(0, w - 1, size=n_pairs)
        a = flat[rows, cols]
        b = flat[rows, cols + 1]
    elif direction == "V":
        rows = rng.integers(0, h - 1, size=n_pairs)
        cols = rng.integers(0, w, size=n_pairs)
        a = flat[rows, cols]
        b = flat[rows + 1, cols]
    elif direction == "D":
        rows = rng.integers(0, h - 1, size=n_pairs)
        cols = rng.integers(0, w - 1, size=n_pairs)
        a = flat[rows, cols]
        b = flat[rows + 1, cols + 1]
    else:
        raise ValueError("direction must be 'H', 'V' or 'D'")
    return a, b


def adjacent_correlation(img: np.ndarray, direction: str, n_pairs: int = 5000,
                         seed: int = 0) -> float:
    """Pearson correlation of ``n_pairs`` random adjacent pixel pairs.

    The sampling RNG is seeded explicitly for reproducibility.
    """
    a, b = sample_pairs(img, direction, n_pairs, seed)
    if a.std() == 0 or b.std() == 0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def entropy(img: np.ndarray) -> float:
    """Shannon entropy (bits) of the 256-bin histogram."""
    hist = np.bincount(img.reshape(-1), minlength=256).astype(np.float64)
    p = hist / img.size
    p = p[p > 0]
    return float(-np.sum(p * np.log2(p)))


def npcr(c1: np.ndarray, c2: np.ndarray) -> float:
    """Number of Pixels Change Rate (percent) between two cipher images."""
    return float(np.count_nonzero(c1 != c2) / c1.size * 100.0)


def uaci(c1: np.ndarray, c2: np.ndarray) -> float:
    """Unified Average Changing Intensity (percent)."""
    diff = np.abs(c1.astype(np.int32) - c2.astype(np.int32))
    return float(diff.sum() / (255.0 * c1.size) * 100.0)


def self_test() -> None:
    rng = np.random.default_rng(7)
    uniform = rng.integers(0, 256, size=(256, 256), dtype=np.uint8)
    e = entropy(uniform)
    assert 7.9 < e <= 8.0
    assert histogram_chi2(uniform) < 400  # uniform-ish
    flat = np.zeros((256, 256), dtype=np.uint8)
    assert entropy(flat) == 0.0
    assert npcr(flat, flat) == 0.0
    assert uaci(flat, flat) == 0.0
    a = rng.integers(0, 256, size=(256, 256), dtype=np.uint8)
    b = rng.integers(0, 256, size=(256, 256), dtype=np.uint8)
    assert npcr(a, b) > 95.0
    # strong positive correlation for a smooth image
    smooth = np.tile(np.arange(256, dtype=np.uint8), (256, 1))
    assert adjacent_correlation(smooth, "H", seed=1) > 0.9
    print("metrics self-test OK")


if __name__ == "__main__":
    self_test()
