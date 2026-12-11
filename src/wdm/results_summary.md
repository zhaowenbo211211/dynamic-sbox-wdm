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
| 0 | lena | 7.4419 | 7.9972 | 255.1 | 99.6195 | 33.5113 | 1/145.47/816 | YES |
| 1 | baboon | 7.2542 | 7.9973 | 246.9 | 99.5616 | 33.5988 | 1/127.84/739 | YES |
| 2 | peppers | 7.5879 | 7.9969 | 281.0 | 99.6343 | 33.4080 | 1/126.34/747 | YES |
| 3 | airplane | 6.7424 | 7.9971 | 259.8 | 99.5804 | 33.3642 | 1/134.70/951 | YES |
| 4 | sailboat | 7.4626 | 7.9973 | 247.7 | 99.5336 | 33.5513 | 1/142.82/1643 | YES |
| 5 | splash | 7.2557 | 7.9974 | 238.0 | 99.5967 | 33.6253 | 1/149.00/1060 | YES |
| 6 | house | 7.2416 | 7.9973 | 243.2 | 99.6160 | 33.5959 | 1/147.42/764 | YES |
| 7 | couple | 7.1839 | 7.9974 | 237.6 | 99.6124 | 33.4206 | 1/131.41/829 | YES |

### 诊断与密文哈希（p=16）

| ch | bit errors | PRNG8 guard | weak-key events | cipher SHA256 |
|---|---|---|---|---|
| 0 | 0 | 0 | 1 | `b3efe059cb1ce191…` |
| 1 | 0 | 0 | 27 | `95a2af9f6f4315d9…` |
| 2 | 0 | 0 | 0 | `6083f2b5cc4a512b…` |
| 3 | 0 | 0 | 0 | `6d2bebc1ec6e1fab…` |
| 4 | 0 | 0 | 0 | `ffa6a9232e69680d…` |
| 5 | 0 | 0 | 1319 | `9b9b2386d45e33b6…` |
| 6 | 0 | 0 | 2941 | `c5b679f34a04734c…` |
| 7 | 0 | 0 | 0 | `d4ae1ef7f5f03354…` |

## 对照 p=8 可逆性

| ch | image | bit errors | reversible | cipher SHA256 |
|---|---|---|---|---|
| 0 | lena | 0 | YES | `22a34b1a857900ff…` |
| 1 | baboon | 0 | YES | `eafdb16a54d3a040…` |
| 2 | peppers | 0 | YES | `b48639a26ccb7841…` |
| 3 | airplane | 0 | YES | `e61b34132661d744…` |
| 4 | sailboat | 0 | YES | `fefaa4a58b75118b…` |
| 5 | splash | 0 | YES | `fcd9c8e068fa54a6…` |
| 6 | house | 0 | YES | `8edbe153eacee891…` |
| 7 | couple | 0 | YES | `a6a558d3f83720e9…` |

## 结果哈希

- results hash (params+records, SHA256): `3aa1fef48134e357d864c1ad36efc8dde9457061eae6ac9e30df4a14c716c550`
