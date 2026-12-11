# WDM results_e123.md — Phase 2 实验 E1–E3 结果汇总

> E1 逐信道可逆性（正式记录）；E2 跨信道密码隔离（核心新实验）；
> E3 逐信道指标表。本文件由 `make_results_e123.py` 从 `data/*.json` 重新生成，不含时钟字段，
> 连续两次运行应逐比特一致（以结果哈希验证）。Phase 1 门禁记录见 `results_summary.md`（本流程不改动它）。

## 环境版本 Environment

- PIL: `10.3.0`
- numpy: `2.2.3`
- platform: `Linux-6.12.41-amd64-desktop-rolling-x86_64-with-glibc2.38`
- python: `3.12.11`

## 参数 Parameters（wdm_config.PARAMS）

```json
{
  "channels": 8,
  "corr_pairs": 5000,
  "delta_max": 10,
  "global_seed": 20260914,
  "images": [
    "lena",
    "baboon",
    "peppers",
    "airplane",
    "sailboat",
    "splash",
    "house",
    "couple"
  ],
  "itu_base_thz": 193.1,
  "itu_step_thz": 0.05,
  "key_hex": "2b7e151628aed2a6abf7158809cf4f3c",
  "npcr_flips": 3,
  "p_control": 8,
  "p_main": 16,
  "q_control": 251,
  "q_main": 65521,
  "r_max": 0.95,
  "r_min": 0.05
}
```

## E1 逐信道可逆性（p=16 主配置 + p=8 对照）

| ch | f (THz) | image | p=16 bit errors | p=8 bit errors | reversible |
|---|---|---|---|---|---|
| 0 | 193.10 | lena | 0 | 0 | YES |
| 1 | 193.15 | baboon | 0 | 0 | YES |
| 2 | 193.20 | peppers | 0 | 0 | YES |
| 3 | 193.25 | airplane | 0 | 0 | YES |
| 4 | 193.30 | sailboat | 0 | 0 | YES |
| 5 | 193.35 | splash | 0 | 0 | YES |
| 6 | 193.40 | house | 0 | 0 | YES |
| 7 | 193.45 | couple | 0 | 0 | YES |

- 总计：16 次往返（8 信道 × 2 精度），pixel mismatches = **0**，bit errors = **0**，门禁 gate_all_zero = **True**
- 记录：`data/e1_reversibility.json` (SHA256 `b48473f48ce446da…`)

## E2 跨信道密码隔离（p=16 全量 56 对 + p=8 抽样 8 对）

威胁模型：持信道 j 全部解密件（K_j 派生的 S-Box/置乱/密钥流）强行解密信道 i 密文，输出应对随机（像素一致率期望 100/256 = 0.390625%）。

### 主配置 p=16（8×8 全矩阵）

- 对角（正确密钥）一致率：**全部 100%**（min = 100.0%）
- 非对角像素一致率（56 对）：min = **0.3433%**，mean = **0.3902%**，max = **0.4410%**（std 0.0214，随机期望 0.3906%）
- 错误解密输出 χ²：min/mean/max = 206.7 / **257.9** / 316.5（近似均匀 ≈255）；正确解密输出（=明文）χ² 均值 = **75081.9**（明文远离均匀，对比悬殊 → 错误解密不泄露明文直方图结构）
- 错误解密输出：熵均值 7.9972 bit，|r|_max（H/V/D 采样相关）= 0.0488

### 对照 p=8（抽样 8 对）

- 像素一致率 min/mean/max = 0.3479% / **0.3864%** / 0.4242%
- 错误解密输出 χ² 均值 254.2；抽样对 (cipher→key)：`[[0, 4], [2, 5], [3, 0], [3, 5], [3, 6], [5, 0], [5, 1], [6, 0]]`

### 图数据

- 8×8 隔离矩阵（对角 100，非对角像素一致率 %）：`data/e2_isolation_matrix_p16.csv` (SHA256 `529895f034c2d16c…`)；同步存于 `e2_isolation.json:.p16.matrix_agreement_pct`
- 逐对明细：`data/e2_isolation_pairs_p16.csv`、`data/e2_isolation_pairs_p8.csv`

## E3 逐信道指标表（p=16 主表 + p=8 对照表）

**主表 p=16：**

