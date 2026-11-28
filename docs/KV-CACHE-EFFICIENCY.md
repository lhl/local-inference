# KV cache efficiency

Snapshot: 2026-11-29. Track how much key/value (KV) cache and other per-sequence state local inference models use as context grows. Use the [comparison](#kv-growth-by-model) for sizing, the [runtime reports](#runtime-memory-reports) for engine-specific overhead, and the [96 GB fit estimates](#96-gb-fit--local-candidates) for a first-pass capacity check. This is a working reference, not a set of reproduced benchmarks. Checkpoint links point to moving branches unless pinned; local notes cited below are outside this repo.

## How to read the table

- **Params:** `8B` is dense; `8B-A1B` is a mixture of experts (MoE) with 8B total and 1B active per token.
- **KiB/tok:** long-context growth in the listed cache format, usually a payload estimate from model configuration and an assumed engine layout. FP8 weights do not imply FP8 KV; verify the runtime recipe. Alternate FP8 figures in parentheses are estimates unless noted.
- **BF16-eq:** doubles the listed FP8 slope as a rough normalization, including any index bytes in that slope. It does not convert fixed state or predict an actual BF16 layout. Use it to compare growth at the same nominal precision and scope.
- **Bounded/seq:** known fixed state per sequence: sliding-window attention (SWA), convolution state, or recurrent state from hybrid attention layers, such as Kimi Delta Attention (KDA) or Gated DeltaNet (GDN). `Unknown` means not quantified; `≥` means only some components are included. Totals that omit state are incomplete.
- **Scope:** TP means tensor parallelism. `TP group` reports the group total assuming the counted state is sharded; `per rank` or `per GPU` reports one device. Multiply a replicated per-rank slope by the number of ranks for a group-wide comparison. Where layout is unclear, compare the specified payload, not GPU allocations.
- **256K / 1M:** estimated GiB for one sequence at the row's scope, using 262,144 and 1,048,576 tokens and adding known bounded state. `—` means outside the listed context limit or no estimate. `128K`/`131K` and `256K`/`262K` are alternate labels for the same token counts here.

## KV growth by model

| # | Model | Params | Type | KV dtype / scope | KiB/tok | BF16-eq | 256K seq | 1M seq | Bounded/seq | Max ctx | Notes |
|---:|---|---|---|---|---:|---:|---:|---:|---:|---|---|
| 1 | **DS4.1F** | 552B (+196B Engram), A8B prefill / A16B decode | MoE + CED + Engram | FP8 ds_mla + FP8 idx, per rank | **1.75** | 3.5 | 0.44 | 1.75 | 3.1 MiB | 1M | 4 KV-source layers; measured 3.36 AR / 3.59 DSpark; 890 B/token is packed FP4, not deployed. |
| 2 | **DS4 Flash** | 284B-A13B | MoE | FP8 compressed, per GPU | **5.74** | 11.49 | 1.44 | 5.75 | 2.7 MiB | 1M | 16.3 effective incl replicated SWA and grouped pages. |
| 3 | **GLM-5.3-Flash** | 320B-A18B | MoE + KDA/DSA | FP8 KDA + sparse MLA, TP group | **5.84** | 11.68 | 1.53 | 5.91 | 72.8 MiB | 1M | 6.9 FP8 / 12.4 BF16 pool. |
| 4 | **Muse Glimmer** | 30B dense | Dense | FP8, TP group | **6.5** | 13 | — | — | 39 MiB | 131K | 13 full layers; 39 MiB local state. |
| 5 | **Ling-3.0-tiny** | 7.9B-A1.3B | Hybrid MoE (KDA+MLA) | BF16, TP1 (FP8 3.38) | **6.75** | 6.75 | 1.71 | — | 19.3 MiB | 256K YaRN | 18 KDA + 6 MLA; 8.34 GiB peak at 8K FP8 on DGX Spark (vendor). |
| 6 | **Ling-3.2-air** | 124B-A5.5B | Hybrid MoE (KDA+MLA) | BF16, TP group (FP8 3.94) | **7.88** | 7.88 | 2.04 | — | 74.9 MiB | 256K | 35 KDA + 7 MLA; 124GB weights need 4x141GB. |
| 7 | **Hy4-flash** | 220B-A12B | MoE + sparse MLA | FP8 ds_mla + idx, per rank | **8.39** | 16.78 | 2.11 | 8.40 | 8.6 MiB | 1M | 12 sparse MLA + 30 SWA-512; config-derived, no local run. |
| 8 | **Ornith 1.0/1.5** | 35B-A3B | Hybrid MoE (GDN) | FP8, TP group | **10** | 20 | 2.53 | — | 31.4 MiB | 256K | 10 full + GDN; pools only. |
| 9 | **Gemma4 26B-A4B** | 26B-A4B | MoE | FP8, TP group | **10** | 20 | 2.60 | — | 100 MiB | 256K | 55.2 reported at TP2/32GiB. |
| 10 | **Ling-3.1-flash** | 560B-A25B | Hybrid MoE (KDA+MLA) | BF16, TP group (FP8 5.06) | **10.13** | 10.13 | 2.79 | 10.39 | 269.7 MiB | 1M | 63 KDA + 9 MLA; 560GB weights, not a local 96GB lane. |
| 11 | **LFM3-1.7B** | 1.7B dense | Hybrid dense (conv/SWA) | BF16, TP1 (FP8 6.0) | **12** | 12 | 3.00 | — | 3.6 MiB | 256K | 12 conv + 6 full + 6 SWA-256. |
| 12 | **Spark-X2.6-1.7B** | 1.7B dense | Dense + SWA | BF16, TP1 (FP8 7.0) | **14** | 14 | 3.52 | 14.02 | 21 MiB | 1M | 7 full + 21 SWA-512; 1M native; 1.7GB FP8 weights. |
| 13 | **Gemma4 E4B** | 4.5B eff (8B w/ emb) | Dense | BF16, TP group | **16** | 16 | — | — | 20 MiB | 131K | 21.17 reported; FP8=8 rejected. |
| 14 | **Inkling-2-Mini** | 26B-A3.5B | Looped MoE | FP8, TP1 | **16** | 32 | 4.08 | 16.08 | ≥80 MiB | 1M | SWA included; conv state not quantified. PolyStrata reports ~16.5 KiB/token. |
| 15 | **LFM2.5-24B-A2B** | 24B-A2.45B | Hybrid MoE (conv/GQA) | BF16, TP1 (FP8 10.0) | **20** | 20 | — | — | 0.5 MiB | 131K | 30 conv + 10 GQA; 131K max; 24GB FP8 weights. |
| 16 | **MIMO-V2.6** | 309B-A15B | Hybrid MoE (SWA/GA) | BF16, TP group | **22.5** | 22.5 | 5.65 | 22.52 | 24.4 MiB | 1M | 9 GA + 39 SWA-128; 11.6 marginal. |
| 17 | **Laguna-S-2.1** | 118B-A8B | MoE + SWA | FP8, TP group | **24** | 48 | 6.04 | 24.04 | 36 MiB | 1M | 12 full + 36 SWA-512; 36 MiB SWA. |
| 18 | **Qwen3.8-Flash-Next** | 125B-A6B (+51B n-gram) | Hybrid MoE (GDN+sparse) | BF16, TP group | **24** | 24 | 6.00 | — | Unknown | 262K | GDN state not quantified; 25.5 TP1 / 13.1 TP2 pool. |
| 19 | **Flint** | 40B-A2.5B | MoE + SWA | BF16, TP1 (FP8 14 unvalidated) | **28** | 28 | 7.03 | — | 35 MiB | 262K | 14 full + 35 SWA-513; FP8 KV unvalidated; 79.6GB BF16 weights. |
| 20 | **Qwen3.8-27B** | 27B dense | Dense | FP8, TP group | **32** | 64 | 8.07 | — | 75 MiB | 262K | 34 target + MTP; 75 MiB GDN/state. |
| 21 | **Inkling-2-Small** | 594B-A17B | Looped MoE | BF16, TP4 group | **32** | 32 | 8.16 | 32.16 | 160 MiB | 1M | 8 full/rank; 13.5 pool charge/rank. |
| 22 | **Agnes 3.0 Flash** | 33B dense | Dense | FP8, TP group | **36** | 72 | 9.16 | — | 162 MiB | 262K | 33B dense, not MoE; 54 delta + 18 GA. |
| 23 | **Spark-X2.6-4B** | 4B dense | Dense + SWA | BF16, TP1 (FP8 18.0) | **36** | 36 | 9.05 | 36.05 | 54 MiB | 1M | 9 full + 27 SWA-512; 1M native; 4GB FP8 weights. |
| 24 | **Ling-mini-2.0** | 16B-A1.4B | MoE | BF16, TP1 (FP8 20.0) | **40** | 40 | — | — | Unknown | 128K YaRN | All 20 layers full GQA. |
| 25 | **Hy4-preview** | 770B-A49B | MoE + sparse MLA | FP8 ds_mla + idx, per rank | **47.2** | 94.4 | 11.80 | 47.20 | Unknown | 1M | 21 full + 57 sparse; 55 AR / 71 DFly measured. |
| 26 | **Maxwell-V1-Flash** | 35B-A3B | MoE + block-sparse GQA | FP8 + MXFP6 idx, TP group | **Unverified** | — | — | — | Unknown | 512K | Config lists 3 MLP-only layers; cache layout and index allocation need confirmation. |
| 27 | **PHI4MM ASR** | 5.6B dense | Dense multimodal | FP8, TP group | **64** | 128 | — | — | Unknown | 128K | ASR lane; 5.6B. |
| 28 | **Step5 Preview** | 600B-A27B | MoE | BF16, TP group | **69** | 69 | 17.35 | 69.10 | 103.5 MiB | 1M | 23 full layers; 600B-A27B. |
| 29 | **K2-Horizon 36B-A4B** | 36B-A4B | MoE + MoVA | FP8, TP group | **96** | 192 | 24.00 | — | Unknown | 512K | MoVA; 36B-A4B. |
| 30 | **Hy3** | 295B-A21B | MoE | FP8, TP group | **160** | 320 | 40.00 | — | Unknown | 256K | GQA 8 KV; 295B-A21B. |

Rows with a numeric slope are sorted by the listed cache format, not BF16-equivalent slope or total deployment memory. For example, DS4.1F's estimated 1.75 KiB/token per rank is about 7 KiB/token across four ranks before allocator overhead. `Unverified` denotes an unresolved cache layout.

## Reconstruction — architecture and HF sources

The formulas reconstruct payload estimates where the config and layout assumptions are known. Model configs describe the architecture, not how an engine packs, shards, or allocates cache. In the derivations, `b` is bytes per cached element: 1 for FP8 or 2 for BF16. `K + V` is the per-head key-plus-value width. Fixed SWA, convolution, and recurrent state are separate from the slope.

For ordinary GQA:

```text
slope_KiB_per_token = sum(growing_layers) [ KV_heads x (K_dim + V_dim) x bytes ] / 1024
seq_GiB             = slope_KiB_per_token x context / 1,048,576 + bounded_MiB / 1024
```

For compressed MLA, replace `KV_heads x (K_dim + V_dim)` with the per-token latent width (`kv_lora_rank + qk_rope_head_dim`) and add any indexer bytes. For hybrid models, sum only the layers that grow with context; SWA and recurrent layers go into `bounded_MiB`.

| Model | HF card / config | Architecture | KV reconstruction | Production result |
|---|---|---|---|---|
| **DS4.1F** | [card](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash) / [config](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash/blob/main/config.json) | CED MoE, 552B backbone + 196B Engram. Four KV-source layers (2,8,14,20) with compress ratios 2,2,2,1; higher layers reuse the source. | `(584 B state + 132 B index) x (1/2 + 1/2 + 1/2 + 1) = 1,790 B` | 1.75 KiB/token per rank; measured 3.36 AR / 3.59 DSpark |
| **DS4 Flash** | [card](https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash) / [config](https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash/blob/main/config.json) | 284B-A13B MoE; 43 layers; compressed MLA with 21 ratio-4, 20 ratio-128, and 2 SWA-only layers. | `(21/4 + 20/128) x (512 B KV + 576 B index) = 5,882 B` under this layout assumption | 5.74 KiB/token per GPU; 16.3 effective with grouped pages |
| **GLM-5.3-Flash** | [card](https://huggingface.co/zai-org/GLM-5.3-Flash) / [config](https://huggingface.co/zai-org/GLM-5.3-Flash/blob/main/config.json) | 320B-A18B MoE; 45 layers; 34 KDA + 11 sparse MLA; MLA rank 512, no separate RoPE cache. | `11 x 512 B = 5,632 B` plus sparse-index overhead; 72.8 MiB KDA state | 5.84 FP8 / 11.68 BF16 |
| **Muse Glimmer** | [card](https://huggingface.co/meta-models/Muse-Glimmer-30B) / [config](https://huggingface.co/meta-models/Muse-Glimmer-30B/blob/main/config.json) | 30B dense; 52 layers; 13 full-attention and 39 local/SWA layers; 2 KV heads, head dim 128. | `13 x 2 x (128 K + 128 V) x 1 B = 6,656 B` | 6.5 FP8 / 13 BF16; 39 MiB local state |
| **Ling-3.0-tiny** | [card](https://huggingface.co/inclusionAI/Ling-3.0-tiny) / [config](https://huggingface.co/inclusionAI/Ling-3.0-tiny/blob/main/config.json) | 7.9B-A1.3B; 24 layers; 18 KDA + 6 gated MLA; 16 heads, MLA rank 512, RoPE 64. | `6 x (512 + 64) x 2 B = 6,912 B` plus KDA state | 6.75 BF16 / 3.38 FP8; 19.3 MiB KDA state |
| **Ling-3.2-air** | [card](https://huggingface.co/inclusionAI/Ling-3.2-air) / [config](https://huggingface.co/inclusionAI/Ling-3.2-air/blob/main/config.json) | 124B-A5.5B; 42 layers; 35 KDA + 7 gated MLA; 32 heads, MLA rank 512, RoPE 64. | `7 x (512 + 64) x 2 B = 8,064 B` plus KDA state | 7.88 BF16 / 3.94 FP8; 74.9 MiB KDA state |
| **Hy4-flash** | [card](https://huggingface.co/tencent/Hy4-flash) / [config](https://huggingface.co/tencent/Hy4-flash/blob/main/config.json) | 220B-A12B; 42 layers; 12 sparse MLA + 30 SWA-512; 584 B state + 132 B index. | `12 x (584 + 132) = 8,592 B`; `30 x 512 x 584 = 8.6 MiB` SWA | 8.39 FP8 / 16.78 BF16 |
| **Ornith 1.0/1.5** | [card](https://huggingface.co/ornith-ai/Ornith-1.5-35B-A3B) / [config](https://huggingface.co/ornith-ai/Ornith-1.5-35B-A3B/blob/main/config.json) | 35B-A3B; 40 layers; 10 full + 30 Gated DeltaNet; 2 KV heads, head dim 256. | `10 x 2 x (256 K + 256 V) x 1 B = 10,240 B` | 10 FP8 / 20 BF16; 31.4 MiB GDN state |
| **Gemma4 26B-A4B** | [card](https://huggingface.co/google/gemma-4-26B-A4B-it) / [config](https://huggingface.co/google/gemma-4-26B-A4B-it/blob/main/config.json) | 26B-A4B; 30 layers; 5 full (2 KV, global head dim 512) + 25 SWA-1024 (8 KV, head dim 256). | `5 x 2 x (512+512) x 1 B = 10,240 B`; SWA bound `25 x 8 x 512 x 1 B x 1024 = 100 MiB` | 10 FP8 / 20 BF16; 100 MiB local state |
| **Ling-3.1-flash** | [card](https://huggingface.co/inclusionAI/Ling-3.1-flash) / [config](https://huggingface.co/inclusionAI/Ling-3.1-flash/blob/main/config.json) | 560B-A25B; 72 layers; 63 KDA + 9 gated MLA; 64 heads, MLA rank 512, RoPE 64. | `9 x (512 + 64) x 2 B = 10,368 B` plus KDA state | 10.13 BF16 / 5.06 FP8; 269.7 MiB KDA state |
| **LFM3-1.7B** | [card](https://huggingface.co/LiquidAI/LFM3-1.7B) / [config](https://huggingface.co/LiquidAI/LFM3-1.7B/blob/main/config.json) | 1.7B dense hybrid; 24 layers; 12 short-conv + 6 full + 6 SWA-256; 4 KV heads, head dim 128. | `6 x 4 x (128+128) x 2 B = 12,288 B`; SWA `6 x 4 x 256 x 2 B x 256 = 3 MiB`; conv 0.56 MiB | 12 BF16 / 6 FP8; ~3.6 MiB bounded |
| **Spark-X2.6-1.7B** | [card](https://huggingface.co/XHToken/Spark-X2.6-1.7B) / [config](https://huggingface.co/XHToken/Spark-X2.6-1.7B/blob/main/config.json) | 1.7B dense; 28 layers; 7 full + 21 SWA-512; 2 KV heads, head dim 256. | `7 x 2 x (256+256) x 2 B = 14,336 B`; SWA `21 x 2 x 512 x 2 B x 512 = 21 MiB` | 14 BF16 / 7 FP8; 21 MiB SWA |
| **Gemma4 E4B** | [card](https://huggingface.co/google/gemma-4-E4B-it) / [config](https://huggingface.co/google/gemma-4-E4B-it/blob/main/config.json) | 4.5B effective dense; 42 layers; 7 full, of which 4 are shared-KV producers; 35 SWA-512; 2 KV heads, global head dim 512; 20 local cache producers. | `4 x 2 x (512+512) x 2 B = 16,384 B`; local bound 20 MiB | 16 BF16; FP8 KV quality gate failed |
| **Inkling-2-Mini** | [card](https://huggingface.co/thinkingmachines/Inkling-2-Mini) / [config](https://huggingface.co/thinkingmachines/Inkling-2-Mini/blob/main/config.json) | 26B-A3.5B looped MoE; 24 physical layers, middle 12 x 3 passes; 40 SWA-1024 visits + 8 full visits; 8 KV heads, head dim 128. | `8 x 8 x (128+128) x 2 B = 32,768 B` global; `40 x 8 x 256 x 2 B x 1024 = 160 MiB` SWA; FP8 halves both | 32 BF16 / 16 FP8 payload; 80 MiB FP8 SWA, conv state not quantified |
| **LFM2.5-24B-A2B** | [card](https://huggingface.co/LiquidAI/LFM2.5-24B-A2B) / [config](https://huggingface.co/LiquidAI/LFM2.5-24B-A2B/blob/main/config.json) | 24B-A2.45B; 40 layers; 30 short-conv + 10 GQA; 8 KV heads, head dim 64. | `10 x 8 x (64+64) x 2 B = 20,480 B`; conv `30 x 2048 x 2 x 4 B = 0.47 MiB` | 20 BF16 / 10 FP8; 0.5 MiB conv state |
| **MIMO-V2.6** | [card](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL) / [config](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL/blob/main/config.json) | 309B-A15B; 48 layers; 9 global attention (4 KV, K192/V128) + 39 SWA-128 (8 KV, K192/V128). | `9 x 4 x (192+128) x 2 B = 23,040 B`; SWA `39 x 8 x 320 x 2 B x 128 = 24.4 MiB` | 22.5 BF16; 24.4 MiB SWA |
| **Laguna-S-2.1** | [card](https://huggingface.co/poolside/Laguna-S-2.1) / [config](https://huggingface.co/poolside/Laguna-S-2.1/blob/main/config.json) | 118B-A8B; 48 layers; 12 full + 36 SWA-512; 8 KV heads, head dim 128. | `12 x 8 x (128+128) x 1 B = 24,576 B`; SWA `36 x 8 x 256 x 1 B x 512 = 36 MiB` | 24 FP8 / 48 BF16; 36 MiB SWA |
| **Qwen3.8-Flash-Next** | [card](https://huggingface.co/Qwen/Qwen3.8-Flash-Next) / [config](https://huggingface.co/Qwen/Qwen3.8-Flash-Next/blob/main/config.json) | 125B-A6B + 51B n-gram; 48 layers; 12 full + 36 Gated DeltaNet; 2 KV heads, head dim 256. | `12 x 2 x (256+256) x 2 B = 24,576 B`; GDN state not quantified | 24 BF16; GDN state omitted |
| **Flint** | [card](https://huggingface.co/RecursiveSI/flint) / [config](https://huggingface.co/RecursiveSI/flint/blob/main/config.json) | 40B-A2.5B; 49 layers; 14 full + 35 SWA-513; 4 KV heads, head dim 128. | `14 x 4 x (128+128) x 2 B = 28,672 B`; SWA `35 x 4 x 256 x 2 B x 513 = 35 MiB` | 28 BF16; FP8 14 unvalidated |
| **Qwen3.8-27B** | [card](https://huggingface.co/Qwen/Qwen3.8-27B) / [config](https://huggingface.co/Qwen/Qwen3.8-27B/blob/main/config.json) | 27B dense; 64 layers; 16 full + 48 Gated DeltaNet; 4 KV heads, head dim 256. | `16 x 4 x (256+256) x 2 B = 65,536 B`; GDN state ~75 MiB | 32 FP8 / 64 BF16; 75 MiB state |
| **Inkling-2-Small** | [card](https://huggingface.co/thinkingmachines/Inkling-2-Small) / [config](https://huggingface.co/thinkingmachines/Inkling-2-Small/blob/main/config.json) | 594B-A17B looped MoE; 48 layers; 8 full + 40 SWA; 2 KV heads/rank, head dim 128; TP4 group. | `8 x 2 x (128+128) x 2 B = 8,192 B/rank`; TP4 group 32 KiB; 40 MiB/seq SWA/rank | 32 BF16 TP4 group; 160 MiB SWA group |
| **Agnes 3.0 Flash** | [card](https://huggingface.co/Agnes-AI/Agnes-3.0-Flash) / [config](https://huggingface.co/Agnes-AI/Agnes-3.0-Flash/blob/main/config.json) | 33B dense; 72 layers; 18 global attention + 54 Agnes delta attention; 4 KV heads, head dim 256. | `18 x 4 x (256+256) x 1 B = 36,864 B`; delta state 162 MiB | 36 FP8 / 72 BF16; 162 MiB state |
| **Spark-X2.6-4B** | [card](https://huggingface.co/XHToken/Spark-X2.6-4B) / [config](https://huggingface.co/XHToken/Spark-X2.6-4B/blob/main/config.json) | 4B dense; 36 layers; 9 full + 27 SWA-512; 4 KV heads, head dim 256. | `9 x 4 x (256+256) x 2 B = 36,864 B`; SWA `27 x 4 x 512 x 2 B x 512 = 54 MiB` | 36 BF16 / 18 FP8; 54 MiB SWA |
| **Ling-mini-2.0** | [card](https://huggingface.co/inclusionAI/Ling-mini-2.0) / [config](https://huggingface.co/inclusionAI/Ling-mini-2.0/blob/main/config.json) | 16B-A1.4B; 20 layers; all full GQA; 4 KV heads, head dim 128. | `20 x 4 x (128+128) x 2 B = 40,960 B` | 40 BF16 / 20 FP8 |
| **Hy4-preview** | [card](https://huggingface.co/tencent/Hy4-preview) / [config](https://huggingface.co/tencent/Hy4-preview/blob/main/config.json) | 770B-A49B; 78 layers; 21 full/shared-indexer + 57 sparse; MLA rank 512, RoPE 64; 584 B state + 132 B index. | `78 x 584 B + 21 x 132 B = 48,324 B` | 47.2 FP8 / 94.4 BF16; measured 55 AR / 71 DFly |
| **Maxwell-V1-Flash** | [card](https://huggingface.co/maxwell-model/Maxwell-V1-Flash) / [config](https://huggingface.co/maxwell-model/Maxwell-V1-Flash/blob/main/config.json) | 35B-A3B; 45 layers including 3 MLP-only layers; 4 KV heads, head dim 128. | If MLP-only layers allocate no KV, `42 x 4 x (128+128) x 1 B = 43,008 B`, before index and layout overhead. | KV and index allocation unverified |
| **PHI4MM ASR** | [card](https://huggingface.co/microsoft/Phi-4-multimodal-instruct) / [config](https://huggingface.co/microsoft/Phi-4-multimodal-instruct/blob/main/config.json) | 5.6B dense multimodal; 32 layers; 8 KV heads, head dim 128. | `32 x 8 x (128+128) x 1 B = 65,536 B` | 64 FP8 / 128 BF16 |
| **Step5 Preview** | [card](https://huggingface.co/stepfun-ai/Step-5-Preview) / [config](https://huggingface.co/stepfun-ai/Step-5-Preview/blob/main/config.json) | 600B-A27B; 92 layers; 23 full + 69 SWA-512; 4 KV heads, head dim 192. | `23 x 4 x (192+192) x 2 B = 70,656 B`; SWA bound 103.5 MiB | 69 BF16; 103.5 MiB SWA |
| **K2-Horizon 36B-A4B** | [card](https://huggingface.co/IFM/K2-Horizon-MoVA-36B-A4B) / [config](https://huggingface.co/IFM/K2-Horizon-MoVA-36B-A4B/blob/main/config.json) | 36B-A4B; 48 layers; Mixture-of-Values attention; 8 KV heads, head dim 128. | `48 x 8 x (128+128) x 1 B = 98,304 B` | 96 FP8 / 192 BF16 |
| **Hy3** | [card](https://huggingface.co/tencent/Hy3) / [config](https://huggingface.co/tencent/Hy3/blob/main/config.json) | 295B-A21B; 80 layers; GQA; 8 KV heads, head dim 128. | `80 x 8 x (128+128) x 1 B = 163,840 B` | 160 FP8 / 320 BF16 |

**Notes on the formulas.** DS4.1F, DS4 Flash, Hy4, and Hy4-flash use the compressed MLA state plus index bytes, not a conventional GQA K/V cache. Gemma4 E4B has 7 full-attention layers but only 4 shared-KV producers, which is why its slope is 16 KiB BF16 rather than the naive 28 KiB. Qwen3.8-27B and Qwen3.8-Flash-Next use Gated DeltaNet layers; their state is listed but not derived here. Inkling-2-Mini's 48 visits are 40 SWA + 8 full, so the loop multiplies the sliding state as well as the KV slope.

**Code and local references.**

- vLLM model code: [bailing_moe_v3.py](https://github.com/vllm-project/vllm/blob/main/vllm/model_executor/models/bailing_moe_v3.py), [lfm2_moe.py](https://github.com/vllm-project/vllm/blob/main/vllm/model_executor/models/lfm2_moe.py), [deepseek_v2.py](https://github.com/vllm-project/vllm/blob/main/vllm/model_executor/models/deepseek_v2.py).
- SGLang: [sgl-project/sglang](https://github.com/sgl-project/sglang); Ling-3.1-flash and Hy4 recipes are in the SGLang cookbook.
- Flint: [recursive-oss/rec](https://github.com/recursive-oss/rec) and the [SGLang kit](https://huggingface.co/RecursiveSI/flint/tree/main/sglang).
- Spark-X2.6: [XHToken/llama.cpp](https://github.com/XHToken/llama.cpp); serving recipes are in the HF cards.
- Ling: [inclusionAI/vllm-ling-v3](https://github.com/inclusionAI/vllm-ling-v3).
- Local evidence: `~/glm-testing/vllm-ds41f-src/vllm/model_executor/models/`, `~/sm120-tuning/DS4.md`, `HY4.md`, `MIMO-V2.6.md`, `LAGUNA-S-2.1.md`, `AGNES-3.0-FLASH.md`, `MUSE-GLIMMER.md`, `K2.md`.

## BF16-equivalent view

This reorders the same rows by normalized slope. It does not predict a BF16 deployment: scope and bounded state stay the same, and mixed layouts may not scale with element width.

| # | Model | Params | BF16-eq KiB/tok | 256K seq | 1M seq | Note |
|---:|---|---|---:|---:|---:|---|
| 1 | **DS4.1F** | 552B (+196B Engram), A8B prefill / A16B decode | **3.5** | 0.88 | 3.50 | 4 KV-source layers; measured 3.36 AR / 3.59 DSpark; 890 B/token is packed FP4, not deployed. |
| 2 | **Ling-3.0-tiny** | 7.9B-A1.3B | **6.75** | 1.71 | — | 18 KDA + 6 MLA; 8.34 GiB peak at 8K FP8 on DGX Spark (vendor). |
| 3 | **Ling-3.2-air** | 124B-A5.5B | **7.88** | 2.04 | — | 35 KDA + 7 MLA; 124GB weights need 4x141GB. |
| 4 | **Ling-3.1-flash** | 560B-A25B | **10.13** | 2.79 | 10.39 | 63 KDA + 9 MLA. |
| 5 | **DS4 Flash** | 284B-A13B | **11.49** | 2.87 | 11.49 | 16.3 effective incl replicated SWA and grouped pages. |
| 6 | **GLM-5.3-Flash** | 320B-A18B | **11.68** | 2.99 | 11.75 | 6.9 FP8 / 12.4 BF16 pool. |
| 7 | **LFM3-1.7B** | 1.7B dense | **12** | 3.00 | — | 12 conv + 6 full + 6 SWA-256. |
| 8 | **Muse Glimmer** | 30B dense | **13** | — | — | 13 full layers; 39 MiB local state. |
| 9 | **Spark-X2.6-1.7B** | 1.7B dense | **14** | 3.52 | 14.02 | 7 full + 21 SWA-512; 1M native; 1.7GB FP8 weights. |
| 10 | **Gemma4 E4B** | 4.5B eff (8B w/ emb) | **16** | — | — | 21.17 measured; FP8=8 rejected. |
| 11 | **Hy4-flash** | 220B-A12B | **16.78** | 4.20 | 16.79 | 12 sparse MLA + 30 SWA-512; config-derived, no local run. |
| 12 | **Ornith 1.0/1.5** | 35B-A3B | **20** | 5.03 | — | 10 full + GDN; pools only. |
| 13 | **Gemma4 26B-A4B** | 26B-A4B | **20** | 5.10 | — | 55.2 reported at TP2/32GiB. |
| 14 | **LFM2.5-24B-A2B** | 24B-A2.45B | **20** | — | — | 30 conv + 10 GQA; 131K max; 24GB FP8 weights. |
| 15 | **MIMO-V2.6** | 309B-A15B | **22.5** | 5.65 | 22.52 | 9 GA + 39 SWA-128; 11.6 marginal. |
| 16 | **Qwen3.8-Flash-Next** | 125B-A6B (+51B n-gram) | **24** | 6.00 | — | GDN state not quantified; 25.5 TP1 / 13.1 TP2 pool. |
| 17 | **Flint** | 40B-A2.5B | **28** | 7.03 | — | 14 full + 35 SWA-513; FP8 KV unvalidated; 79.6GB BF16 weights. |
| 18 | **Inkling-2-Small** | 594B-A17B | **32** | 8.16 | 32.16 | 8 full/rank; 13.5 pool charge/rank. |
| 19 | **Inkling-2-Mini** | 26B-A3.5B | **32** | 8.08 | 32.08 | Retains the 80 MiB FP8 SWA bound; conv state not quantified. |
| 20 | **Spark-X2.6-4B** | 4B dense | **36** | 9.05 | 36.05 | 9 full + 27 SWA-512; 1M native; 4GB FP8 weights. |
| 21 | **Ling-mini-2.0** | 16B-A1.4B | **40** | — | — | All 20 layers full GQA; older, skip. |
| 22 | **Laguna-S-2.1** | 118B-A8B | **48** | 12.04 | 48.04 | 12 full + 36 SWA-512; 36 MiB SWA. |
| 23 | **Qwen3.8-27B** | 27B dense | **64** | 16.07 | — | 34 target + MTP; 75 MiB GDN/state. |
| 24 | **Step5 Preview** | 600B-A27B | **69** | 17.35 | 69.10 | 23 full layers; 600B-A27B. |
| 25 | **Agnes 3.0 Flash** | 33B dense | **72** | 18.16 | — | 33B dense, not MoE; 54 delta + 18 GA. |
| 26 | **Hy4-preview** | 770B-A49B | **94.4** | 23.60 | 94.40 | 21 full + 57 sparse; 55 AR / 71 DFly measured. |
| 27 | **Maxwell-V1-Flash** | 35B-A3B | — | — | — | Cache layout unverified. |
| 28 | **PHI4MM ASR** | 5.6B dense | **128** | — | — | ASR lane; 5.6B. |
| 29 | **K2-Horizon 36B-A4B** | 36B-A4B | **192** | 48.00 | — | MoVA; 36B-A4B. |
| 30 | **Hy3** | 295B-A21B | **320** | 80.00 | — | GQA 8 KV; 295B-A21B. |

## 96 GB fit — local candidates

Estimates for one sequence, not measured server pools or concurrency guarantees. `Total` = estimated weight footprint + modeled cache at the listed context + a placeholder 4 GiB for activations, graphs, and workspace. Check usable VRAM and actual checkpoint size, cache dtype, and runtime overhead on the target card before relying on a fit estimate.

| Model | Weights | Max ctx | KV at max | Total est. | Fits 96 GB? | Note |
|---|---:|---|---:|---:|---|---|
| **Ling-3.0-tiny** | 7.5 GiB FP8 | 256K YaRN | 1.71 GiB | 13.2 GiB | On paper | Uses BF16 KV and includes 19.3 MiB of KDA state. |
| **Spark-X2.6-1.7B** | 3.2 GiB BF16 / 1.6 GiB FP8 | 1M | 14.0 GiB | 21.2 GiB BF16 / 19.6 GiB FP8 | On paper | Both estimates use BF16 KV. |
| **LFM2.5-24B-A2B** | 22.4 GiB FP8 | 131K | 2.5 GiB | 28.9 GiB | On paper | Assumes BF16 KV. |
| **Ling-mini-2.0** | 14.9 GiB FP8 | 128K YaRN | 5.0 GiB | 23.9 GiB | Yes | Older all-attention design; lower value than LFM2.5 |
| **LFM3-1.7B** | 3.2 GiB BF16 | 262K | 3.0 GiB | 10.2 GiB | Yes, very comfortable | 1.7B dense; 12 conv + 6 full + 6 SWA-256 |
| **Gemma4 26B-A4B** | 24.2 GiB FP8 | 256K | 2.6 GiB | 30.8 GiB | Yes | Mature local lane; 55.2 measured pool at TP2/32GiB |
| **Qwen3.8-27B** | 25.1 GiB FP8 | 262K | 8.1 GiB | 37.2 GiB | Yes | Dense 27B; 8 GiB KV at 256K |
| **Ornith 1.0/1.5** | 32.6 GiB FP8 | 256K | 2.5 GiB | 39.1 GiB | Yes | 35B-A3B; GDN state included |
| **Spark-X2.6-4B** | 7.5 GiB BF16 / 3.7 GiB FP8 | 1M | 36.1 GiB | 47.6 GiB BF16 / 43.8 GiB FP8 | On paper | Both estimates use BF16 KV. |
| **Inkling-2-Mini (FP8 weight estimate)** | 24.2 GiB FP8 | 1M | ≥16.1 GiB | ≥44.3 GiB | On paper | Assumes FP8 KV; 1M allocation not verified. |
| **Inkling-2-Mini (4-bit example)** | 16.4 GiB UD-Q4_K_XL | 1M | ≥16.1 GiB | ≥36.5 GiB | On paper | [Reported GGUF size](https://carteakey.dev/blog/local-inference/optimizing-inkling-2-mini-on-an-rtx-4070/) excludes vision projector and drafter; assumes FP8 KV. |
| **Flint** | 74.1 GiB BF16 | 262K | 7.0 GiB | 85.1 GiB | Marginal | The cited kit's 0.8 memory fraction does not leave enough room on a 96 GB card. |
| **Ling-3.2-air** | 115 GiB FP8 | 256K | 2.0 GiB | 121 GiB | No | Needs 4x141GB or TP8 80GB |
| **Hy4-flash** | ~205 GiB FP8 | 1M | 8.4 GiB | 217 GiB | No | 220B-class; multi-GPU only |

## SM120 notes

This document is memory math, not a runtime qualification. As of the snapshot:

| Model | SM120 status | Note |
|---|---|---|
| DS4.1F | Local 4x96GB lane | The 1.75 KiB/token row is per rank; cluster total is ~7 KiB/token |
| LFM2.5-24B-A2B | vLLM `Lfm2Moe` exists; unverified | Standard conv + GQA; best smoke-test candidate |
| Ling-3.0-tiny | `BailingMoeV3` + KDA exists; unverified | Vendor validated DGX Spark (SM121), not RTX PRO 6000 |
| Spark-X2.6 | SGLang custom runtime; unverified | 1M native; needs a startup and 1M smoke test |
| Inkling-2-Mini | vLLM nightly; unverified | Modeled memory is within budget; test the runtime at 1M. |
| Flint | Not validated | SGLang kit targets B300/H200 141GB; 79.6GB weights are the first blocker |
| Ling-3.2-air / Hy4-flash | Multi-GPU only | 115GB / ~205GB FP8 weights |

## Runtime memory reports

Pool charge is an engine's cost per admitted token, which can include padding, in-flight SWA blocks, replicated pages, or speculative draft state. Whole-server peak memory also includes weights and other allocations; it cannot establish a KV slope. For admission planning, use a pool measurement from the same engine, cache format, parallelism, and draft configuration. Figures without a linked run log are carried over from local notes and were not independently reproduced.

| Model | Payload KiB/tok | Reported runtime figure | Scope / caveat |
|---|---:|---:|---|
| **DS4.1F** | 1.75 | 3.36 AR / 3.59 DSpark | worst-case in-flight SWA blocks and derived-token charge |
| DS4 Flash | 5.74 | 16.3 effective | replicated SWA and grouped pages |
| Hy4-preview | 47.2 | 55 AR / 71 DFly | page groups plus draft overhead |
| Hy4-flash | 8.39 | no local run | config-derived only |
| Inkling-2-Mini | 16 FP8 | ~16.5 KiB/token; ~4.1 GiB at 256K | [Third-party PolyStrata report](https://carteakey.dev/blog/local-inference/optimizing-inkling-2-mini-on-an-rtx-4070/#256k-context-and-where-it-fits-in-my-stack), RTX 4070; not a 1M test |
| Ling-3.0-tiny | 3.38 FP8 | 8.34 GiB total at 8K | vendor peak includes weights, not KV alone |
| Flint | 28 BF16 | no local run | 7.0 GiB KV + 79.6GB weights; capacity-bound |

## What the numbers mean

1. **Check device scope before comparing slopes.** The DS4.1F layout estimate is 1.75 KiB/token per rank, or about 7 KiB/token across four ranks. Ling-3.0-tiny's single-device FP8 payload estimate is 3.38 KiB/token; it does not include allocator overhead.
2. **The efficient small models are hybrids, not pure-attention small models.** Ling-3.0-tiny (18 KDA + 6 MLA) is 6.75 BF16 / 3.38 FP8. Ling-3.2-air (35 KDA + 7 MLA) is 7.88 / 3.94. LFM2.5 (30 conv + 10 GQA) is 20 / 10. These are the designs that close the gap to DS4.1F.
3. **Small weight footprints do not guarantee small KV caches.** Spark-X2.6-4B is 36 KiB/token in BF16; Ling-mini-2.0 is 40; Qwen3.8-27B is 64. Spark and Qwen both use hybrid attention.
4. **Context requirements narrow the shortlist.** Ling-3.0-tiny is a low-memory 256K YaRN candidate. At 1M, Spark-X2.6 has a smaller weight footprint, while Inkling-2-Mini is a larger model with vision. The table does not establish a quality ranking or a verified 1M runtime configuration.
5. **Flint is weight-bound, not KV-bound.** 28 KiB/token BF16 is good for a 40B coding model, but 79.6GB of BF16 weights leave little room for a 262K request on 96GB. The SGLang kit is validated on B300/H200 141GB-class hardware, not SM120.
6. **FP8 KV needs runtime verification.** Weight quantization is separate from cache dtype. Record the cache setting and validate it on the target engine and hardware rather than inferring it from the checkpoint's weight format.

## Derivation notes

### DS4.1F

Four KV-source layers (`2,8,14,20`) with compress ratios `2,2,2,1`; layers above each source reuse it. The estimate counts 584 B `fp8_ds_mla` + 132 B FP8 index at each of those four sources. The config also lists additional index sources; this formula does not account for those separately. Treat it as a partial layout estimate, not the full engine cache charge.

```text
(584 + 132) x (1/2 + 1/2 + 1/2 + 1) = 1,790 B = 1.75 KiB/token
```

### Hy4-flash

42 layers: 12 sparse MLA + 30 SWA-512. 12 sparse caches and 12 index caches:

```text
12 x (584 + 132) = 8,592 B = 8.39 KiB/token
plus 30 x 512 x 584 = 8.6 MiB/seq SWA
```

### Ling-3.0-tiny / 3.2-air / 3.1-flash

Only the gated-MLA layers grow with context. Cache payload is `kv_lora_rank + qk_rope_head_dim = 512 + 64 = 576` elements per token per MLA layer. KDA layers carry a fixed recurrent state.

```text
Ling-3.0-tiny:  6 MLA x 576 x 2 B = 6.75 KiB/token BF16   (3.38 FP8)
Ling-3.2-air:   7 MLA x 576 x 2 B = 7.88 KiB/token BF16   (3.94 FP8)
Ling-3.1-flash: 9 MLA x 576 x 2 B = 10.13 KiB/token BF16  (5.06 FP8)

KDA state per sequence (FP32 recurrent + FP32 conv):
Ling-3.0-tiny:  18 x (16x128x128 + 3x16x128x3) x 4 B = 19.3 MiB
Ling-3.2-air:   35 x (32x128x128 + 3x32x128x3) x 4 B = 74.9 MiB
Ling-3.1-flash: 63 x (64x128x128 + 3x64x128x3) x 4 B = 269.7 MiB
```

### LFM2.5-24B-A2B

40 layers: 30 short-conv + 10 GQA. 32 Q / 8 KV heads, head dim 64 (`hidden_size / num_heads`).

```text
10 x 8 x (64 + 64) x 2 B = 20 KiB/token BF16   (10 FP8)
30 x 2048 x (3-1) x 4 B = 0.47 MiB/seq conv state
```

### Spark-X2.6-4B / 1.7B

Every fourth layer is full attention; the rest are SWA-512. Head dim is 256, so each KV head costs 512 elements per layer-token.

```text
Spark-4B:   9 full x 4 KV x 512 x 2 B = 36 KiB/token BF16  (18 FP8)
            27 SWA x 4 x 512 x 2 B x 512 = 54 MiB/seq

Spark-1.7B: 7 full x 2 KV x 512 x 2 B = 14 KiB/token BF16  (7 FP8)
            21 SWA x 2 x 512 x 2 B x 512 = 21 MiB/seq
```

### Flint

49 layers: 14 full + 35 SWA-513. 32 Q / 4 KV, head dim 128.

```text
14 x 4 x (128 + 128) x 2 B = 28 KiB/token BF16   (14 FP8, unvalidated)
35 x 4 x (128 + 128) x 2 B x 513 = 35 MiB/seq
```

### Inkling-2-Mini

24 physical layers, but the middle 12 loop three times; vLLM registers 48 KV and 48 conv-state caches. 40 sliding visits (window 1024) + 8 full-attention visits. At FP8 KV: 16 KiB/token global + 80 MiB/seq sliding, before convolution state. The ~16.5 KiB/token figure is a third-party PolyStrata runtime report, not the payload slope.

## Capability context

KV efficiency alone is not a model recommendation. Vendor-reported or third-party numbers, not local gates:
- **Flint**: 40B-A2.5B coding model; SWE-bench Verified 74.2, Terminal-Bench 2.1 54.9. One 96GB card is weight-marginal.
- **Inkling-2-Mini**: 26B-A3.5B, 1M native, vision; [third-party benchmark summary](https://carteakey.dev/blog/local-inference/optimizing-inkling-2-mini-on-an-rtx-4070/#published-benchmarks) lists 79.2% on SWE-bench Verified.
- **LFM2.5-24B-A2B**: 24B-A2.45B; the model card reports comparisons with Qwen3.6-35B-A3B on agentic workloads.
- **Ling-3.0-tiny**: 7.9B-A1.3B, validated on DGX Spark; lowest-memory 256K option, but a smaller capability class.
- **Spark-X2.6**: 1.7B/4B dense, 1M native, on-device focus. Low weight and mid KV; capability is 1.7B/4B dense.
- **DS4.1F**: 552B backbone, A8B prefill / A16B decode. The cited local deployment uses four GPUs.

## Updating this reference

For each new or revised row, pin the checkpoint config or card to a revision. Record the cache dtype, slope derivation, bounded state (or what is unknown), context limit, and whether the numbers are per device or group. Recalculate the sequence totals from those inputs. Add runtime figures separately with the run date, engine/version, GPU, TP, context, and draft settings; link to the run log or published report. Label capacity estimates separately from measured fits.

## Sources

- HF configs/cards: `deepseek-ai/DeepSeek-V4.1-Flash`, `deepseek-ai/DeepSeek-V4-Flash`, `zai-org/GLM-5.3-Flash`, `tencent/Hy4-preview`, `tencent/Hy4-flash`, `tencent/Hy3`, `thinkingmachines/Inkling-2-Mini`, `thinkingmachines/Inkling-2-Small`, `RecursiveSI/flint`, `XHToken/Spark-X2.6-4B`, `XHToken/Spark-X2.6-1.7B`, `LiquidAI/LFM2.5-24B-A2B`, `LiquidAI/LFM3-1.7B`, `inclusionAI/Ling-3.0-tiny`, `inclusionAI/Ling-3.2-air`, `inclusionAI/Ling-3.1-flash`, `inclusionAI/Ling-mini-2.0`.
- Local workspace: `DS4.md`, `HY4.md`, `MIMO-V2.6.md`, `LAGUNA-S-2.1.md`, `AGNES-3.0-FLASH.md`, `MUSE-GLIMMER.md`, `K2.md`, `gemma4/`, `mimo-v2.6/`.
- Local vLLM source: `~/glm-testing/vllm-ds41f-src/vllm/model_executor/models/bailing_moe_v3.py`, `lfm2_moe.py`, `short_conv.py`, `mamba_utils.py`.
- Inkling FP8 KV measurement: https://carteakey.dev/blog/local-inference/optimizing-inkling-2-mini-on-an-rtx-4070/
- Flint serving kit: https://huggingface.co/RecursiveSI/flint/tree/main/sglang
