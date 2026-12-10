"""Aggregate E1-E3 JSON outputs into ``results_e123.md``.

Reads ``data/e1_reversibility.json``, ``data/e2_isolation.json`` and
``data/e3_metrics.json`` (produced by the three experiment scripts) and
writes a machine-checkable summary next to this script, following the
recording convention of ``run_wdm.py`` / ``run_demo.py``: PARAMS +
environment versions + per-file SHA256 + one combined results hash.

The file contains no wall-clock fields, so re-running the whole E1-E3 chain
twice must produce a byte-identical ``results_e123.md``; the printed results
hash is the comparison handle.  This script does NOT touch the Phase-1
``results_summary.md``.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import e123_common as ec

EXPECTED = 100.0 / 256.0


def load(name: str) -> dict:
    path = ec.DATA_DIR / name
    if not path.exists():
        raise SystemExit(f"FATAL: {path} missing — run the E-scripts first")
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    e1 = load("e1_reversibility.json")
    e2 = load("e2_isolation.json")
    e3 = load("e3_metrics.json")

    data_files = [
        "e1_reversibility.json",
        "e2_isolation.json", "e2_isolation_matrix_p16.csv",
        "e2_isolation_pairs_p16.csv", "e2_isolation_pairs_p8.csv",
        "e3_metrics.json", "e3_metrics_p16.csv", "e3_metrics_p8.csv",
    ]
    table_files = ["e3_per_channel_metrics.document"]
    hashes = {f"data/{n}": ec.sha256_file(ec.DATA_DIR / n) for n in data_files}
    hashes.update({f"tables/{n}": ec.sha256_file(ec.TABLES_DIR / n)
                   for n in table_files})
    results_hash = hashlib.sha256(json.dumps(
        {"params": ec.params_record(), "files": hashes},
        sort_keys=True).encode()).hexdigest()

    s16 = e2["p16"]["summary"]
    s8 = e2["p8"]["summary"]
    pm, pc = ec.PARAMS["p_main"], ec.PARAMS["p_control"]

    L: list[str] = []
    L.append("# WDM results_e123.md — Phase 2 实验 E1–E3 结果汇总\n")
    L.append("> E1 逐信道可逆性（正式记录）；E2 跨信道密码隔离（核心新实验）；")
    L.append("> E3 逐信道指标表。本文件由 `make_results_e123.py` 从 "
             "`data/*.json` 重新生成，不含时钟字段，")
    L.append("> 连续两次运行应逐比特一致（以结果哈希验证）。"
             "Phase 1 门禁记录见 `results_summary.md`（本流程不改动它）。\n")

    L.append("## 环境版本 Environment\n")
    for k, v in e1["env"].items():
        L.append(f"- {k}: `{v}`")
    L.append("\n## 参数 Parameters（wdm_config.PARAMS）\n")
    L.append("```json")
    L.append(json.dumps(e1["params"], indent=2))
    L.append("```")

    # ---- E1
    L.append(f"\n## E1 逐信道可逆性（p={pm} 主配置 + p={pc} 对照）\n")
    L.append("| ch | f (THz) | image | p=16 bit errors | p=8 bit errors "
             "| reversible |")
    L.append("|---|---|---|---|---|---|")
    for c in range(ec.PARAMS["channels"]):
        r16 = e1["records"][f"p{pm}"][c]
        r8 = e1["records"][f"p{pc}"][c]
        ok = "YES" if r16["reversible"] and r8["reversible"] else "NO"
        L.append(f"| {c} | {r16['frequency_thz']:.2f} | {r16['image']} | "
                 f"{r16['bit_errors']} | {r8['bit_errors']} | {ok} |")
    s = e1["summary"]
    L.append(f"\n- 总计：16 次往返（8 信道 × 2 精度），pixel mismatches = "
             f"**{s['total_pixel_mismatches']}**，bit errors = "
             f"**{s['total_bit_errors']}**，门禁 gate_all_zero = "
             f"**{s['gate_all_zero']}**")
    L.append(f"- 记录：`data/e1_reversibility.json` "
             f"(SHA256 `{hashes['data/e1_reversibility.json'][:16]}…`)")

    # ---- E2
    L.append(f"\n## E2 跨信道密码隔离（p={pm} 全量 56 对 + p={pc} 抽样 8 对）\n")
    L.append("威胁模型：持信道 j 全部解密件（K_j 派生的 S-Box/置乱/密钥流）"
             "强行解密信道 i 密文，输出应对随机（像素一致率期望 "
             f"100/256 = {EXPECTED:.6f}%）。\n")
    L.append(f"### 主配置 p={pm}（8×8 全矩阵）\n")
    L.append(f"- 对角（正确密钥）一致率：**全部 100%**（min = "
             f"{s16['diag_agreement_min']}%）")
    L.append(f"- 非对角像素一致率（56 对）：min = **{s16['agreement_pct_min']:.4f}%**，"
             f"mean = **{s16['agreement_pct_mean']:.4f}%**，"
             f"max = **{s16['agreement_pct_max']:.4f}%**"
             f"（std {s16['agreement_pct_std']:.4f}，随机期望 {EXPECTED:.4f}%）")
    L.append(f"- 错误解密输出 χ²：min/mean/max = {s16['chi2_min']:.1f} / "
             f"**{s16['chi2_mean']:.1f}** / {s16['chi2_max']:.1f}"
             f"（近似均匀 ≈255）；正确解密输出（=明文）χ² 均值 = "
             f"**{s16['chi2_correct_decrypt_mean']:.1f}**（明文远离均匀，"
             "对比悬殊 → 错误解密不泄露明文直方图结构）")
    L.append(f"- 错误解密输出：熵均值 {s16['entropy_mean']:.4f} bit，"
             f"|r|_max（H/V/D 采样相关）= {s16['abs_corr_max']:.4f}")
    L.append(f"\n### 对照 p={pc}（抽样 "
             f"{len(e2['p8']['sampled_pairs'])} 对）\n")
    L.append(f"- 像素一致率 min/mean/max = {s8['agreement_pct_min']:.4f}% / "
             f"**{s8['agreement_pct_mean']:.4f}%** / "
             f"{s8['agreement_pct_max']:.4f}%")
    L.append(f"- 错误解密输出 χ² 均值 {s8['chi2_mean']:.1f}；"
             f"抽样对 (cipher→key)：`{e2['p8']['sampled_pairs']}`")
    L.append("\n### 图数据\n")
    L.append("- 8×8 隔离矩阵（对角 100，非对角像素一致率 %）："
             "`data/e2_isolation_matrix_p16.csv` "
             f"(SHA256 `{hashes['data/e2_isolation_matrix_p16.csv'][:16]}…`)；"
             "同步存于 `e2_isolation.json:.p16.matrix_agreement_pct`")
    L.append("- 逐对明细：`data/e2_isolation_pairs_p16.csv`、"
             "`data/e2_isolation_pairs_p8.csv`")

    # ---- E3
    L.append(f"\n## E3 逐信道指标表（p={pm} 主表 + p={pc} 对照表）\n")
    L.append(f"**主表 p={pm}：**\n")
    L.append("| ch | image | H(C) | χ² | rH | rV | rD | NPCR% | UACI% |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for r in e3["p16"]:
        L.append(f"| {r['channel']} | {r['image']} | {r['entropy_cipher']:.4f} "
                 f"| {r['chi2_cipher']:.1f} | {r['corr_h']:+.4f} "
                 f"| {r['corr_v']:+.4f} | {r['corr_d']:+.4f} "
                 f"| {r['npcr_mean']:.4f} | {r['uaci_mean']:.4f} |")
    L.append(f"\n**对照表 p={pc}：**\n")
    L.append("| ch | image | H(C) | χ² | rH | rV | rD | NPCR% | UACI% |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for r in e3["p8"]:
        L.append(f"| {r['channel']} | {r['image']} | {r['entropy_cipher']:.4f} "
                 f"| {r['chi2_cipher']:.1f} | {r['corr_h']:+.4f} "
                 f"| {r['corr_v']:+.4f} | {r['corr_d']:+.4f} "
                 f"| {r['npcr_mean']:.4f} | {r['uaci_mean']:.4f} |")
    L.append("\n- NPCR/UACI：每信道 3 次单像素（1-LSB）翻转均值，翻转位置由 "
             "`global_seed` 域分离派生（`e3-npcr-p16` / `e3-npcr-p8`）；")
    L.append("- 相关性：每方向 5000 随机相邻点对，采样种子 `e3-corr`（同为 "
             "`global_seed` 派生）。")
    L.append(f"\n### LaTeX 表格片段\n")
    L.append("- `tables/e3_per_channel_metrics.document`（booktabs，两个 table "
             "环境：`tab:e3_per_channel_p16` / `tab:e3_per_channel_p8`，"
             f"可直接 \\input；SHA256 "
             f"`{hashes['tables/e3_per_channel_metrics.document'][:16]}…`）")
    L.append("- CSV：`data/e3_metrics_p16.csv`、`data/e3_metrics_p8.csv`")

    # ---- hashes
    L.append("\n## 文件 SHA256\n")
    for name, h in hashes.items():
        L.append(f"- `{name}`: `{h}`")
    L.append(f"\n## 结果哈希\n\n- results hash (params+file hashes, SHA256): "
             f"`{results_hash}`\n")

    out = ec.WDM_DIR / "results_e123.md"
    digest = ec.write_text(out, "\n".join(L))
    print(f"summary -> {out}  sha256={digest}")
    print(f"results hash: {results_hash}")


if __name__ == "__main__":
    sys.exit(main())