| ch | image | H(C) | χ² | rH | rV | rD | NPCR% | UACI% |
|---|---|---|---|---|---|---|---|---|
| 0 | lena | 7.9972 | 255.1 | +0.0038 | +0.0028 | +0.0092 | 99.6501 | 33.5435 |
| 1 | baboon | 7.9973 | 246.9 | +0.0002 | -0.0023 | -0.0006 | 99.6450 | 33.3898 |
| 2 | peppers | 7.9969 | 281.0 | -0.0006 | -0.0084 | -0.0104 | 99.5651 | 33.3511 |
| 3 | airplane | 7.9971 | 259.8 | +0.0110 | -0.0038 | +0.0028 | 99.6653 | 33.5871 |
| 4 | sailboat | 7.9973 | 247.7 | -0.0171 | +0.0201 | -0.0041 | 99.6206 | 33.2552 |
| 5 | splash | 7.9974 | 238.0 | +0.0159 | -0.0046 | -0.0037 | 99.4843 | 33.1039 |
| 6 | house | 7.9973 | 243.2 | -0.0025 | +0.0103 | -0.0075 | 99.6312 | 33.6046 |
| 7 | couple | 7.9974 | 237.6 | +0.0319 | -0.0135 | +0.0343 | 99.6160 | 33.4184 |

**对照表 p=8：**

| ch | image | H(C) | χ² | rH | rV | rD | NPCR% | UACI% |
|---|---|---|---|---|---|---|---|---|
| 0 | lena | 7.9974 | 235.2 | +0.0009 | +0.0086 | -0.0241 | 99.6206 | 33.6117 |
| 1 | baboon | 7.9971 | 267.2 | -0.0277 | +0.0002 | -0.0043 | 99.6267 | 33.4650 |
| 2 | peppers | 7.9974 | 233.4 | -0.0038 | -0.0068 | +0.0096 | 99.6536 | 33.2484 |
| 3 | airplane | 7.9970 | 268.4 | +0.0046 | -0.0020 | -0.0027 | 99.5753 | 33.4787 |
| 4 | sailboat | 7.9970 | 269.5 | +0.0084 | +0.0030 | -0.0089 | 99.5962 | 33.4266 |
| 5 | splash | 7.9972 | 252.4 | -0.0123 | -0.0046 | -0.0053 | 99.5595 | 33.7505 |
| 6 | house | 7.9970 | 275.9 | +0.0047 | -0.0009 | -0.0107 | 99.5804 | 33.3425 |
| 7 | couple | 7.9974 | 235.7 | -0.0144 | +0.0108 | +0.0153 | 99.6567 | 33.4649 |

- NPCR/UACI：每信道 3 次单像素（1-LSB）翻转均值，翻转位置由 `global_seed` 域分离派生（`e3-npcr-p16` / `e3-npcr-p8`）；
- 相关性：每方向 5000 随机相邻点对，采样种子 `e3-corr`（同为 `global_seed` 派生）。

### LaTeX 表格片段

- `tables/e3_per_channel_metrics.tex`（booktabs，两个 table 环境：`tab:e3_per_channel_p16` / `tab:e3_per_channel_p8`，可直接 \input；SHA256 `701cb1e5e85105f3…`）
- CSV：`data/e3_metrics_p16.csv`、`data/e3_metrics_p8.csv`

## 文件 SHA256

- `data/e1_reversibility.json`: `b48473f48ce446da4d1282afd1289647762bcef464b49ae913f4b47ccd3fd5fb`
- `data/e2_isolation.json`: `777559382d7ebd0bfaae7e5531a12297b3ba476e83b751ae00ec8fbd0244f1d9`
- `data/e2_isolation_matrix_p16.csv`: `529895f034c2d16c73c9d3d18fa4d06a1c00687a1aa1752b34a8b10de75e578e`
- `data/e2_isolation_pairs_p16.csv`: `e3267333ce320a293688e7b574daa10a9662c8d2fe9205cf17345dc495b2f144`
- `data/e2_isolation_pairs_p8.csv`: `9b29be22a85606b9bf35719676234d2766a9ca0a7d7d3cbc8cd0225928e5c4fa`
- `data/e3_metrics.json`: `9d37d7f4f6ce0c0802375413b1b23cef15d2c7b2155e0167323c74e34f472758`
- `data/e3_metrics_p16.csv`: `1996da747dad27f43f3f3cee1d0d71962c7ca8fb15d8e9bfd33feef666282eae`
- `data/e3_metrics_p8.csv`: `4d9f8d6347ff91e4cf6b0e2c3130fce3f81150abe783188a439690377c49704c`
- `tables/e3_per_channel_metrics.tex`: `701cb1e5e85105f368097a0f509156299cde017c68871a4f10068dc2e483dc20`

## 结果哈希

- results hash (params+file hashes, SHA256): `2b56b4006162510972de890820f6cab66ed609c2df6085fac1039798150b82d9`
