# Research snapshot: Qwen3.8-Flash-Next hardware cospa

November 25, 2026. Reconstructed from the prior analysis. Prices are approximate historical US-dollar asking prices/budget estimates, not completed-sale prices. Evidence in this archive is not exhaustively reverified. The exact YouTube review could not be fetched. Use primary sources before buying.

## Hardware/model/engine context

Qwen3.8-Flash-Next is reported as a 125B trunk with about 6B active parameters/token and an additional n-gram embedding component. Total file size is not the bytes read per decode token. [Official model](https://huggingface.co/Qwen/Qwen3.8-Flash-Next); [GSQ-RCO pack](https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF); [Strata model guide](https://github.com/Niko1221/Strata/blob/main/docs/MODELS.md).

An MoE offload system has different regimes: CPU computes uncached experts; GPU computes resident work; host streams missed weights over PCIe; GPU compute/memory bandwidth determines resident work; prefill batching and quantized matrix kernels shift bottlenecks. GPU capacity affects both expert residency and workspace/context. GPU architecture matters through available arithmetic and implementation, not just nominal TFLOPS.

| Engine | Hardware emphasis / caveat | Primary source |
|---|---|---|
| Strata | CPU/GPU hybrid; CUDA/HIP/SYCL; wide hardware support | https://github.com/Niko1221/Strata |
| QEngine | NVIDIA multi-GPU, demonstrated 3090s with P2P/NVLink | https://github.com/bpx03/QEngine |
| capy-flash | Blackwell native FP4 path, CPU expert work | https://github.com/ValerioDolci/capy-flash |
| Radiance | RDNA4 optimized streaming; new pack versions change compatibility | https://radiance.stilldeadco.de/docs/ |
| Infernix | Single 5090; exact-model comparative tests | https://github.com/wallawalla47/infernix |
| Basalt | Blackwell/GB10; approximation/precision caveats | https://github.com/jesdga95/basalt |
| Halogen | Strix Halo optimized path | https://community.frame.work/t/strix-halo-inference-engines-measured-on-one-box-halogen-hipengine-hrx-vs-llama-cpp-vulkan-plus-inkling-2-mini-and-gemma-4/86470 |
| Kyojin | Unified-memory alternative | https://github.com/Yamz-Labs/kyojin/blob/main/doc/benchmarks.md |
| Gufo | Unified-memory alternative | https://github.com/gufo-org/gufo/blob/main/docs/internal/models/qwen3.8-flash-next/BENCHMARKS.md |
| oMLX / mlx-serve | Apple Silicon specialized paths | https://omlx.ai/benchmarks/performance/u49mh3ed ; https://github.com/ddalcu/mlx-serve/blob/main/benchmarks.md |
| llama.cpp / ik_llama.cpp, vLLM/SGLang | Baselines/general serving; check exact model support | https://github.com/ikawrakow/ik_llama.cpp |

## Host architecture and price anchors

| Platform | Theoretical memory BW | Measured example / caveat |
|---|---:|---|
| Desktop DDR4-3200 dual channel | 51.2 GB/s | Two channels |
| Single Xeon E5 v4 DDR4-2133/2400 | 68.3 / 76.8 GB/s | Four channels; PCIe 3.0 |
| Dual E5 v4 DDR4-2400 | 153.6 GB/s aggregate | 85.8 STREAM Triad or 111 optimized NUMA-pinned; not local per GPU |
| EPYC 7452 DDR4-2400 | 153.6 GB/s | 106 GB/s read in Strata report |
| EPYC 7F52 DDR4-3200 | 204.8 GB/s | 135–140 GB/s MLC in capy-flash report |
| Quad E7-8870 v4 | Buffered memory, not simple E5 calculation | 269 GB/s STREAM Triad on configured Fujitsu system; not Lenovo listing |

Sources: [dual Xeon](https://superuser.com/questions/1815148/expected-results-of-a-stream-memory-bandwidth-benchmark), [Strata](https://github.com/Niko1221/Strata/blob/main/docs/QUANTS.md), [capy-flash](https://github.com/ValerioDolci/capy-flash/issues/11), [Fujitsu](https://sp.ts.fujitsu.com/dmsp/Publications/public/wp-performance-report-primergy-rx4770-m3-ww-en.pdf).

| Listing | Price anchor | Note |
|---|---:|---|
| [E5-2686 v4 128GB tower](https://www.ebay.com/itm/860026122383) | user ~$500; retrieved €560 VAT-inclusive | 4x32GB, 500W PSU, electrical slots unknown |
| [dual E5-2680 v4 1U](https://www.ebay.com/itm/147343151245) | $1,099 + $65 | Riser, cooling, card width and power constraints |
| [four E7-8870 v4 Lenovo](https://www.ebay.com/itm/188745484792) | $1,184 | Listing configuration inconsistent; specialized I/O books |
| [7401P + H11SSL-i](https://www.ebay.com/itm/800046510725) | $475 | Naples, PCIe 3.0 |
| [7401 + MZ01](https://www.ebay.com/itm/397875030686) | $550 | Naples, PCIe 3.0 |
| [7452 + MZ31](https://www.ebay.com/itm/398078990017) | $605 | Rome CPU but board PCIe 3.0 |
| [7452 + MZ32](https://www.ebay.com/itm/137144865938) | $680 | True PCIe 4.0 on suitable slots; verify manual |
| [8x16GB DDR4-2133 ECC](https://www.ebay.com/itm/880079568155) | $450 | Historical ask |
| [8x16GB DDR4-2666 RDIMM](https://www.ebay.com/itm/840161814306) | $479.50 | 170.6 GB/s theoretical eight channels |
| 8x16GB DDR4-3200 | $800–900 in offers inspected | 204.8 GB/s theoretical |

MZ31, MZ01, H11SSL-i are Gen3 boards; CPU capability does not override board design. Rome and Milan both DDR4/Gen4. 7252/7282 four-channel-optimized caveat: [AMD-hosted engineering paper](https://docs.amd.com/api/khub/documents/aRIkW_q8Z95NxbiUsmuXhw/content). [MZ32 specs](https://www.gigabyte.com/Enterprise/Server-Motherboard/MZ32-AR0-rev-1x). Rome build $1.4–1.6K excluding GPU after case/cooler/PSU/SSD allowance. A fully loaded old server can draw substantial idle/operating power.

PCIe payload (per direction): Gen3 x8 7.88 GB/s; Gen3 x16 = Gen4 x8 ~15.75; Gen4 x16 = Gen5 x8 ~31.51; Gen5 x16 ~63.02. RTX 4060 Ti and 5060 Ti are electrically x8; RX 9060 XT x16. Arc B580 is Gen4 x8 and older firmware ReBAR support needs verification.

## Anchor experiments

### Same 5950X / 128GB DDR4, Strata 0.1.43.1, IQ3_S, 32K

| GPU | PP tok/s | TG tok/s | VRAM |
|---|---:|---:|---:|
| 2070 Super | 258 | 41.8 | 8 |
| 3080 | 1530 | 64.8 | 10 |
| 4080 Super | 3044 | 90.2 | 16 |
| 5080 | 3195 | 105.0 | 16 |

[Source](https://github.com/Niko1221/Strata/issues/2314). Tail-skipping setting unclear. Gains Turing→Ampere: +55% decode, +493% prefill; Ampere→Ada: +39%, +99%; Ada→Blackwell: +16%, +5%. At $650 host / $465 3080, 4080S decode/$ threshold ~$902. Blackwell deserves a separate native-FP4 engine comparison.

### Real Xeon / dual 5060 Ti

E5-2690 v4, 4x32GB DDR4-2133, Strata 0.1.39, IQ3_XXS, warmed expert cache, synthetic code-explanation requests with 256 outputs.

| Context | PP | TG | TTFT |
|---|---:|---:|---:|
| 4K | 911 | 84.8 | 4.54 s |
| 32K | 2087 | 86.5 | 15.82 s |
| 128K | 2440 | 83.8 | 52.87 s |

[Source](https://github.com/Niko1221/Strata/pull/508). This is the strongest direct cheap-host evidence, not a generic prediction for every 128GB Xeon.

### RX 9070 XT, Radiance, same host, PCIe 4.0 sweep

| Link | PP | TG |
|---|---:|---:|
| x16 | 1857 | 41.6 |
| x8 | 924 | 19.4 |
| x4 | 461 | 10.3 |

[Source](https://www.reddit.com/r/LocalLLM/comments/1xg8xwh/comment/19srh6maq0kw3/). Streaming exposed; strong reason to avoid bandwidth-limited slots in that engine. This is not the Strata performance scaling law.

### Other discrete anchors

| Hardware / engine | Approximate PP | TG | Caveat |
|---|---:|---:|---|
| 8700G / 7900 XTX, Strata 0.2.20 | 2575–2911 | 71.6–85.8 | default vs tuned IQ3_S DFlash2; tuned numerical behavior differs |
| 5800X3D / 9070, Strata | ~600–804 | 58 | IQ3_XXS |
| 5600X / A750, Strata | 110 | 18.7 | IQ3_XXS |
| 5600 / B580, Strata | not recorded | 18–21 | IQ2_XS, Windows port |
| dual B60 / B70 | not recorded | 30–35 / 40–48 | UD-Q4_XL; different hosts |
| Threadripper 3970X, dual 3090, QEngine | 4370 @10K; 5440 @90K | 203 prose / 234 code | custom INT4/INT8, NVLink, patched P2P |
| 9900X/96GB DDR5, dual 5070 Ti, capy-flash | 4830 @55K | 155 | developer agent replay, NVFP4 |
| 7F52/256GB DDR4-3200, dual 5080, capy-flash | 5540 @131K | 141–144 | independent agent replay |
| E5-2686 v4/247GiB, dual R9700, Radiance | ~3800 @38K | 154–156 | version 1.11, FP8/IQ4R, MTP, warmed, lossy prefill option |

See catalog observation records for direct links. QEngine P2P/NVLink and Radiance pack compatibility must be reproduced. No generic two-card scaling claim.

### Capacity crossover: 5060 Ti 16GB vs 5070 12GB (historical Strata IQ3_S report)

| GPU | Context | PP | TG |
|---|---:|---:|---:|
| 5060 Ti | 128K | 1774 | 84.9 |
| 5070 | 64K | 2436 | 89.5 |
| 5060 Ti | 192K | 1795 | 81.4 |
| 5070 | 192K | 1877 | 77.8 |

The direct source URL was not retained in visible text (original chat citation `turn178002search0`); treat as an unverified archived lead until the source is recovered. The first pair has unequal contexts; the 192K pair is closer. 5070 offers 672 GB/s against 448 for 5060 Ti, but 4GB less VRAM. Do not infer the same crossover in all engines or quantizations.

## Unified-memory comparators

| System | Cost anchor | Representative PP/TG used in simulator | Note |
|---|---:|---|---|
| Strix Halo 395 128GB | $3100 | 1700 / 58 | Halogen ht43 community report ~2000 PP, 65.8 prose / 100.6 code; context/quality differ |
| M5 Max 128GB | $5100 | 3000 / 82 | oMLX Nov 25 oQ4e-MTP: 32K 3358/86.2, 128K 3234/76.4 |
| DGX Spark 128GB | $6950 | 900 / 40 | approximate older comparison, verification needed |

M5 exact source [oMLX](https://omlx.ai/benchmarks/performance/u49mh3ed), re-opened in this archive session. Code (Python), 8-bit KV, Lightning MTP, INT8 activation prefill. Other independent submissions vary substantially. Strix [community source](https://community.frame.work/t/strix-halo-inference-engines-measured-on-one-box-halogen-hipengine-hrx-vs-llama-cpp-vulkan-plus-inkling-2-mini-and-gemma-4/86470). New engines make older general-runtime comparisons obsolete; model variants, quantization and workload need control.

## Original simulator inputs (exact representative points)

| Build | $ | PP | TG |
|---|---:|---:|---:|
| Xeon + 3080 | 1150 | 1250 | 58 |
| Xeon + 5060 Ti | 1400 | 1150 | 65 |
| Xeon + 4080S | 2050 | 2400 | 85 |
| Xeon + 2x5060 Ti | 2250 | 2087 | 86.5 |
| Rome + 2x5070 Ti | 4250 | 4250 | 140 |
| 2x3090 / QEngine | 4950 | 4800 | 218 |
| Xeon + 2xR9700 | 5000 | 3800 | 155 |
| Strix Halo | 3100 | 1700 | 58 |
| M5 Max | 5100 | 3000 | 82 |
| DGX Spark | 6950 | 900 | 40 |

Full single-GPU and multi-GPU estimate ranges are in `data/catalog.json`. Fixed rate models are illustrative. Acquisition cospa conclusion: approximately 2–3x decode/$ and 1.5–2x prefill/$ versus Strix Halo for cheap DDR4 candidates, with mixed quality/settings. At four-bit matched quality, the advantage may narrow.

## Four-bit and RAM caveats

Reported Strata host expert memory: UD-IQ4_XS ~72GB; UD-Q4_K_XL ~88GB; UD-Q5_K_XL ~108GB; UD-Q6_K_XL ~118GB; Q8_0 ~136GB. [Model guide](https://github.com/Niko1221/Strata/blob/main/docs/MODELS.md). Host requirements do not represent total system memory; allow n-gram storage, runtime, context and OS overhead. Larger cheap DDR4 configurations may help with high precision, but no claim of speed parity without a matched-quality test.

## Model of bottlenecks

`T_decode ≈ T_resident_GPU + T_exposed_host + T_sync`. Exposed streaming time approximates `(1 - cache_hit) * routed_weight_bytes / sustained_PCIe_bandwidth`; overlapped work does not add directly. The routed byte amount and cache hit are workload-, engine-, context-, and quant-specific. Do not substitute nominal model size. A practical future benchmark should log actual H2D/D2H traffic, CPU expert time, GPU utilization, bandwidth, cache hits, context and wall power. Use identical full model, controlled quantization, same workloads, and quality checks. Tail skipping and pruned "Coder" models must be flagged separately.
