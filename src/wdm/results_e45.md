# E4 results_e45.md — S-Box 池消耗演示（WDM 多信道）

> 门禁：每信道 distinct == generated（零重复），且主测试 8 信道并集、全行级 2 信道并集均无碰撞。本文件含运行信息（耗时/速率），该部分不参与结果哈希；连续两次运行结果哈希与 distinct 计数必须一致。

> 门禁结果: **PASS（零重复）**

## 环境版本 Environment

- python: `3.12.11`
- numpy: `2.2.3`
- platform: `Linux-6.12.41-amd64-desktop-rolling-x86_64-with-glibc2.38`

## 参数 Parameters

```json
{
  "channels": 8,
  "itu_base_thz": 193.1,
  "itu_step_thz": 0.05,
  "key_hex": "2b7e151628aed2a6abf7158809cf4f3c",
  "global_seed": 20260914,
  "p_main": 16,
  "p_control": 8,
  "r_min": 0.05,
  "r_max": 0.95,
  "delta_max": 10,
  "corr_pairs": 5000,
  "npcr_flips": 3,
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
  "q_main": 65521,
  "e4": {
    "frames_T": 1000,
    "fallback_T": 1000,
    "time_budget_s": 5400,
    "sample_rows": [
      0,
      85,
      170
    ],
    "rate_probe_n": 30,
    "rowlevel_channels": [
      0,
      7
    ],
    "rowlevel_frames": 100,
    "rows_per_frame": 256,
    "max_workers": 8,
    "chosen_T": 1000
  }
}
```

## 运行信息（不参与结果哈希）

- 实测生成速率（p=16 流，探测 30 个）: **4.3 S-Box/s**
- T 决策：主测试预计 5620s > 预算 5400s → T = 1000（按归档配置强制 T=1000）
- 耗时：主测试 845.2s，全行级 4348.7s，总计 5201.0s（并行 workers=8）
- 总生成数（主测试+全行级）: 75200

## 主测试：帧首 + 抽样行（每帧行 [0, 85, 170]，T=1000 帧 × 8 信道，p=16）

| ch | generated | distinct | repeats | tries min/median/mean/max | δ_S max | Δ_S min | candidates min/med/mean/max | registry SHA256 |
|---|---|---|---|---|---|---|
| 0 | 3000 | 3000 | 0 | 1/94.0/141.15/1125 | 10 | 3 | 1/1.0/1.32/6 | `36319ea9fb5fe68f…` |
| 1 | 3000 | 3000 | 0 | 1/97.0/141.34/1069 | 10 | 3 | 1/1.0/1.32/6 | `949cfa082c50b9d8…` |
| 2 | 3000 | 3000 | 0 | 1/96.0/141.56/1058 | 10 | 3 | 1/1.0/1.32/6 | `971c5436700d0dd5…` |
| 3 | 3000 | 3000 | 0 | 1/101.0/144.81/1258 | 10 | 3 | 1/1.0/1.33/7 | `7a417dadade11a53…` |
| 4 | 3000 | 3000 | 0 | 1/97.0/140.68/1643 | 10 | 3 | 1/1.0/1.32/9 | `8601960b7cedd1ce…` |
| 5 | 3000 | 3000 | 0 | 1/97.0/141.23/1309 | 10 | 3 | 1/1.0/1.32/7 | `96041a559fd6d960…` |
| 6 | 3000 | 3000 | 0 | 1/97.5/142.65/1110 | 10 | 3 | 1/1.0/1.33/6 | `8d3c6fadcf3cad61…` |
| 7 | 3000 | 3000 | 0 | 1/97.0/138.62/1090 | 10 | 3 | 1/1.0/1.31/6 | `c9aa1fac0101af11…` |

- 8 信道并集 distinct / 总生成: **24000 / 24000**（100% 无重复（含跨信道））

## 全行级抽样（信道 [0, 7] × 100 帧 × 256 行）

| ch | generated | distinct | repeats | tries min/median/mean/max | δ_S max | Δ_S min | candidates min/med/mean/max | registry SHA256 |
|---|---|---|---|---|---|---|
| 0 | 25600 | 25600 | 0 | 1/98.0/141.42/1355 | 10 | 3 | 1/1.0/1.32/7 | `fb4625cb7356e16e…` |
| 7 | 25600 | 25600 | 0 | 1/98.0/141.57/1231 | 10 | 3 | 1/1.0/1.32/7 | `7b7c28da373f4fab…` |

- 2 信道并集 distinct / 总生成: **51200 / 51200**（100% 无重复（含跨信道））
- 单信道 25,600 个连续生成 S-Box 零重复，验证大规模 S-Box 池的批量供给能力。

## 筛选尝试次数分布（全部生成样本）

- 样本数: 75200
- min / median / mean / max = **1 / 98.0 / 141.50 / 1643**
- δ_S 最大值观测: 10（筛选阈值 delta_max=10）
- Δ_S 最小值观测: 3（合取筛选 Delta_S>2 生效证据）
- 每交付 S-Box 消耗候选数 min/median/mean/max: 1/1.0/1.32/9（候选触顶 max_tries=200 即重抽候选）

## 图数据 CSV（帧序号 vs 累计 distinct 数）

- `data/e4_pool_consumption.csv` — 8 信道 × 1000 帧（帧首+抽样行流），SHA256 `751b961a9857623aab191ce6a8b3fa1e3ed84af3a2599e0f2dc4f2cbb2a54b08`
- `data/e4_rowlevel_consumption.csv` — 2 信道 × 100 帧（全 256 行流），SHA256 `6a2d30ab182084f0dfbaa64341cfa9e0f8af5eedfa40a6589398d0b8eebbe0e5`

## 结果哈希

- results hash (params+results, SHA256): `0d72e74b63f2cdb13860a066b2def83a7bc3cc0964c5aa09caa9161abb91ab91`
