# WDM results_summary.md — 多信道（C=8）实验结果汇总

> Phase 1 门禁：p=16 与 p=8 下 8 信道加解密往返全部零误码；
> 本文件不含任何时钟字段，连续两次运行应逐比特一致（以结果哈希验证）。

## 环境版本 Environment

- python: `3.12.11`
- numpy: `2.2.3`
- PIL: `10.3.0`
- platform: `Linux-6.12.41-amd64-desktop-rolling-x86_64-with-glibc2.38`

## 参数 Parameters（wdm_config.PARAMS）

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
  "q_control": 251
}
```

## 信道规划（ITU 频率表）与子密钥

| ch | f (THz) | 载荷图 | K_c (SHA-256(K‖c)[0:16]) |
|---|---|---|---|
| 0 | 193.10 | lena | `f40e6f420700b20be29fa2d874bb9095` |
| 1 | 193.15 | baboon | `3b0069708194dca8c72a1b25955ab6f0` |
| 2 | 193.20 | peppers | `68c3a3276f0a28fa1eece7123e99c522` |
| 3 | 193.25 | airplane | `2711303ed6fa58a75fc37a9239570014` |
| 4 | 193.30 | sailboat | `aa296fd7dcc0be534bea25d411e055d0` |
| 5 | 193.35 | splash | `316511cb35b11a67ba8f9943ab098838` |
| 6 | 193.40 | house | `343b7ad0c0aa710d5dff2bb6e9a0d5dd` |
| 7 | 193.45 | couple | `4114901c8d77d44930a088561d0d7f76` |

## 载荷图像 SHA256

- lena_256.png: `73ffe0f01f8fbbaa819db8140cdd62cbdbbbf4e7d11885be6b41e2d01ca231f5`
- baboon_256.png: `a0eb771e0cb687d8fdbac792ac0a9209f68ad9a58d6dd793c73508c737390b10`
- peppers_256.png: `1c981387698b1e88e2719146c007dfb10fbefaf08247160be5c5618311ddc673`
- airplane_256.png: `421be4d4ed400cd97875215fc27ea9f383ef6c7179e7e83d19d8dada2a01a98f`
- sailboat_256.png: `278a230f5344b669dda4ad99e1d5fd416dc853bea39d3d3a0c27059c65c1053d`
- splash_256.png: `c9f7aa8c769dffa4a1b010502b2467bd8bcef6efe4e46fb25ad6c65fd4cceaeb`
- house_256.png: `a95cdd7a731df2c5efab801bd3f5ad837042f7f8c4839d43bb8a8ba1fe835e77`
- couple_256.png: `a5326868ce014636baee2a075b693b3aa8ee583a30ce2e2da11ef612bf79104e`
（来源：新图见 `SOURCES.md`，既有 3 张见 `../images/SOURCES.md`）

## 主配置 p=16 每信道指标

| ch | image | entropy plain | entropy cipher | χ² cipher | NPCR% | UACI% | S-Box tries min/mean/max | reversible |
|---|---|---|---|---|---|---|---|---|
| 0 | lena | 7.4419 | 7.9976 | 219.2 | 99.6373 | 33.4988 | 2/124.92/630 | YES |
| 1 | baboon | 7.2542 | 7.9973 | 244.8 | 99.5722 | 33.5299 | 1/139.29/695 | YES |
| 2 | peppers | 7.5879 | 7.9974 | 234.5 | 99.5977 | 33.2515 | 1/146.76/1015 | YES |
| 3 | airplane | 6.7424 | 7.9974 | 237.2 | 99.6068 | 33.5316 | 1/138.74/608 | YES |
| 4 | sailboat | 7.4626 | 7.9974 | 238.7 | 99.5539 | 33.2140 | 1/130.16/899 | YES |
| 5 | splash | 7.2557 | 7.9968 | 290.8 | 99.6343 | 33.3653 | 1/131.71/753 | YES |
| 6 | house | 7.2416 | 7.9971 | 265.8 | 99.5621 | 33.3407 | 3/145.96/713 | YES |
| 7 | couple | 7.1839 | 7.9977 | 212.5 | 99.6226 | 33.6261 | 1/152.06/959 | YES |

### 诊断与密文哈希（p=16）

| ch | bit errors | PRNG8 guard | weak-key events | cipher SHA256 |
|---|---|---|---|---|
| 0 | 0 | 0 | 1 | `0caf53cd0ccf2fc4…` |
| 1 | 0 | 0 | 27 | `3ceffdaa8c122618…` |
| 2 | 0 | 0 | 0 | `784a73f54988f72e…` |
| 3 | 0 | 0 | 0 | `6cee38958226080f…` |
| 4 | 0 | 0 | 0 | `8e52d0b67e322884…` |
| 5 | 0 | 0 | 1172 | `63b057639461158b…` |
| 6 | 0 | 0 | 2868 | `79298d6322184e00…` |
| 7 | 0 | 0 | 0 | `d5c38ccc33b5d05c…` |

## 对照 p=8 可逆性

| ch | image | bit errors | reversible | cipher SHA256 |
|---|---|---|---|---|
| 0 | lena | 0 | YES | `1642449cf307fd84…` |
| 1 | baboon | 0 | YES | `793447214993dd48…` |
| 2 | peppers | 0 | YES | `ea24c716272d8783…` |
| 3 | airplane | 0 | YES | `3275b15aab851258…` |
| 4 | sailboat | 0 | YES | `878e5fe4373cc48e…` |
| 5 | splash | 0 | YES | `c0364406eebea552…` |
| 6 | house | 0 | YES | `0b984b1c1c39e43a…` |
| 7 | couple | 0 | YES | `2c58f42146c354bf…` |

## 结果哈希

- results hash (params+records, SHA256): `37efeca737dd56c612199f35c8045c9b5e1f526d56d0a33b6408cb9a865da608`
