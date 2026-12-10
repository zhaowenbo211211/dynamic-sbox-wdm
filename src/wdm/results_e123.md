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
- 记录：`data/e1_reversibility.json` (SHA256 `d439092aae777af2…`)

## E2 跨信道密码隔离（p=16 全量 56 对 + p=8 抽样 8 对）

威胁模型：持信道 j 全部解密件（K_j 派生的 S-Box/置乱/密钥流）强行解密信道 i 密文，输出应对随机（像素一致率期望 100/256 = 0.390625%）。

### 主配置 p=16（8×8 全矩阵）

- 对角（正确密钥）一致率：**全部 100%**（min = 100.0%）
- 非对角像素一致率（56 对）：min = **0.3494%**，mean = **0.3886%**，max = **0.4440%**（std 0.0220，随机期望 0.3906%）
- 错误解密输出 χ²：min/mean/max = 189.1 / **249.9** / 292.9（近似均匀 ≈255）；正确解密输出（=明文）χ² 均值 = **75081.9**（明文远离均匀，对比悬殊 → 错误解密不泄露明文直方图结构）
- 错误解密输出：熵均值 7.9972 bit，|r|_max（H/V/D 采样相关）= 0.0469

### 对照 p=8（抽样 8 对）

- 像素一致率 min/mean/max = 0.3616% / **0.3902%** / 0.4166%
- 错误解密输出 χ² 均值 253.0；抽样对 (cipher→key)：`[[0, 4], [2, 5], [3, 0], [3, 5], [3, 6], [5, 0], [5, 1], [6, 0]]`

### 图数据

- 8×8 隔离矩阵（对角 100，非对角像素一致率 %）：`data/e2_isolation_matrix_p16.csv` (SHA256 `12104e1bc2d0e17c…`)；同步存于 `e2_isolation.json:.p16.matrix_agreement_pct`
- 逐对明细：`data/e2_isolation_pairs_p16.csv`、`data/e2_isolation_pairs_p8.csv`

## E3 逐信道指标表（p=16 主表 + p=8 对照表）

**主表 p=16：**

| ch | image | H(C) | χ² | rH | rV | rD | NPCR% | UACI% |
|---|---|---|---|---|---|---|---|---|
| 0 | lena | 7.9976 | 219.2 | +0.0056 | +0.0221 | -0.0028 | 99.6399 | 33.5018 |
| 1 | baboon | 7.9973 | 244.8 | +0.0008 | +0.0136 | -0.0005 | 99.6119 | 33.4428 |
| 2 | peppers | 7.9974 | 234.5 | +0.0267 | -0.0003 | +0.0142 | 99.6078 | 33.5454 |
| 3 | airplane | 7.9974 | 237.2 | +0.0042 | -0.0098 | +0.0118 | 99.6190 | 33.5320 |
| 4 | sailboat | 7.9974 | 238.7 | -0.0053 | +0.0005 | -0.0105 | 99.6307 | 33.4645 |
| 5 | splash | 7.9968 | 290.8 | -0.0144 | -0.0041 | +0.0033 | 99.6023 | 33.4994 |
| 6 | house | 7.9971 | 265.8 | +0.0041 | -0.0013 | -0.0013 | 99.6465 | 33.3501 |
| 7 | couple | 7.9977 | 212.5 | -0.0111 | -0.0144 | +0.0030 | 99.5829 | 33.5154 |

**对照表 p=8：**

| ch | image | H(C) | χ² | rH | rV | rD | NPCR% | UACI% |
|---|---|---|---|---|---|---|---|---|
| 0 | lena | 7.9969 | 277.3 | +0.0101 | +0.0030 | +0.0103 | 99.6007 | 33.5820 |
| 1 | baboon | 7.9970 | 270.7 | -0.0054 | -0.0094 | -0.0038 | 99.5153 | 33.2644 |
| 2 | peppers | 7.9967 | 296.2 | +0.0071 | -0.0253 | -0.0068 | 99.5249 | 33.6898 |
| 3 | airplane | 7.9968 | 286.6 | -0.0007 | +0.0009 | +0.0188 | 99.5850 | 33.3790 |
| 4 | sailboat | 7.9974 | 236.5 | -0.0042 | +0.0058 | +0.0211 | 99.6780 | 33.2889 |
| 5 | splash | 7.9970 | 273.3 | +0.0104 | -0.0075 | +0.0041 | 99.6099 | 33.5070 |
| 6 | house | 7.9968 | 286.3 | -0.0159 | +0.0212 | +0.0038 | 99.6226 | 33.4232 |
| 7 | couple | 7.9971 | 261.1 | +0.0131 | -0.0061 | +0.0030 | 99.5987 | 33.2695 |

- NPCR/UACI：每信道 3 次单像素（1-LSB）翻转均值，翻转位置由 `global_seed` 域分离派生（`e3-npcr-p16` / `e3-npcr-p8`）；
- 相关性：每方向 5000 随机相邻点对，采样种子 `e3-corr`（同为 `global_seed` 派生）。


- CSV：`data/e3_metrics_p16.csv`、`data/e3_metrics_p8.csv`

## 文件 SHA256

- `data/e1_reversibility.json`: `d439092aae777af2025cc8379b5c0ecf11c92a755b200e78ce6320a7598023cd`
- `data/e2_isolation.json`: `adacb64f668b719bb5ce3dd66d47d8cde49bbc5f36af36559070d8f4654b369b`
- `data/e2_isolation_matrix_p16.csv`: `12104e1bc2d0e17c48abf7c2e04cab0f873d79e2b6334b0e9a624b3223b8d7f1`
- `data/e2_isolation_pairs_p16.csv`: `18edc3f9806fc7fc338c764b545e8d571edf11a6e7f8ac0ed34f70bd874f0c5b`
- `data/e2_isolation_pairs_p8.csv`: `4343e2facd8c0f66321db6793b8da28996def34702cf5c9b63664378cbccc482`
- `data/e3_metrics.json`: `a6ed020c072d416935d10005b54a0ba57c410d651a14dffaa5573672b226ec2e`
- `data/e3_metrics_p16.csv`: `c3081d4ca64a0a6f613b9d23abe69ac0fb135343c895c9cbdf02b9c8cd29d35a`
- `data/e3_metrics_p8.csv`: `111916f50de701a4c5b3957ff56b32d98fe93ea4966d3d5a7852145b9c6432ef`

## 结果哈希

- results hash (params+file hashes, SHA256): `85198e2982d007b9ccf3cbbecea455f0ddbe84fd3c7240ca242708c33a74e385`
