---
status: current
owns: Current ways to run Mistral 5 Nano / NemoChonk Nano 95B-A7B on AMD Strix Halo (gfx1151), discrete RDNA3 Radeon RX 7900 XT/XTX and PRO W7900 (gfx1100), and NVIDIA DGX Spark / GB10 (sm_121), with published throughput, memory, quality, and run recipes.
---
# NemoChonk Nano (Mistral 5 Nano 95B) on Strix Halo, RDNA3 (W7900 / 7900), and DGX Spark / GB10

Snapshot: **2026-12-21**. Scope: `mistralai/NemoChonk-Nano-95B-A7B-Preview`
(95.2B total, ~6.7B active, 1M context, Pixtral vision, native MXFP4 routed
experts, depth-3 MTP head, Tekken v15 tokenizer; checkpoint snapshot
`9cd610c3f4de49ebdaed5ca745acee74757713d6`). The Mistral 5 Ecosystem
Open-Weight License applies to the weights (modified MIT; Model-as-a-Service or
organizations above $1B annual revenue need a separate agreement). This review
covers AMD Strix Halo (`gfx1151`), discrete RDNA3 Radeon RX 7900 XT/XTX and
Radeon PRO W7900 (`gfx1100`), and single NVIDIA DGX Spark / GB10 (`sm_121`).

Every external throughput and quality number below is **author-reported** by
the engine project and has not been reproduced in this repo. The projects use
different prompts, output lengths, packs, context settings, sampling, and
concurrency protocols, so rows are leads, not a controlled leaderboard. For DGX
Spark, the exceptions are one community same-harness comparison on a single host
and the SparkModelBench leaderboard's separate community runs, both labeled as
such; neither is a vendor-controlled leaderboard. For the general engine
landscape, see [External inference engines](EXTERNAL-ENGINES.md).

## Short answer

### Strix Halo summary

- **Fastest published single-stream default:** [Crucible](#crucible) with its
  4.41 bpw NemoChonk pack and MTP-5/3. Its Dec 19 HTTP sweep measured
  **78.2 tok/s greedy / 76.5 tok/s sampled** at one stream, **2,515 tok/s** cold
  16K prefill, and **194.3 / 187.2 tok/s aggregate** at eight streams.
  `--lookup 7` reaches **155.9 tok/s** on a verbatim-copy workload (146.5 with
  short thinking), but that is a copy-specific upper bound, not prose speed.
- **Other top single-stream option:** [faf](#faf-fastasfuck) (formerly
  fastasfuck) claims **84.7 tok/s solo greedy** (EN mean) and **2,137 tok/s**
  16K prefill with its `speedy-ht4` pack. Its prompt set and protocol differ
  from Crucible's, so test both on your own workload.
- **Most published concurrent and long-context capacity:** [libosmos](#libosmos)
  runs up to 16 streams and measured 1M-token prefills. Its `--q8-dense` pack
  measured **140.0 tok/s drafted at S=8** and **169.6 tok/s at S=16**; the
  faster `--int4` pack measured **154.0 / 198.8 tok/s** but trades quality
  (KLD 0.117 vs 0.0033). It reports 10/10 planted + 1/1 unplanted multi-needle
  recall at 1,015K.
- **Native safetensors / simplest integration:** [hipEngine](#hipengine) runs
  the original checkpoint directly and measured **27.8 tok/s AR / 32.9 tok/s
  MTP** (512 input / 128 decode), **897 tok/s** prefill, up to eight requests,
  with tools and vision. The experimental
  [`lucasmcoleman/nemochonk-gufo-extension`](#gufo-extensions) also reads the
  original safetensors and measured **35.4 tok/s AR / 53.7 tok/s MTP-2**
  (opt-in 4-bit dense copy: 46.2 / 63.6), but supports one request at a time.
- **Portability or smaller memory:** [Strata](#strata) runs from 10 GB VRAM +
  system RAM and measured 32–36 tok/s / 410–471 tok/s prefill on Strix Halo.
  [Project Maya](#project-maya) supports 96–192 GB Strix/Gorgon Halo but has no
  Strix Halo benchmark row. [llama.cpp](#llamacpp) merged NemoChonk support on
  Dec 17–18, 2026, but no Strix Halo benchmark has been published yet. DS4
  added a ROCm `gfx1151` path, but its published 64 GB Strix Halo results are
  SSD-streaming only (5.19 tok/s baseline / 4.61–4.59 MTP; 2.0–4.6 tok/s
  prefill).
- **Not a Strix Halo route today:** upstream vLLM and Mistral's vLLM fork. The
  fork's NemoChonk path rejects ROCm `gfx1151` quantization and capability
  checks and depends on NVIDIA FlashInfer/CuTe-DSL kernels.

### W7900 / 7900 XT / 7900 XTX summary

- **Fastest published 7900 XT 20 GB setup (single card + RAM offload):**
  [Strata](#strata-gfx1100) 0.2.36.1 / `strata-nemochonk` 0.1.88
  (`hip-rx7900`), Compact pack, 128K context, DMTP-5: **88.3 tok/s decode**
  (**70.3** plain) and **925.7 / 1,266.3 tok/s** prefill at 4K / 32K. Compact
  is 35.53 GiB with ~30.7 GiB of experts; what does not fit in 20 GB runs from
  host RAM.
- **W7900 48 GB:** same `gfx1100` HIP binary; no published NemoChonk benchmark
  found. Compact (35.53 GiB) and Maya-S (38.6 GB) fit fully in VRAM; Maya-M
  (45.9 GB) is borderline; Ultra (47.22 GiB) and Maya-L (60 GB) do not fit.
  Projection only: the 32 GB RDNA4 R9700 row in the same Strata table is
  118.5 tok/s Compact DMTP-5.
- **Two cards:** a W7900 + 7900 XT (68 GB) holds Ultra/Maya-M/Maya-L in VRAM
  and is the fastest capacity layout, but on AMD today only [Project
  Maya](#project-maya-gfx1100) splits NemoChonk across cards (layer split for
  mixed cards, HIP TP=2 for same-kind cards). Strata's `--peer-device` /
  `--peer-pool` path is CUDA-only and its HIP build runs one card; the launcher
  also plans single-GPU for NemoChonk. No measured AMD dual-card NemoChonk
  result was found.

### DGX Spark / GB10 summary

- **Best-documented single-Spark default:** [SparkChonk](#sparkchonk) 0.4.1 in
  Spark mode: original checkpoint, 1M context, vision, 16 active lanes / 32
  slots, pure BF16 KV. Its 0.4.0 receipts measured **75.5 code / 72.7 prose /
  118.0 structured tok/s**, **6,287–6,513 tok/s** cold prefill, **285.5 tok/s**
  aggregate at C=8, 11/12 quality and 24/24 two-hop needles. Strict mode keeps
  every target weight unmodified with pure BF16 KV at **45.1 / 42.4 / 76.2
  tok/s** and 4.4–4.5K prefill. AGPL-3.0.
- **Current SparkModelBench #1 (community run):** [Sparkles](#sparkles) v3.6.0
  leads the NemoChonk Nano TP=1 board at **96.7 SparkIndex** (SparkChonk 0.4.0
  is #2 at 90.3). It serves the official Preview checkpoint with modified
  precision (MXFP4 experts, MSE-NVFP4 dense, FP8 KV, NVFP4 MTP draft) and
  measured **96.1 code / 97.1 prose / 148.0 structured tok/s**, **8,604 tok/s**
  cold prefill at 32K, **293.5 tok/s** aggregate at C=8, 10/12 quality and
  24/24 two-hop needles, uncapped at stock boost. MIT; community submission,
  not a vendor-controlled run.
- **Fastest author-claimed single-stream:** [Relay-Engine](#relay-engine) (84.6 prose /
  104.3 code / 130.4 math with NVFP4 trunk and MXFP4 experts;
  source-available) and [ZackO2o Hyper-Blackwell
  v8](#other-dgx-routes) (89.8 code / 88.5 prose / 122.2 long on an uncensored
  derivative; 33 patches; unreproduced). Sparkles's SparkModelBench numbers
  above are the current standardized-harness lead; these two claims use
  different protocols. For the official checkpoint on vLLM,
  [0x666c6f](#0x666c6f-vllm-fork) reports **84.28 tok/s** c1 / **299.48** c8 on
  its production combo (3-bit experts, adaptive top-k, Q2 head screen) and
  **69.92 / 228.32** with the weight-preserving stack (INT4-g32 base, no
  3-bit/adaptive); [tonyd2wild](#tonyd2wild-vllm-fork) E32 reports **71.5 c1 /
  90.8 c4**, 294/300 GSM8K and a 1M needle pass; [sojufx](#sojufx-nvfp4-vllm)
  reaches **76.1 / 73.3** c1 and **170.3 / 165.1** c4 at KL 0.0888.
- **Best long-context and multi-stream:** [Nosia Nano](#nosia-nano) 9.0.0 (4
  sessions × 512K: 2,238.7 prefill / 57.7 decode at 524,000; 4×524K aggregate
  2,225 prefill / 66.1 Σ decode; TEB 95 highest in the independent forum run);
  [Tandem](#tandemengine) H2 (8 lanes × 1M; best 8×524K wall 1,788.1 s,
  aggregate prefill 2,345.5; 2,459.4/45.7 at 524K; TEB 93); [Basalt](#basalt)
  (8 slots; 4,964 prefill / 69.5 decode at 32K; 8×32K 4,736 prefill / 263.9 Σ
  decode; 524K drops to 35.7); [0x666c6f](#0x666c6f-vllm-fork) vLLM (1M needle
  pass at 1,047,988; 1M config 2.83M GPU KV tokens, 2.70× max concurrency).
- **Best prefill:** Sparkles **8,604** @ 32K (SparkModelBench, uncapped);
  SparkChonk **6,287–6,513** @ 8–32K; Basalt **4,964** @ 32K;
  Nosia **4,582** @ 16K; sojufx ~**4,140** @ 24K; 0x666c6f **3.6–4.3K**
  (run spread); tonyd2wild **3.2–3.3K**; TensorFold **2,773** @ 19K; Relay
  **1,350** @ 256 rows.
- **Most complete vLLM routes:** [tonyd2wild](#tonyd2wild-vllm-fork) (original
  checkpoint, 1M, vision, tools, MTP3, 17/17 checks, 1M needle pass, 5.06M KV
  tokens) for a ready recipe; [0x666c6f](#0x666c6f-vllm-fork) for more speed
  through opt-in flags (Apache-2.0; weight-modifying unless 3-bit/adaptive are
  left off); [dedene](#dedene) for a conservative reference-fidelity Docker
  Compose (BF16 trunk + MXFP4 experts, MTP2, 34.5 weighted / 41.2 c1 / 94.8 c4,
  prefill 2,984 @ 32K, KL within stock noise).
- **Not ready or unverified:** stock Mistral vLLM fork (18–27 tok/s before
  patches, ~4 min startup); upstream vLLM/SGLang/TensorRT-LLM (no working
  NemoChonk GB10 path; open PRs target B300/H200 or GB300/SM120); llama.cpp
  merged support Dec 17–18 but no GB10 benchmark found; NInfer lists no
  NemoChonk model in its supported table; two-Spark TP=2 recipes are out of
  scope for the single-Spark tables.

## Strix Halo: packs, filesize, and quality vs the released model

The released checkpoint is **63.33 GB (58.98 GiB)** across four safetensors
shards: BF16 trunk/dense weights, native MXFP4 routed experts, and checkpoint
FP8 indexer/KV metadata. Engines that read it directly show that shared size;
engines with their own packs show their pack sizes. Sizes below are on-disk
model files, not peak runtime memory (KV cache and runtime buffers are in the
rate tables).

| Engine | Pack / quantization | Filesize | KLD / Top-1 vs released model (author-reported) |
| --- | --- | --- | --- |
| Crucible | Default `4.41 bpw`: native MXFP4 experts + load-time Q4/Q5/Q6 body, Q8_G64/Q6 head. `CRUCIBLE_EXACT=1` keeps raw scales and original MXFP8/BF16 projections | 52.69 GB (49.07 GiB) text+MTP; 3.34 GB vision (loaded by default; `--no-vision` skips it); exact mode 59.94 GB (55.83 GiB) text+MTP | 0.01101 nats over 162 rows (96.9% top-1, 157/162); 0.01315 nats over 288 held-out OOD rows (95.8% top-1, 276/288); measured vs `CRUCIBLE_EXACT=1` (original precision path) |
| faf (fastasfuck) | `speedy-ht4`: native MXFP4 experts + HT4 4.0 bpw body + Q8_G64 latent/head/MTP/embed. `near_native`: native MXFP4 experts + Q8_G64 body | `speedy-ht4` 54.06 GB (50.34 GiB); `near_native` 55.84 GB (52.01 GiB); vision 3.34 GB (3.11 GiB) | vs unquantized BF16 body + native MXFP4 experts: `speedy-ht4` WT2 4k 0.00897 / OOD 8k 0.01617 (96.76% top-1); `near_native` WT2 0.00202 / OOD 0.00336 (98.68% top-1) |
| libosmos | Base `nemochonk-nano` lossless: native MXFP4 experts + MXFP8 attention/shared + BF16 GDP/dense/latent/head. `--q8-dense` adds a Q8_0 dense overlay; `--int4` is a runtime W4A4 repack | Base 58.5 GB; `--q8-dense` 61.6 GB (58.5 + 3.1 GB overlay); `--int4` adds no file; `--vision` +3.3 GB | `--q8-dense` 0.0033 vs BF16; `--int4` 0.117 (88.3% top-1); base lossless pack preserves source precision |
| hipEngine | Reads original safetensors directly; default builds W8 symmetric INT8 dense decode copies in memory, keeps BF16 trunk for prefill, native MXFP4 experts, checkpoint FP8 indexer/KV | Original 63.33 GB (58.98 GiB); no extra pack file; W8 copy size not published | No KLD published; ΔNLL +0.00163 vs BF16 strict over 3,267 tokens, 98.56% top-1 agreement (16/16 retrieval; 16/18 vs 15/18 task battery) |
| Gufo + lucasmcoleman extension | Reads original safetensors directly; 8-bit dense baseline built in memory; `NEMOCHONK_DENSE4=1` adds a 4-bit dense copy | Original 63.33 GB (58.98 GiB); no extra pack file; 4-bit copy uses +1.92 GB memory | No KLD published; perplexity -1.58% to +0.73% vs BF16 vLLM (8-bit dense), +0.94% with 4-bit sim; top-choice 95.9% / 92.7% |
| Gufo + gufochonk extension | GGUF: Q8_0 dense + native MXFP4 experts; MTP-3 sidecar; BF16 Pixtral projector | Trunk ~53.4 GB; MTP 1.80 GB; vision 3.38 GB | No KLD or perplexity sweep published; functional/retrieval checks and bitwise parity vs llama.cpp HIP |
| Strata | Ultra: experts 4.02 bpw, dense 8.19/8.66 bpw + BF16 (~4.26 bpw overall); Compact: experts 2.92 bpw, dense 8.19/6.19 bpw + BF16 (~3.21 bpw overall) | Ultra 50.70 GB (47.22 GiB); Compact 38.15 GB (35.53 GiB); DMTP5 1.08 GB; vision 1.74 GB | vs original model, 5,760 tokens, full 262,144 vocab: Ultra 0.0097 (98.25% top-1); Compact 0.0418 (94.58% top-1) |
| llama.cpp | Official GGUF `MXFP4`: routed experts MXFP4, other quantizable tensors Q8_0; MXFP4 MTP sidecar; Q8_0 mmproj. `Q2_K` variant: routed down experts Q2_K, up experts MXFP4 (no imatrix) | `MXFP4` 53.38 GB (49.72 GiB); MTP 3.53 GB (3.29 GiB); mmproj 1.83 GB (1.70 GiB); `Q2_K` 44.22 GB (41.19 GiB) | No KLD or perplexity published; no Strix Halo benchmark |
| Project Maya | Maya-L: MXFP4 as published (bit-for-bit original); Maya-M: IQ3_S; Maya-S: IQ2_M; same vision file for all three | Maya-L 60.0 GB; Maya-M 45.9 GB; Maya-S 38.6 GB; vision 3.34 GB (download all files: 63.3 / 49.3 / 42.0 GB) | vs original model's own predictions, 80 held-out texts / 121K tokens: Maya-L 0 (original weights, 100% top-1); Maya-M 0.0197 (95.0%); Maya-S 0.0444 (92.7%) |

Reference baselines differ across engines: Crucible measures against its exact
runtime, faf against BF16 body + native MXFP4 experts, libosmos against
BF16/reference, and Strata and Maya against the original model's predictions.
These are not controlled cross-engine comparisons. vLLM (upstream and
Mistral's fork) has no working `gfx1151` path in this snapshot, so no pack is
listed.

## Strix Halo: published rates

Quantization, filesize, and KLD for each pack are summarized in
[Strix Halo: packs, filesize, and quality vs the released model](#strix-halo-packs-filesize-and-quality-vs-the-released-model).

### Prefill, plain decode, and MTP/drafted decode

| Engine / version | Prefill | Plain decode (AR) | MTP / drafted decode | Conditions |
| --- | ---: | ---: | ---: | --- |
| Crucible v0.50.0 sweep, Dec 19 (current v0.51.3, Dec 20), `4.41 bpw` | 2,515 tok/s @ 16K; 2,422 @ 32K | 53.65 greedy / 53.79 sampled (v0.46.7 direct bench; not in v0.50.0 sweep) | 78.2 greedy / 76.5 sampled (MTP-5 / MTP-3) | Radeon 8060S, 128 GB, ROCm 10.2; v0.50.0: 2 prompts × 256 tokens, default thinking, lookup=0, 3-run median; AR row is a different version and prompt set |
| faf v2.1.0, Dec 20, `speedy-ht4` / `near_native` | `speedy`: 2,137 @ 16K; 2,089 @ 32K; 1,940 @ 128K. `near_native`: 2,005 @ 16K; 2,035 @ 32K; 1,915 @ 128K | Not published (benchmarks run MTP + suffix drafting) | `speedy`: 84.7 solo greedy EN mean (78.7 All-6; up to 97.2 P1); `near_native`: 70.5 (All-6 65.8) | Ryzen AI Max+ 395, 128 GB LPDDR5X-8533, bare metal; T=0, n=5, MTP + two-stage Act-PCA heads + suffix drafting |
| libosmos v0.34.3, Dec 20, `nemochonk-nano` | `--q8-dense`: 2,007 @ 4K; 1,722 @ 128K; 721 @ 1M. `--int4`: 2,067 @ 4K; 1,794 @ 128K; 800 @ 1M. Lossless: 1,921 @ 4K; 1,664 @ 128K; 710 @ 1M | `--q8-dense`: 34.6 @ 4K; 33.3 @ 128K; 25.9 @ 1M. `--int4`: 36.4 @ 4K; 34.7 @ 128K. Lossless: 24.6 @ 4K; 24.0 @ 128K | `--q8-dense`: 64.6 @ 4K; 54.4 @ 128K; 33.9 @ 1M. `--int4`: 58.3 @ 4K; 55.6 @ 128K; 30.9 @ 1M. Lossless: 50.7 @ 4K; 42.6 @ 128K; 31.4 @ 1M | `decode_bench` 2K prompt / 128 decode, 32K context (S=16 at 64K); Ryzen AI Max+ 395 128 GB, ROCm 7.15+, performance profile |
| hipEngine v0.10.0, Dec 20, original safetensors | 897 @ 512 | 27.8 AR (512 in / 128 out; prefix cache off); 26.81 in 9-prompt server suite | 32.9 MTP (separate 24-token greedy adaptive run); 32.62 in 9-prompt server suite (47.28% acceptance) | Radeon 8060S 120 GB, ROCm 10.2.0; main run and 9-prompt suite (`max_tokens=192`, context 8192, capacity 1) are separate |
| Gufo + lucasmcoleman v0.2.0, Dec 20, 8-bit dense / `DENSE4` | 1,243 @ 1K; 1,313 @ 4K; 1,263 @ 12K | 8-bit: 35.4 @ 128; 34.6 @ 4K. `DENSE4`: 46.2 @ 128; 45.2 @ 4K | 8-bit MTP-2: 53.7 @ 128; 49.5 @ 4K; 61.5 @ 12K. `DENSE4` MTP-2: 63.6 @ 128; 58.6 @ 4K; 70.1 @ 12K (3 drafts 72.0) | Ryzen AI Max+ 395 128 GB, `gfx1151`, ROCm 7.2.2; greedy, one sequence; experimental, one request at a time |
| Gufo + gufochonk Dec 17, GGUF Q8_0 dense + MXFP4 experts | 597 @ 30.6K; 654 @ 3.2K retrieval | 26.4 trunk-only @ 30.6K (25.4 arithmetic; 28.1 code; 24.5 retrieval) | MTP-3: 41.4 @ 30.6K; 49.1 @ 3.2K retrieval; 46.1 short arithmetic; 36.6 code | Ryzen AI Max+ 395 128 GB, Fedora 44, ROCm 10.2, 32,768 context, one slot, greedy |
| Strata 0.2.35+, Ultra / Compact | Ultra 410 @ 4K; Compact 471 @ 4K | Ultra 32; Compact 34 | Ultra 33 with DMTP5; Compact 36 with DMTP5 (~1.56 tokens/verify) | Strix Halo, one chat at a time, greedy, 8 chat prompts up to 200 output tokens |
| llama.cpp support merged Dec 17–18 (#35028, #35052), GGUF MXFP4 | No Strix Halo row | No Strix Halo row (PR test row is Metal: 25.40 AR) | No Strix Halo row (PR test row is Metal: 28.64 MTP) | No Strix Halo benchmark or quality report yet; gufochonk's Vulkan BF16-dense baseline was 326 prefill / 19.8 decode at 30.6K |
| Project Maya v1.2.34, Dec 20, Maya-L/M/S | No Strix Halo row | No Strix Halo row | No Strix Halo row | Supports 96–192 GB Strix/Gorgon Halo, built-in MTP drafter, up to 8 parallel requests; README benchmark table has no Strix Halo entry |

Notes that change how to read the table:

- **Crucible** also reports direct-engine numbers on other prompts: v0.48.1
  measured 82.3 tok/s on prose, 88.4 on code, 97.4 on math (T=0, MTP-3), 102.5
  with `--lookup 7`, and 221.6 tok/s aggregate at C=8 T=0. Its v0.46.7 verbatim
  copy sweep measured 155.9 tok/s with `--lookup 7` and `[THINK][/THINK]`
  closed (146.5 with normal short thinking). Its default packed path is not the
  `CRUCIBLE_EXACT=1` raw-scale path; exact mode exists for comparison.
- **faf** keeps all 512 routed experts in native MXFP4 in both packs. Its
  `speedy-ht4` quality is 0.00897 WikiText-2 KLD / 0.01617 held-out OOD KLD
  (96.76% top-1); `near_native` is 0.00202 / 0.00336 (98.68% top-1). Its
  multi-slot figures are from the 2.0.0 configuration; the newer
  `chunk-shared=512, prefill-yield=4` default raised its 3D+1P mixed case from
  5.61 to 14.31 tok/s/slot.
- **libosmos** quotes 59.8 GiB all-resident at 1M context for `--q8-dense`,
  62.4 GiB lossless, and 64.2 GiB for `--int4`. Quality is KLD 0.0033 for
  `--q8-dense` and KLD 0.117 (88.3% top-1) for `--int4`. Its coding-session replay measured 63.2 tok/s
  greedy (`--q8-dense`) and 63.8 sampled / 61.4 greedy (`--int4`); that is a
  session metric, not the pure `decode_bench` rate.
- **hipEngine**'s 9-prompt server suite (`max_tokens=192`, context 8192,
  capacity 1, explicit `speculative_mtp`) measured 32.62 tok/s MTP vs 26.81 AR
  (1.22x, 47.28% draft acceptance; 1.02x–1.51x per prompt). W8 production vs
  BF16 strict was +0.00163 combined ΔNLL over 3,267 tokens, 16/16 retrieval,
  and 16/18 vs 15/18 on its 18-prompt task battery.
- **Gufo extensions** are community add-ons, not part of the tested Gufo
  release. The original-safetensors extension is experimental, `gfx1151` only,
  and only `--sessions 1` was measured; its 8-bit perplexity stayed within -1.58% to +0.73% of
  a BF16 vLLM reference, and the opt-in 4-bit dense simulation cost +0.94%
  perplexity (92.7% top-choice agreement vs 95.9% at 8-bit). The GGUF extension
  did not run a perplexity sweep for Q8_0 dense, only functional/retrieval
  checks and bitwise parity against llama.cpp HIP.

### Concurrent decode and long context

| Engine | Concurrent decode | Long context / memory | Quality and caveats |
| --- | --- | --- | --- |
| Crucible | C=8: 194.3 greedy / 187.2 sampled aggregate (MTP-5/3, 1,536 tokens, accept 1.01, e2e 168.0 / 162.8) | 1M context supported; 32K prefill 2,422 tok/s; default vision tower uses ~3.3 GiB (`--no-vision` skips it) | Exact speculation verified by the target; `--streams 1..8`; per-slot context defaults to 1M/streams |
| faf | 4 slots: 125.8 aggregate (38.8/slot); 2 slots: 104.5 (59.4/slot) — 2.0.0 config; 3D+1P 14.31 tok/s/slot with new chunking | 1M native context; 128K prefill 1,940 tok/s; Q8 KV pool 2M total / 1M per slot on 4-slot plan | `speedy-ht4` KLD 0.01617 OOD; `near_native` 0.00336; T=0 6/6 SHA-256 identity |
| libosmos | Drafted S=1/4/8/16: 64.6/106.9/140.0/169.6 (`--q8-dense`), 58.3/115.5/154.0/198.8 (`--int4`), 50.7/91.6/123.3/148.5 (lossless) | 1M prefill 721 (`--q8-dense`) / 800 (`--int4`) / 710 (lossless) tok/s; drafted decode at 1M: 33.9 / 30.9 / 31.4 tok/s | 10/10 + 1/1 multi-needle recall @ 1,015K (`--int4` and lossless); `--int4` KLD 0.117 vs `--q8-dense` 0.0033 |
| hipEngine | AR C=1/2/4/8: 27.0/41.3/62.7/81.3; MTP C=1/2/4/8: 53.1/73.2/90.2/96.7 (all drafts accepted on repeated 64-token prompts; distinct 8-prompt MTP 59.8 vs AR 74.3) | Default resident context 8192; qualified to 32,768; paged KV + radix prefix cache; 512-token prefix reuse | Explicit MTP only; automatic MTP off because mixed batches can be slower; grammar/JSON close/logprobs require AR |
| Gufo + lucasmcoleman extension | One request at a time | 243K prompt: 1,027 tok/s prefill, 52.7 tok/s decode; 57.4 GiB GTT at 65K context, 59.6 GiB at 262K | MTP-2 default; 8-bit dense baseline; `DENSE4` trades accuracy for +10–17 tok/s |
| Gufo + gufochonk extension | One request at a time | 30.6K: 597 prefill / 41.4 decode; vision chart 43.6 decode | Q8_0 dense not perplexity-swept; bitwise parity vs llama.cpp HIP |
| Strata | One chat at a time | 1M max context (131K default); runs from 10 GB VRAM + 32/48 GB RAM | Ultra KLD 0.0097 (98.25% top-1); Compact 0.0418 (94.58% top-1) |
| Project Maya | Up to 8 parallel requests (`--parallel`) | 96–192 GB Strix/Gorgon Halo, 1M context, on-demand pictures | No Strix Halo benchmark row; Maya-M/S KLD and top-1 vs original are in the pack table above |
| llama.cpp | No Strix Halo row | 1M context support in model; PR verified 128K baseline / 64K with MTP on Metal | Support landed Dec 17–18; no Strix Halo performance or quality report yet |

## Strix Halo: run recipes

All commands assume a 128 GB Strix Halo (`gfx1151`) with ROCm configured and
the TTM/GTT memory limits raised. Check each project's current quickstart for
the exact kernel parameters and GPU group permissions.

### Crucible

Fastest published default in this snapshot; 96 or 128 GB, Linux x86_64, ROCm
10.2.

```sh
# Prebuilt installer (or clone v0.51.3 and run ./crucible setup)
curl -fsSL https://raw.githubusercontent.com/jaedync/crucible-strix-halo/main/install.sh | bash

./crucible pull nemochonk
./crucible serve nemochonk                 # 4.41 bpw pack, MTP-5 greedy / MTP-3 sampled
```

Useful flags:

- `--streams 8 --ctx 131072` for eight concurrent streams (or `--streams 4
  --ctx 262144` for 262K each; the default divides 1,048,576 by streams).
- `--lookup 7` for copy/suffix-heavy workloads; it is an optional draft source,
  not a general decode speedup.
- `--no-vision` to avoid loading the ~3.3 GiB Pixtral tower for text-only use.
- `--mtp-window 0` or `"spec": 0` to disable speculation.

### faf (fastasfuck)

128 GB, Arch-compatible Linux; AGPL-3.0; `.faf` packs.

```sh
git clone https://github.com/Cheblan/faf && cd faf
git checkout "$(git describe --tags --abbrev=0)"   # 2.1.0 at this snapshot
cmake --preset prod && cmake --build --preset prod

hf download Cheblan/NemoChonk-Nano-95B-A7B-Preview-faf \
  --local-dir /models/NemoChonk-Nano-95B-A7B-Preview-faf --max-workers 16
build/prod/faf-server --config deploy/faf-server.mistral5-nano.conf
```

The default config selects `weights_speedy_ht4.faf`; switch the `weights` line
to `weights_near_native.faf` for the higher-fidelity Q8_G64 body. The config
uses Q8 KV, 1M/slot context, MTP with two-stage Act-PCA heads, and lossless
suffix drafting. Add `vision = on` (already the default in the shipped config)
to load the 3.11 GiB Pixtral `vision.faf`.

### libosmos

128 GB, Linux, ROCm 7.15+, NVMe `O_DIRECT`; MIT.

```sh
echo 'options ttm pages_limit=29637704' | sudo tee /etc/modprobe.d/ttm.conf
# reboot once, then:
git clone --recursive https://github.com/mrsirg97-rgb/libosmos.git
cd libosmos
python3 tools/install/osmos_install.py --doctor
python3 tools/install/osmos_install.py nemochonk-nano --q8-dense --serve
```

The installer writes defaults and starts `osmos-api` on
`http://127.0.0.1:8091`. For maximum published speed, use `--int4` (whole-engine
W4A4, KLD 0.117) instead of `--q8-dense` (KLD 0.0033); add `--vision` for the
Pixtral encoder. Set `"parallel": 8` or `16` in `osmos.json` for concurrent
streams. Keep the machine cool and in open air; the README warns that sustained
runs on a warm desk can throttle the GPU.

### hipEngine

Original safetensors, `gfx1151` only, up to eight resident requests; AGPL-3.0.

```sh
pip install hipengine==0.10.0
hipengine serve --model /models/NemoChonk-Nano-95B-A7B-Preview \
  --backend hip_gfx1151 --served-model-name nemochonk \
  --max-context-tokens 8192 --max-active-requests 1
```

Pass `--max-active-requests 8` for batched serving and
`"speculative_mtp": true` on eligible text requests for the built-in draft
head. No GGUF conversion or separate vision projector is needed; the first
image request loads Pixtral lazily. Use ordinary decoding for grammar
constraints, JSON close forcing, or logprobs.

### Gufo extensions

**Original safetensors** (`lucasmcoleman/nemochonk-gufo-extension`, v0.2.0,
experimental, MIT):

```sh
cmake -S gufo -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DENGINE_ENABLE_HIP=ON -DCMAKE_HIP_ARCHITECTURES=gfx1151 \
  -DGPU_TARGETS=gfx1151 -DGUFO_EXTENSIONS="qwen;nemochonk" \
  -DGUFO_EXTENSION_DIRS=/path/to/nemochonk-gufo-extension
ninja -C build gufo

NEMOCHONK_DENSE4=1 build/gufo serve llm \
  --model /path/to/NemoChonk-Nano-95B-A7B-Preview \
  --context 65536 --sessions 1 --speculative mtp
```

Drop `NEMOCHONK_DENSE4=1` for the 8-bit dense baseline; default is two draft
tokens per step. One request at a time only. Requires Gufo `cea9eab` (Dec 18,
2026) or later.

**GGUF** (`boomskats/gufochonk`, MIT) uses a `fakerybakery/llama.cpp`
`nemochonk`-branch GGUF (Q8_0 dense + native MXFP4 experts) and a separate MTP
sidecar inside Gufo on ROCm 10.2. Its README has the full patch/build/export
recipe; the serve shape is:

```sh
./gufo-build/gufo serve llm \
  -m ~/models/NemoChonk-Nano-MXFP4-Q8_0.gguf \
  --mmproj ~/models/mmproj-NemoChonk-Nano-BF16.gguf \
  --served-model-name nemochonk-nano \
  --host 127.0.0.1 --port 8732 --sessions 1 --context 131072 \
  --speculative mtp --mtp-model ~/models/NemoChonk-Nano-MTP-MXFP4-Q8_0.gguf
```

### llama.cpp

Support merged in PRs [#35028](https://github.com/ggml-org/llama.cpp/pull/35028)
(Dec 17) and [#35052](https://github.com/ggml-org/llama.cpp/pull/35052)
(Dec 18). Use a build containing both.

```sh
llama serve -hf ggml-org/NemoChonk-Nano-95B-A7B-Preview-GGUF:MXFP4
```

The `MXFP4` GGUF keeps routed experts in MXFP4 and other quantizable tensors
in Q8_0; the repo also has a Q2_K variant, a separate MXFP4 MTP sidecar, and a
Q8_0 vision projector. The server auto-detects the MTP sidecar when no
speculative type is requested; pass `--spec-type draft-mtp` explicitly if
needed. No Strix Halo benchmark is published yet; measure HIP vs Vulkan
locally before relying on it for speed.

### Strata

Install the desktop app or run the one-line installer, then `strata launch`
and choose NemoChonk-Nano-95B-A7B (Ultra or Compact, with optional DMTP5 and
Vision files). This is the low-memory/portable option, not the Strix Halo speed
leader.

### Project Maya

```sh
./setup.sh
./maya.sh --setup --model nemochonk-maya-l   # or -m / -s for smaller quants
```

Add `--parallel <1-8>` as needed. Maya is open source under MIT, with the
Mistral 5 Nano engine under the Maya Attribution License 1.0. No Strix Halo
benchmark was found in its README.

### vLLM

Do not plan on it for `gfx1151` today. Mistral's vLLM fork targets NVIDIA
Hopper/Blackwell; its ROCm path rejects the Mistral MXFP8/MXFP4 quantization
and sparse-MQA capability checks and depends on CUDA-only FlashInfer/CuTe-DSL
kernels.

## W7900 / 7900 XT / 7900 XTX (gfx1100): single card + offload and dual card

Snapshot: **2026-12-21**. Scope: Radeon RX 7900 XT (20 GB, 800 GB/s), RX 7900
XTX (24 GB, 960 GB/s), and Radeon PRO W7900 (48 GB, 864 GB/s), all RDNA3
`gfx1100` discrete cards. They share HIP engine builds (`rx7900` in Strata,
`gfx1100` in Maya) but have no unified memory: weights that do not fit in VRAM
run on the CPU from system RAM, so host RAM size, bandwidth and core count
directly set offloaded decode speed. Every rate below is author-reported or
shipped-release measured by the project; no W7900 NemoChonk benchmark and no
AMD two-card NemoChonk benchmark were found. Strix-only engines (Crucible, faf,
and hipEngine's NemoChonk path) target `gfx1151` and do not apply.

### Fit: what each card holds

| Pack | On-disk size | Quality (author-reported) | 20 GB 7900 XT / 24 GB 7900 XTX | 48 GB W7900 |
| --- | ---: | --- | --- | --- |
| Strata Compact | 35.53 GiB (38.15 GB), ~30.7 GiB experts | KLD 0.0418, 94.58% top-1 vs original | Experts partly in VRAM, rest in RAM (tested) | Fits fully in VRAM |
| Strata Ultra | 47.22 GiB (50.70 GB), ~42.2 GiB experts | KLD 0.0097, 98.25% top-1 vs original | Most experts in RAM | Does not fit; several GiB of experts spill to RAM |
| Maya-M | 45.9 GB (42.8 GiB weights), IQ3_S | KL 0.0197 vs Maya-L | Experts partly in VRAM, rest in RAM (tested on 7900 XTX) | Borderline: may need a small spill or shorter context |
| Maya-S | 38.6 GB (36.0 GiB), IQ2_M | KL 0.0444 vs Maya-L | Experts partly in VRAM, rest in RAM (tested on 7900 XTX) | Fits fully in VRAM |
| Maya-L | 60.0 GB (55.8 GiB), lossless MXFP4 | Reference for Maya-M/S | Heavy RAM offload (tested on 7900 XTX) | Does not fit |
| Unsloth UD-Q4_K_XL | 53.38 GB | KLD 0.0016, 98.28% top-1 vs UD-Q8_K_XL | Heavy RAM offload | Does not fit fully; ~5–8 GiB offload |
| Unsloth UD-Q3_K_XL / UD-IQ3_XXS | 49.91 GB / 41.40 GB | KLD 0.0081 (96.28%) / 0.0418 (92.19%) | Offload required | Q3_K_XL borderline; IQ3_XXS fits |

References differ: Strata KLD is vs the original model, Maya KL vs Maya-L, and
Unsloth KLD vs its UD-Q8_K_XL lossless conversion; do not compare across rows.
48 GB is ~44.7 GiB usable before KV/runtime reserves, which is why the 47.22
GiB Ultra pack still spills on a W7900.

### Single card + RAM offload: published rates

| Engine / version | Card and host | Pack, context | Prefill (tok/s) | Plain decode | MTP / drafted decode | Notes |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Strata 0.2.36.1, `strata-nemochonk` 0.1.88 (`hip-rx7900`) | RX 7900 XT 20 GB, Linux HIP | Compact, 128K | 925.7 @4K / 1,266.3 @32K | 70.3 | **88.3** (DMTP-5) | Shipped release table, one chat, greedy, defaults |
| Strata standalone HIP build (PR #10173) | RX 7900 XT 20 GB, i7-13790F, 42.6 GB RSS | Q3_K_M GGUF (~47.6 GB), 33K | 719–924 (512–32K) | 67–76 | not reported | Peak VRAM 19.8 GiB; no prefix cache; many 33–60-token outputs |
| Strata standalone HIP build (PR #10173 comment) | RX 7900 XTX 24 GB, 12 threads | MXFP4 GGUF 53.38 GB, 33K | 598–829 | 69–77 | not reported | 38.9% experts in VRAM (17.34 GiB), 44.62 GiB host experts; 84–92% VRAM hit |
| Strata HIP fork build (PR #10173 comment) | RX 7900 XTX 24 GB, PCIe 4.0 x4, 62 GB RAM | UD-Q4_K_XL 53.4 GB + MTP Q8_0, 33K | 528 @5.5K; 138 @1.4K (339 with cold-expert prefill patch) | — | 54.6 (MTP depth 3) | Median of 6 samples, 48–56 range |
| Project Maya v1.2.29 | RX 7900 XTX 24 GB + 64 GB DDR4-3000, Ryzen 7 5800X3D, Windows 11 | 64K | 797–1,001 (2K/8K) | Maya-S 48.6; Maya-M 35.5; Maya-L 25.1 | Maya-S 59.0; Maya-M 41.4; Maya-L 20.9 | 3×256-token greedy answers; MTP hurts Maya-L at ~78% CPU experts |
| Project Maya v1.2.32 | RX 7900 XTX 24 GB + 128 GB DDR3-1866, Xeon E5-2686 v4 (18C/36T) | Maya-L, 256K | 496 @8K; 649 @2K | not reported | 61.6 (77% drafts accepted) | 32 CPU threads; 3,691 experts VRAM / 10,645 RAM / 0 SSD |
| Project Maya v1.2.28–v1.2.31 | RX 7900 XTX 24 GB + 192 GB host RAM (Ryzen AI Max+ PRO 495, USB4 eGPU) | 32K | Maya-M 2,520/2,394 (2K/8K); Maya-S 2,897/2,646; Maya-L 1,899/1,816 | Maya-M/S 57.5 | Maya-M 96.7–106.2; Maya-S 89.4–117.9; Maya-L 84.1 (v1.2.28) | Fast host-RAM best case; Maya-L plain 57.2 |
| llama.cpp Vulkan build `80ca635` | RX 7900 XTX 24 GB | MXFP4 53.38 GB, same prompt sizes | 341–456 | 34–45 | — | Same pack/prompts as the 69–77 Strata row above |

**W7900 48 GB (projection, no measurement found).** The W7900 runs the same
`gfx1100` HIP binaries. With Compact fully resident it should beat the 20 GB
7900 XT's 88.3 tok/s DMTP-5 row and avoid RAM offload; a 32 GB RDNA4 R9700 in
the same Strata 0.2.36 table measured 118.5 tok/s Compact (76.7 plain) and
101.8 tok/s Ultra (60.4 plain) with DMTP-5 at 128K, which is a useful anchor but
not a W7900 measurement. For single-card W7900, Compact is the clear fit;
Maya-S also fits fully, while Maya-M is borderline and Ultra/Maya-L still need
RAM offload (or a second card).

**Host RAM matters more than the card name once experts spill.** The 64 GB
DDR4 Windows 7900 XTX run and the 192 GB fast-RAM 7900 XTX run differ by roughly
2–3x in decode and prefill. A 7900 XT/XTX with 64 GB DDR4 should be planned
around the 40–60 tok/s Maya rows or the 88 tok/s Strata Compact row, not the
100+ tok/s best-case host-RAM rows.

### Dual card options

| Configuration | Total VRAM | Fit | Engine path |
| --- | ---: | --- | --- |
| W7900 48 GB + 7900 XT 20 GB | 68 GB | Ultra, Maya-M, Maya-S, UD-Q4_K_XL fit in VRAM; Maya-L tight at long context | Project Maya layer split (mixed AMD cards); Strata HIP cannot use the second card |
| W7900 48 GB + 7900 XTX 24 GB / 2× W7900 | 72 / 96 GB | Same as above with more headroom; 2× W7900 can also use HIP TP=2 | Maya layer split (mixed) or HIP TP=2 (same-kind W7900s) |
| 2× 7900 XT 20 GB | 40 GB | Compact / Maya-S fit; Ultra and Maya-M still need RAM offload | Maya layer split + RAM tier; Strata single card |
| 2× 7900 XTX 24 GB | 48 GB | Compact and Maya-S fit; Ultra 47.22 GiB does not fit fully | Maya layer split or HIP TP=2; Strata single card |

- **Project Maya is the only engine with an AMD two-card NemoChonk path in this
  snapshot.** It supports layer splits across two different AMD architectures
  (one small host-memory hop per token, no P2P required) and HIP TP=2 for
  same-kind cards (v1.2.32). A measured R9700 32 GB + RX 7900 XT 20 GB layer
  split (Maya-S, 8K context, 192 GB RAM + 90 GB RAM tier, v1.0.11) ran ~33
  tok/s with MTP vs ~15 tok/s on the 7900 XT alone, with 4K prefill 490 vs 414
  tok/s and 39 back-to-back requests clean. No W7900 + 7900 XT NemoChonk
  measurement was found; with 68 GB the experts should fit in VRAM, so expect
  it to beat the single-card + RAM rows, but treat that as a projection.
- **Strata cannot split NemoChonk across two AMD cards today.** The HIP build
  links `ncx_peer_hip_stub.cpp`, which rejects `--peer-device` ("two-GPU expert
  parallelism is not available in the HIP build") and `--peer-pool` ("requires
  CUDA"); a 2× 7900 XT user on 0.1.87 confirmed the engine falls back to GPU 0.
  The launcher also plans single-GPU for NemoChonk (#10334), and even the CUDA
  peer plan requires all experts to fit in VRAM (no hybrid peer + RAM fallback).
  On AMD, Strata is one card + RAM.
- **Two 7900 XT 20 GB cards** give 40 GB, not enough to hold Ultra/Maya-L; Maya
  layer split adds 20 GB of expert cache but still uses the RAM tier, and
  Strata stays on one card.
- **llama.cpp** can split layers across cards (`--split-mode layer` / tensor
  split) and offload experts (`--n-cpu-moe` / `-ot`), but it was roughly half
  Strata's decode speed on the same 7900 XTX/MXFP4 pack (34–45 vs 69–77 tok/s)
  and has no published AMD dual-card NemoChonk result.

### Run recipes (gfx1100)

#### Strata (gfx1100)

Use `strata-nemochonk` 0.1.88 (0.2.36.1 hotfix); 0.1.87 had a long-prefill
corruption bug on RX 7900 XTX that 0.1.88 fixes. Compact is the tested 20 GB
pack; W7900 can also run Ultra with host RAM.

```sh
strata update                      # ensure strata-nemochonk 0.1.88
strata launch --family nemochonk --model compact --context 131072 --mtp on
```

Check `/v1/status` that `drafting.on` is true: on Linux AMD with an unreadable
card name, the launcher can drop DMTP-5 while claiming RDNA3 is supported
(#10538). Use `--vision off` for text-only to save VRAM.

#### Project Maya (gfx1100)

```sh
./setup.sh --backend hip
./maya.sh --setup --model nemochonk-maya-m     # or nemochonk-maya-s / nemochonk-maya-l
./maya.sh
```

Add `--gpus 0,1` when setting up two supported AMD cards (mixed cards use a
layer split; setup puts the larger-VRAM card first). On a single 24 GB card
with 64 GB RAM, Maya-S or Maya-M is the practical pick; Maya-L wants 128 GB+
RAM or a two-card layout.

## DGX Spark / GB10

### Platform constraints

One DGX Spark is a GB10 box with 128 GB unified LPDDR5X, 273 GB/s
theoretical bandwidth, 121–123 GiB usable, and compute capability `sm_121`
(no `tcgen05`). Mistral's reference vLLM fork targets Hopper (`sm_90`) and
datacenter Blackwell (`sm_100`/`sm_103`); GB10 needs the Hopper-style Humming
path or community kernels. As of this snapshot there is no official
Mistral/NVIDIA GB10 release, so every fast route below is community code.

Decode is bandwidth-bound. The 32 GDP layers keep a fixed recurrent state per
lane; only the 8 sparse-MQA layers plus the MTP block keep per-token KV, so a
1M-token context is affordable on 128 GB even though the full checkpoint is
63.33 GB. KV format and slot count still differ by engine: Tandem's FP8 cache
is 4,224 B/token; SparkChonk's BF16 KV pool holds 4.44M tokens at the default
1M/16-lane profile; tonyd2wild reports 5.06–5.42M FP8 KV tokens at GMU 0.75;
sojufx reports ~6.1M at `MEMORY=0.80`. Do not compare raw 1M claims without
the KV format and slot count.

### Packs, filesize, and quality (DGX Spark)

The released checkpoint is **63.33 GB (58.98 GiB)**. Sizes below are on-disk
files or documented runtime memory; "original" means the official checkpoint,
not necessarily unmodified runtime precision.

| Route / pack | Filesize / memory | Weight changes | Quality evidence (author-reported unless noted) |
| --- | --- | --- | --- |
| [Sparkles](#sparkles) v3.6.0 | Original 63.33 GB; author reports 52.85 GiB server / 52.74 GiB CLI; SparkModelBench run peak UMA 94.32 GiB | Official MXFP4 experts; R5 MSE-NVFP4 dense projections with prefill-only MXFP8 on 4 dense MLPs + 35 `gdp_out_proj`; FP8 DSA/KV; NVFP4 MTP draft; checkpoint-native MXFP8 LM head with Q2/AffQ4 screening | SparkModelBench 96.7 SparkIndex, 10/12 quality, 24/24 needles, 15/15 decode gates, NLL +0.0084 short / +0.0069 32K, `lossy: null`, `checkpoint_use: modified`; author 12/12 smoke, 32K replay, 4×128K and 1M prefill |
| [SparkChonk](#sparkchonk) 0.4.x | Original 63.33 GB; ~87 GiB free CUDA memory for default 1M + vision; BF16 KV pool 4.44M tokens (Spark 0.4.1) / 4.19M (Strict) | Spark: MXFP8 dense/shared/attention/bottlenecks, NVFP4 32 GDP layers + draft layer, original MXFP4 experts. Strict: unmodified checkpoint + pure BF16 KV | Strict bit-identical prompt NLL to 0.3.0 (max chunk diff 0); Spark NLL +0.0127 short / +0.0033 32K vs Strict; 11/12 RigMark, 24/24 needles, 15/15 decode gates, 20/20 fidelity, SparkIndex 91.1 |
| [0x666c6f vLLM fork](#0x666c6f-vllm-fork) | Original; no new pack. Production config model load 78.27 GiB, 16 GiB KV, 262K, 16 seqs; 1M config 2.83M GPU KV tokens (2.70× max concurrency) | Online profiles: 8-bit (MXFP8 trunk + FP8 head), INT4-g32 hybrid, 3-bit `fp3` experts + adaptive top-k; L7 sparse W2 adds +23.1 GiB RAM; Q2 head is a screen with exact rescore | No full KL; tonyd2wild's same-family 8-bit/INT4-g32 measurements are the closest reference (KL 0.0101 / 0.02775); 3-bit + adaptive gated on GSM8K 293/300, Needle 35K, 1M needle pass; weight-preserving stack GSM8K 292/300 |
| [tonyd2wild vLLM fork](#tonyd2wild-vllm-fork) | Original; E32 53.9 GiB no-MTP / 55.6 GiB MTP; stock 58.1 / 59.8 GiB; 5.06–5.42M KV tokens at GMU 0.75; 1M context | E32 default: INT4-g32 GDP/FFN/shared/MTP/lm_head + SparseMQA/latent MXFP8; B 8-bit; E INT4-g16; stock unmodified | E32 KL 0.02775 / top-1 0.9453 vs stock; B KL 0.0101 / 0.9653; stock noise floor 0.00466 / 0.9769; E32 GSM8K-300 294/300; 17/17 checks; 131K, 523K and 1M needles pass |
| [sojufx NVFP4](#sojufx-nvfp4-vllm) | NVFP4 repack 66.2 GB (61.7 GiB); ~70 GB disk for weights, ~50 GB image; ~59 GiB weights; ~6.1M KV tokens at `MEMORY=0.80`; 4 seqs | Routed experts NVFP4; 200 trunk projections NVFP4 at load; head/MTP/indexer FP8; adaptive top-k; 2-bit head screen with exact FP8 rescore | All-NVFP4 KL 0.0888; mixed NVFP4/FP8 0.0706; FP8 trunk 0.0290; 488-question eval 485 all-NVFP4 vs 486 mixed; 60K needle pass; no full 1M prompt test |
| [Nosia Nano](#nosia-nano) 9.0.0 | Original 63.33 GB; 512K×4 budget 100 GiB (`72 + 7×N`); 270K×8 budget 104 GiB (`72 + 4×N`); 512K cache 5.625 GiB/session KV+DSA; 1M experimental 87.9 GB (1 session) / 100.3 GB (2 sessions) calculated | FP4 inference + MTP; no KLD published | 7.1 SparkIndex 92.2 (270K×8, local scoring); 8.0 guide 270K×8: 90.53 code / 84.77 prose / 118.19 structured, 15/15 generation, 24/24 retrieval, 10/12 quality; independent forum TEB 95 (185/194) on 512K×4 |
| [TandemEngine](#tandemengine) 0.23.x | H2 overlay 3.27 GB + original base; ~54.0 GB load / 59.2 GB 64K peak; standalone hybrid-3.14 42.7 GB load / 47.9 GB peak; 3.0 41.1 / 46.3 GB; 8 lanes × 1M | H2: original MXFP4 experts, EXL3 trunk + 5-bit head, NVFP4 draft head; standalone: all-EXL3 experts | H2 mean 4-domain KL 0.0182 (prose 0.0165 / code 0.0222 / think 0.0218 / multi 0.0122); hybrid 0.0437; 3.0 0.0489; 4/4 64K needles; 35/35 self-check; structured JSON schema not verified; full 1M prompts untested |
| [Basalt](#basalt-pack-and-quality-measurements) | Mainline pack 59.2 GB (55.15 GiB) with vision; AktorLab lossless pack 61.92 GB + overlays 1.70–2.30 GB | Mainline: exact MXFP4 experts, MXFP8 projections rounded once from BF16, BF16 rest. Aktor overlays: EXL3 trunk/head, experts unchanged | Mainline KL 0.00601 / top-1 97.32% / PPL ratio 1.0053 vs Mistral vLLM (417 conversations); Aktor base KL 1.567e-07 vs BF16 ref; overlays KL 0.0088 (trunk-only) / 0.0099 (t4h6) / 0.0124 (t4h4), top-1 98.05 / 98.05 / 95.70; 128K needle pass; 256K 0-OOM |
| [TensorFold](#tensorfold) | NVFP4 checkpoint 62 GiB or original 59 GiB; 1M×8 learned DSA ~114 GiB RAM; 512K×8 recent-window ~78 GiB; startup ~55 s / ~20 s | Main linear projections and head FP8 at load; experts NVFP4 or original MXFP4; learned DSA top-2048 | No full KL; 17,152 CPU reference outputs matched; paired scales verified for 29,696 expert matrices; greedy fingerprints identical between variants on tested prompts; passphrase recall 440 / 2,465 / 6,110 tokens (4,524 at 1M×8); not a general parity or 1M-recall test |
| [Relay-Engine](#relay-engine) | Original 63 GB; measured config ~56 GiB resident + ~3.1 GiB vision | 240-matrix GPU GPTQ v2 NVFP4 trunk + MXFP4 routed experts + exact sparse W2; draft-only shortlist/screen | GSM8K-200 195/200; mix1500 decode-path NLL 2.02229 (uncensored; baseline 2.02386; 8-bit 2.01527); no full KL; self-test 16/16, mistral-test 98/98 |
| [DS4](#ds4) | Q8_0 dense + MXFP4 experts GGUF 51.38 GiB + vision 3.11 GiB; SSD streaming ~8.5 GiB planned (1,024-slot expert cache) | Q8_0 trunk/dense, original MXFP4 experts, Q8 KV, MTP | 32/32 parity checks; BASE == MTP byte-identical on its tests; 4K–8K context benchmarks; no full KL |
| [dedene](#dedene) patched vLLM | Original; ~77 GiB unified memory (59 GiB weights + 16 GiB KV + runtime); 4 seqs; 262K default, 1M configurable | Original weights; BF16 trunk + MXFP4 experts, FP8 draft head, MTP2, kernel tweaks only | KL within stock noise (top-1 97.1% vs 97.5% between two stock runs; mean KL 0.0054 vs 0.0050); 34.5 weighted / 41.2 c1 / 94.8 c4 |

Reference baselines differ: SparkChonk compares to its Strict mode; vLLM forks
compare to their own stock run; Tandem and Basalt compare to BF16/reference
logits; sojufx compares trunk/head changes to its own BF16-trunk reference.
KL and GSM8K numbers are not interchangeable across rows.

### Basalt: pack and quality measurements

Basalt publishes one of the more detailed quality stories here: a full
distribution comparison rather than only task scores or prompt NLL. The
measurements are pack-level, not GB10-specific; Basalt (MIT) targets NVIDIA
Blackwell `sm_120` cards such as the RTX 50-series and RTX PRO 6000, as well
as the `sm_121` DGX Spark and RTX Spark.

**What the mainline pack preserves.** The mainline
`jesdga/Mistral-5-Nano-Basalt` pack is 55.15 GiB with vision. It does not
re-quantize the routed experts: the release's MXFP4 E2M1 codes and
power-of-two scales are repacked bit-exact. Everything else is kept as close
as the release allows:

| Part | Basalt mainline format |
| --- | --- |
| Routed experts (and MTP block) | Release MXFP4 bits, bit-exact; up/down rows, no gate |
| Attention, shared experts, dense MLPs, indexer queries, MTP input projection | MXFP8 under the release's per-32 scales, one rounding from BF16 |
| DeltaProduct projections, output head | MXFP8, smallest power-of-two scale per 32 values, one rounding from BF16 |
| Routers, latent/decay/beta projections, indexer keys/head, token embedding, vision tower | BF16 as stored |
| Norms, convolutions, residual logits, router biases, DeltaProduct state | F32 |
| Attention cache | FP8 E4M3: 528 B attention row + 132 B indexer row per position; `--kv int8` optional |

The release itself is not BF16: its routed experts are MXFP4 and no BF16 copy
exists. Basalt therefore keeps the release's expert bits and rounds only the
BF16 projections once into MXFP8 under the release's block scales. That is the
design choice behind the low KLD below.

**Quality suite.** Basalt scores the pack through the same decode path that
serves requests (`--spec 0`), on one RTX 5090 with its default FP8 KV. The
reference is the release running in Mistral's vLLM fork (commit `16916ca8`,
torch 2.14.0, CUDA 13.0, `mistral_common` 2.0.0rc1, BF16 activations and KV,
eager mode, one H200 NVL, checkpoint revision `9cd610c3`). The suite is 417
conversations (687,743 tokens; 491,059 assistant rows), greedy decoding with
thinking and low reasoning effort. Token caps are four times the other models'
caps, and 359 of the 417 conversations ended on their own. Because the
assistant rows include `[THINK]` blocks, these numbers are not directly
comparable with other models' suites.

| Kind | KLD mean |
| --- | ---: |
| chat | 0.0067 |
| multi-turn | 0.0065 |
| code | 0.0042 |
| reasoning | 0.0019 |
| tools | 0.0039 |
| long | 0.0100 |
| **all** | **0.00601 ± 0.00016** |

Over the full suite: **top-1 agreement 97.32%**, **PPL ratio 1.0053**. The
error bar is a conversation bootstrap. The long bucket is the worst
(0.0100), while reasoning is the best (0.0019); tools is 0.0039. Among the
converted packs with published full-distribution KLD, that is low: Tandem H2
is 0.0182, tonyd2wild E32 is 0.02775, and sojufx all-NVFP4 is 0.0888, while
dedene's unmodified-weight vLLM path is 0.0054/0.0050 within stock noise.
Those references and packs differ, so treat the comparison as a lead rather
than a single ranking. Even so, for quantization drift it is a stronger
signal than a task pass count or a two-bucket prompt NLL.

**AktorLab pack and overlays.** The AktorLab lossless pack (61.92 GB plus
1.70–2.30 GB overlays) keeps the same experts and uses a near-lossless base
(KL 1.567e-07 against a BF16 reference). Its calibrated EXL3 overlays trade
some of that margin for speed:

| AktorLab variant | KL vs BF16 ref | Top-1 |
| --- | ---: | ---: |
| Lossless base | 1.567e-07 | — |
| Trunk-only overlay | 0.0088 | 98.05% |
| `t4h6` overlay | 0.0099 | 98.05% |
| `t4h4` overlay | 0.0124 | 95.70% |

The base and overlays are different comparisons from the mainline pack:
mainline's 0.00601 is against Mistral's vLLM run, while AktorLab's base is
against a BF16 reference. The 128K needle pass and 256K 0-OOM are separate
long-context checks, not part of the KLD suite.

**How to read it.** The KLD suite measures the pack's quantization, not the
Spark engine's frontend, scheduler, or long-context serving. It does not prove
task parity, and it does not replace the SparkModelBench task/needle receipts.
`--kv int8` and peer-GPU mode are not scored in this suite. Still, it is a
clear demonstration that a practical NemoChonk pack can keep the release's
MXFP4 experts untouched and round the remaining projections once to MXFP8 with
only 0.00601 mean KLD and about 2.7% top-1 disagreement with the vLLM
reference. The long-context bucket (0.0100) is the main caution. The Spark run
recipe is in [Basalt](#basalt).

### Published rates (DGX Spark)

| Route / version | Prefill (tok/s) | Plain decode (AR) | MTP / drafted decode | Concurrent | Conditions |
| --- | ---: | ---: | ---: | ---: | --- |
| Sparkles v3.6.0 | 8,504 / 8,604 / 8,375 / 7,951 / 6,648 @ 8K / 32K / 64K / 131K / 262K | 68.1 AR (author, NVFP4 + MXFP8) | 96.09 code / 97.11 prose / 148.02 structured (SparkModelBench; default MTP) | C1 82.4 / C2 128.1 / C4 200.5 / C8 293.5 agg (RigMark) | 1× Spark, TP=1, 1M, FP8 KV, uncapped stock boost; modified precision; author reports 3,080 @ 1M and 7,130 @ 4×128K |
| SparkChonk 0.4.0 Spark | 6,287 / 6,513 / 6,143 / 5,485 / 4,252 @ 8K / 32K / 64K / 131K / 262K | not published separately | 75.53 code / 72.67 prose / 117.99 structured (adaptive MTP) | C4 188.0 / C8 285.5 agg | 1× Spark, TP=1, 1M, 16 lanes / 32 slots, BF16 KV, sparkgov balanced; 0.4.1 certified head adds ~0.87 GiB and ~6% SparkProbe decode delta (65.5 → 61.2) |
| SparkChonk 0.4.0 Strict | 4,372 / 4,522 / 4,358 / 4,017 / 3,020 @ 8K / 32K / 64K / 131K / 262K | not published separately | 45.13 code / 42.35 prose / 76.15 structured | C4 114.3 / C8 185.4 agg | unmodified checkpoint, BF16 KV, lossless adaptive MTP-7 |
| 0x666c6f production combo (`59b77cc`: INT4-g32 + `fp3` 3-bit + adaptive top-k + L2–L8 + shortlist + Q2) | 3,564–4,265 cold @ ~6–8K (run spread); 3,507 @ 32K; 1M branch: 3,335 @ 131K, 2,077 @ 524K | — | 84.28 c1 / 299.48 c8 (MTP=1; c8 spread 1.57) | Separate closed-loop sweep: 83.13 / 203.08 / 286.41 / 313.13 at c1/c4/c8/c16 | Production config: 16 GiB KV, 262K, 16 seqs; 1M needle 1,047,988 at 764.52 s TTFT; GSM8K 293/300; Needle 35K pass |
| 0x666c6f "weight-preserving" stack (INT4-g32 + L1–L4+L7; 3-bit/adaptive off; still quantizes trunk) | 3,234.7 | — | 69.92 c1 / 228.32 c8 | — | Same production config; GSM8K 292/300; Needle 35K pass; L7 adds ~23.1 GiB RAM |
| tonyd2wild E32 | 3,208 / 3,341 @ 8.2K / 32.7K | 52.3 c1 no-MTP | 71.5 c1 / 90.8 c4 (MTP3) | Concurrency suite (own prompts): 60 / 89 / 126 / 168 / 220 at 1 / 2 / 4 / 8 / 16 users | 1M context, 5.06–5.42M KV tokens, GMU 0.75; 294/300 GSM8K; 17/17 checks; 1M needle pass |
| sojufx NVFP4 default | ~4,140 @ 24K | 41.9 code / 41.8 prose c1 (MTP0) | 76.1 code / 73.3 prose c1; 170.3 / 165.1 c4 | 4 seqs; ~6.1M KV tokens | MTP1, 512 output tokens, temp 0, high effort; KL 0.0888; 60K needle pass; 1M configured but untested at full length |
| Nosia Nano 9.0.0 512K×4 (independent forum) | 4,051.7 / 4,436.6 / 4,582.1 / 4,408.1 / 4,128.9 / 3,669.8 / 2,999.0 / 2,572.2 / 2,238.7 @ 4K / 8K / 16K / 32K / 64K / 131K / 262K / 393K / 524K | — | 70.4 / 71.1 / 68.9 / 74.0 / 67.6 / 70.7 / 69.8 / 60.8 / 57.7 (same points) | 4×32K 3,982.4 prefill / 84.5 Σ decode; 4×262K 2,962.4 / 81.2; 4×524K 2,225.0 / 66.1 | 4 sessions, 512K profile, temp 0, effort high; TEB 95; largest accepted 524,000 |
| Nosia 8.0 guide / 7.1 SparkModelBench (270K×8) | 8.0: 5,216.6 @ 32K, 3,216.0 @ 256K. 7.1: 5,285 / 4,962 / 4,527 / 3,934 / 3,134 @ 8K / 32K / 64K / 128K / 256K | — | 8.0: 90.53 code / 84.77 prose / 118.19 structured. 7.1: 84.42 / 80.75 / 111.66 | 8.0: 187.09 agg at 8. 7.1: 74.68 / 98.92 / 130.69 / 171.55 at 1 / 2 / 4 / 8 | SparkIndex 92.2 local on 7.1; 24/24 retrieval, 10/12 quality, 15/15 generation; 270K×8 profile |
| Tandem H2 | 3,431 / 3,447 / 3,376 @ 8K / 32K / 64K | 48.9 plain M=1 | 70.8 prose / 78.9 code / 70.5 greedy x1; x4 142.2; x8 wall 180.6 / steady 226.1 | 8 lanes × 1M | H2 KL 0.0182; 64K needles 4/4; full 1M prompts untested; hybrid-3.14: 2,950 / 2,995 / 2,926 prefill, 72.3/80.2/77.0 x1, KL 0.0437; 3.0: 2,982 / 3,028 / 2,971 prefill, 74.9/78.8/81.4 x1, KL 0.0489 |
| Basalt (AktorLab lossless pack, live on `35e0a5594`) | 8K wait 1.89 s (4,325 pp/s) with overlay; unified lossless `30cfd50d8` 1.29 s (6,341 pp/s) | 38.9 lossless; 53.6 / 56.4 / 59.3 with trunk-only / t4h6 / t4h4 overlays | 62.6 lossless; 79.8 / 81.6 / 81.9 with overlays | c4 lossless 133.8 / 109.0; overlays 148.1 / 142.5, 149.6 / 149.9, 155.9 / 143.2; unified lossless c16 287.9 / 313.0 | 89K 69.6 lossless / 61.0 / 60.5 / 94.8 overlays; KL 0 / 0.0088 / 0.0099 / 0.0124; 128K needle pass; newer commit `b95c6b305` live Spark rerun pending |
| TensorFold (NVFP4 / original) | 2,561.6 / 2,711.2 / 2,772.8 @ 2.3K / 9.5K / 19.1K (NVFP4 TC); pre-patch 1,523 / 1,287 / 1,221 | Not published separately (drafting default on eligible single-stream greedy) | Single-stream greedy (MTP-3 eligible): 40.15 code / 32.86 prose NVFP4; 41.23 / 33.18 original | 4×128 94.43 / 94.82 agg; 6×128 117.48 / 117.70 agg; 6 slots, 1M, learned DSA | Greedy code 256 tokens; 32K / 64K / 128K needles pass; 17,152 CPU reference outputs matched; no full KL |
| Relay-Engine | 1,350 @ 256 rows | — | Single-stream (T=1.0, with fused MTP): 79.5 4-prompt prose / 84.6 single prose / 104.3 code / 130.4 math | 4 streams: 131.4 (T=1.0) / 158.3 greedy | NVFP4 trunk + MXFP4 experts; ~56 GiB resident; GSM8K-200 195/200; source-available |
| DS4 | 387.6 @ 3.7K | 34.0 prose @ 4K | 41.2 prose / 47.8 code @ 4K (MTP) | single-stream tests | Q8_0 + MXFP4 GGUF, 51.38 GiB + 3.11 GiB vision; MTP acceptance 64.9% prose / 92.3% code; 3.7K DSA recall 30.9 decode |
| dedene patched vLLM | 2,984 @ 32K | — | 41.2 c1 / 94.8 c4 (MTP2); weighted 34.5 | 4 seqs | BF16 trunk + MXFP4 experts; ~77 GiB memory; 262K default, 1M configurable; KL within stock noise |

Notes that change how to read the table:

- **Sparkles v3.6.0** is the current SparkModelBench NemoChonk Nano TP=1
  leader (96.7), but the run is a community submission, not a vendor-controlled
  run. It is uncapped at stock dynamic boost and modifies target precision
  (MSE-NVFP4 dense, FP8 KV); compare it with the other uncapped rows, not the
  2,200 MHz house runs. Its 1M prefill (3,080 tok/s) is author-reported; the
  SparkModelBench receipt covers needles to 128K, not full 1M retrieval.
- **0x666c6f** has several same-repo references: the headline production combo
  is 84.28 c1 / 299.48 c8; other same-repo runs report 81.53 / 293.38 and
  83.54 / 220.98 under different KV/sequence settings. The 3-bit experts and
  adaptive top-k change the model; the "weight-preserving" stack is the
  lower-risk speed option relative to its INT4-g32 base, but it still quantizes
  the trunk rather than running the original checkpoint. The Q2 audit recorded
  0 argmax misses and 2 required-set misses over 2,048 positions; the target
  still verifies every accepted token. Its 1M test used the `ctx-1m` branch and
  passed at 1,047,988 tokens with a 764.52 s TTFT.
- **SparkChonk 0.4.0** is the benchmarked release; 0.4.1 changes the greedy
  target head and tool streaming, and its SparkProbe decode delta is ~6%.
- **Nosia 9.0.0** is an experimental candidate; the 1M `paged-context` profile
  requires a separate build and an isolated GB10 qualification. 270K×8 and
  512K×4 are distinct profiles, not one configuration.
- **TensorFold's** prefill jump comes from TC DSA plus native NVFP4-TC; original
  MXFP4 and NVFP4 decode speeds were similar in its comparison.
- **Relay's** 1,350 tok/s prefill is a 256-row measurement, not a long prompt;
  do not compare it with 8K/32K prefill rows. **DS4's** 387.6 tok/s prefill is
  at 3.7K, also shorter than the other rows.

### Independent same-harness comparison (DGX Spark)

The only same-host multi-engine run found is a community comparison on one
Spark (`spark3`, TP=1) posted Dec 20–21, 2026. It used different engines, packs
and slot counts, but one client harness, one host, and two runs per sweep
point. Treat it as the best available cross-engine sanity check, not a
vendor-controlled leaderboard. The same run also included Qwen3.8-Flash-Next
(TEB 89; 2,042.6 prefill / 44.4 decode at 409,344); its rows are omitted here.
SparkModelBench adds a common harness across separate community submissions;
its current NemoChonk Nano TP=1 snapshot is below.

| Stack | Engine / pack | Slots / context | Notes |
| --- | --- | --- | --- |
| Basalt | Basalt 0.6.2 (llama.cpp-server backend), AktorLab lossless pack, commit `30cfd50d8` + tokenizer fix | 8 slots / 540,672 | `--no-grammar`, effort high; five structured-output scenarios excluded from TEB |
| vLLM E32 | tonyd2wild fork `16916ca8` + `all_patches.diff`, `VARIANT=E32` | 8 seqs / 540,672 | GMU 0.75, MTP3, effort high |
| Tandem H2 | TandemLLM 0.23.1 + H2-MXFP4 overlay | 8 lanes / 540,672 | `--drafter mtp --vision on`, disk cache + session spill on, effort high |
| Nosia Nano | Nosia Nano 9.0.0 commit `7ba9e66`, native Rust/CUDA, 512K×4 | 4 sessions / 524,288 | FP4 + MTP, effort high; 524,288 target rejected, 524,000 accepted |

Cold prefill / decode, mean of two runs (tok/s):

| Stack | 4K | 16K | 32K | 131K | 262K | 524K |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Basalt | 4,299.6 / 63.7 | 4,377.0 / 69.3 | 4,964.3 / 69.5 | 4,024.3 / 64.9 | 2,761.2 / 56.4 | 1,821.9 / 35.7 |
| vLLM E32 | 2,403.2 / 56.8 | 2,903.4 / 65.4 | 2,651.8 / 56.2 | 2,620.9 / 68.1 | 2,244.0 / 59.2 | 1,707.8 / 59.5 |
| Tandem H2 | 2,373.4 / 63.4 | 2,830.5 / 64.4 | 2,865.2 / 61.4 | 2,767.6 / 46.4 | 2,675.0 / 53.3 | 2,459.4 / 45.7 |
| Nosia Nano 512K×4 | 4,051.7 / 70.4 | 4,582.1 / 68.9 | 4,408.1 / 74.0 | 3,669.8 / 70.7 | 2,999.0 / 69.8 | 2,238.7 / 57.7 (524,000) |

Concurrency: aggregate prefill / Σ per-stream decode, with batch wall in
parentheses (tok/s, seconds):

| Stack | 32K × slots | 262K × slots | 524K × slots | TEB |
| --- | ---: | ---: | ---: | --- |
| Basalt (8) | 4,736.0 / 263.9 (55.4 s) | 2,855.7 / 129.6 (734.4 s) | 1,797.7 / 98.2 (2,333.0 s) | 92 (170/184; 5 excluded) |
| vLLM E32 (8) | 2,896.8 / 58.4 (90.7 s) | 2,194.2 / 72.7 (955.8 s) | 1,691.9 / 64.9 (2,478.9 s) | 94 (183/194) |
| Tandem H2 (8) | 2,751.8 / 142.3 (95.4 s) | 2,533.4 / 61.2 (827.8 s) | 2,345.5 / 42.9 (1,788.1 s) | 93 (181/194) |
| Nosia Nano (4) | 3,982.4 / 84.5 (33.0 s) | 2,962.4 / 81.2 (354.0 s) | 2,225.0 / 66.1 (942.0 s) | 95 (185/194) |

Caveats from that run:

- **TEB scores:** Nosia 95 (185/194), vLLM E32 94 (183/194), Tandem 93
  (181/194), Basalt 92 (170/184; five excluded scenarios; raw 170/194). All
  four passed safe256 2/2 (6/6 facts in every trial). Basalt's `--no-grammar`
  caused five HTTP 500s; do not compare 92/184 directly with /194 without that
  caveat.
- **Tandem tool probe:** a standalone forced `tool_choice=function` request
  returned malformed raw tool text; `tool_choice=auto` worked and safe256
  (forced) passed 2/2. Cause was not determined.
- **Slots:** Nosia ran 4 sessions, not 8; do not compare its 524K wall directly
  with the 8-stream rows. Tandem had disk cache and session spill enabled;
  Basalt and vLLM did not use identical cache settings. Effort was high for all
  four NemoChonk stacks.
- **Coverage:** this run did not include SparkChonk, 0x666c6f, sojufx,
  TensorFold, Relay, DS4 or ZackO2o, so the cross-engine comparison is partial.

#### SparkModelBench snapshot (same harness, separate runs)

The public SparkModelBench page for NemoChonk Nano TP=1 listed these top five
runs on 2026-12-21. All five list the official Preview checkpoint; all are
community submissions, not one simultaneous host sweep.

| Rank | Engine | SparkIndex | Code / prose / structured (tok/s) | Prefill 32K (tok/s) | C8 agg (tok/s) | Quality | Notes |
| ---: | --- | ---: | --- | ---: | ---: | ---: | --- |
| 1 | [Sparkles](#sparkles) v3.6.0 | 96.7 | 96.1 / 97.1 / 148.0 | 8,604 | 293.5 | 10/12 | Uncapped; MXFP4 + MSE-NVFP4, FP8 KV; modified; 24/24 needles |
| 2 | SparkChonk 0.4.0 (Spark) | 90.3 | 75.5 / 72.7 / 118.0 | 6,513 | 285.5 | 11/12 | Uncapped; MXFP4 + MXFP8 + NVFP4, BF16 KV; modified; 24/24 needles |
| 3 | Nosia Nano 8.0.0 (FP4 + MTP) | 82.7 | 90.5 / 84.8 / 118.2 | 5,217 | 187.1 | 10/12 | Lossy red; 264K context; FP8 KV; modified; 24/24 needles |
| 4 | Tortoise v0.1.29 | 78.0 | 62.9 / 55.7 / 70.8 | 3,809 | 206.0 | 10/12 | MXFP4 experts, FP8/MXFP8 dense, FP8 KV; MTP-2+SAM; modified; 24/24 needles |
| 5 | SparkChonk 0.3.0 (Strict) | 77.2 | 43.8 / 40.4 / 69.7 | 4,238 | 192.1 | 11/12 | Native; 2,200 MHz cap; BF16 KV; 24/24 needles |

The board's SparkIndex weights quality/recall/NLL at 45% and serving at 55%,
normalized within each model family. "No. 1" here means first among NemoChonk
Nano TP=1 entries, not first across all models. Sparkles and SparkChonk 0.4.0
are uncapped; SparkChonk 0.3.0 Strict is capped at 2,200 MHz. Check the run
card before comparing a single column.

Basalt is absent from the top five because its board run is incomplete, not
because the engine is slow: the uncapped/capped entries (44.3/43.9) used
portable/chat-only mode after a tokenizer probe failure, returned HTTP 400 on
11/12 quality tasks, and have no exact prefill or prompt NLL. The 15/15 decode
gates and 22/24 needles are the usable signals. The Dec 20–21 forum run above
is a fairer Basalt 0.6.2 comparison; mainline 0.9.0+ and the pending
`b95c6b305` Spark rerun are not on the board.

### Run recipes (DGX Spark)

All commands assume one DGX Spark (GB10, 128 GB unified memory, CUDA 13 and a
580-series or newer driver). Run one large server at a time; stop the previous
one before loading another. Check each engine's license before deploying.

#### Sparkles

Official checkpoint, 1M context, FP8 KV, MTP, vision; MIT.

```sh
git clone https://github.com/devteapot/Sparkles.git
cd Sparkles
make -j$(nproc) all
mkdir -p models
hf download mistralai/NemoChonk-Nano-95B-A7B-Preview \
  --local-dir models/Mistral-5-Nano
./build/sparkles serve --arch m5 --model models/Mistral-5-Nano --port 8080
```

Needs GB10 (`sm_121a`) or Blackwell SM12x, CUDA 13.5, C++17, and GCC. The
default M5 backend uses official MXFP4 experts, MSE-NVFP4 dense projections,
FP8 KV, and adaptive MTP; `--dense-mode fp8` is an opt-in alternative. The
SparkModelBench run used the zero-flag default at stock dynamic boost.

#### SparkChonk

Original checkpoint, 1M context, vision, 16 active lanes / 32 slots; AGPL-3.0.

```sh
git clone https://github.com/Enntity/sparkchonk.git
cd sparkchonk
./start.sh                              # Spark mode, 1M shared BF16 KV
./start.sh --model nano --mode strict   # unmodified weights + pure BF16 KV
./start.sh --mode spark --profile 16x64k
```

Needs ~87 GiB free CUDA memory for the default 1M + vision profile, Rust
1.93.1, Python 3.12 and CUDA 13 with SM121 support. Endpoint is
`127.0.0.1:8893` with no authentication. `./start.sh stop` before switching
modes.

#### 0x666c6f vLLM fork

Build the fork from source, then use Profile A (INT4-g32) or Profile B
(8-bit). Copy the full `VLLM_DISABLED_KERNELS` list from the README to force
Humming kernels on `sm_121`.

```sh
# Common Pass 3 flags:
export VLLM_ML5_FAST_MOE_ACT=1 VLLM_ML5_HUMMING_MXFP8_TILE_FIX=1
export VLLM_ML5_FAST_GDP_DECODE=1 VLLM_ML5_HUMMING_MOE_TUNE=sm121_v2
export VLLM_PARSER_DROP_INFO_CACHE=1 VLLM_ML5_GDP_PREFILL_PACK_QK=1
export VLLM_ML5_GDP_FLA_PREFILL_CHECKPOINT=1 VLLM_ML5_GDP_PREFILL_FUSE=1

# Profile A — INT4-g32 hybrid:
export VLLM_ML5_ONLINE_INT4=1 VLLM_ML5_INT4_LM_HEAD=1
export VLLM_ML5_INT4_GROUP_SIZE=32 VLLM_ML5_INT4_MSE_CLIP=1
export VLLM_ML5_KEEP_ATTN=1 VLLM_ML5_KEEP_LATENT=1

vllm serve /path/to/NemoChonk-Nano-95B-A7B-Preview \
  --tokenizer-mode mistral --config-format mistral --load-format mistral \
  --reasoning-parser mistral --tool-call-parser mistral --enable-auto-tool-choice \
  --max-model-len 32768 --max-num-seqs 8 --mm-encoder-attn-backend TORCH_SDPA \
  --kv-cache-memory-bytes 8G --max-num-batched-tokens 8192 \
  --speculative-config '{"method":"mtp","num_speculative_tokens":1}'
```

For Profile B, unset the INT4 variables and set `VLLM_ML5_ONLINE_MXFP8=1`,
`VLLM_ML5_FP8_LM_HEAD=1`, `VLLM_ML5_MTP_INT4_HEAD=1`. The production combo adds
L1–L8, the Q2 head artifact (`tools/ml5_q2_head_bench.py --q2-out`) and the
shortlist; leave `VLLM_ML5_MOE_3BIT_MODE=off` and
`VLLM_ML5_MOE_ADAPTIVE_TOPK=0` for the weight-preserving stack. L7
(`VLLM_ML5_SPARSE_W2=1`) costs ~23.1 GiB RAM.

#### tonyd2wild vLLM fork

Original checkpoint, 1M context, vision, tools, MTP3, Docker-based; Apache-2.0.

```sh
git clone https://github.com/tonyd2wild/Mistral5-NemoChonk-Nano-DGX-Spark.git
cd Mistral5-NemoChonk-Nano-DGX-Spark
NEMO_HOME=~/nemochonk MODEL_DIR=~/models/NemoChonk-Nano-95B-A7B-Preview ./scripts/install.sh
./scripts/start.sh                  # VARIANT=E32, 1M, MTP3, port 8000
# VARIANT=E ./scripts/start.sh      # INT4-g16, lower KL
# VARIANT=B ./scripts/start.sh      # 8-bit MXFP8
# VARIANT=stock ./scripts/start.sh  # unmodified rollback
```

#### sojufx NVFP4 vLLM

NVFP4 repack, all-NVFP4 trunk by default; Apache-2.0.

```sh
git clone https://github.com/sojufx/Mistral5-NemoChonk-Nano-NVFP4-DGX-Spark.git
cd Mistral5-NemoChonk-Nano-NVFP4-DGX-Spark
hf download sojufx/NemoChonk-Nano-95B-A7B-Preview-NVFP4 \
  --local-dir ~/models/NemoChonk-Nano-95B-A7B-Preview-NVFP4
./build.sh      # ~20–30 min
./start.sh      # port 8000, model "nemochonk"
```

Defaults: `TRUNK=nvfp4`, `TOPK=adaptive`, `SEQS=4`, `CONTEXT=1048576`,
`MEMORY=0.80`. Use `TRUNK=mixed` or `TRUNK=fp8` for less drift and
`TOPK=full` for exact top-10 routing. First server start takes ~5–10 min;
weights need ~70 GB and the image ~50 GB.

#### Nosia Nano

Original checkpoint, native Rust/CUDA, no Python/PyTorch/vLLM; Apache-2.0.

```sh
git clone https://github.com/dilolabs/nosia-nano.git
cd nosia-nano
./install.sh --profile auto     # 100 GiB free -> 512K x 4; else 270K x 8..2
~/.local/bin/nosia-nano serve

# Explicit long-context build:
./install.sh --long-context --prefix "$HOME/apps/nano-512k"
NANO_SESSIONS=4 "$HOME/apps/nano-512k/bin/nosia-nano" serve
```

Docker Compose defaults to 512K × 4 on port 8888 with a Bearer key;
`NANO_PROFILE=270k docker compose up -d --build --wait` selects 270K × 8.
The 1M `paged-context` profile is experimental and needs a separate build and
isolated qualification. Native install checks `MemAvailable` and requires
about 65 GB free for a fresh download.

#### TandemEngine

EXL3 packs on one Spark, 8 lanes × 1M; AGPL-3.0.

```sh
# After TandemEngine setup (docs/setup.md):
ops/use-profile.sh nemochonk-exl3-h2-mxfp4      # 3.27 GB overlay + base
# ops/use-profile.sh nemochonk-exl3-hybrid-3.14 # standalone all-EXL3
# ops/use-profile.sh nemochonk-exl3-3.0         # standalone max speed
```

H2 keeps the original MXFP4 experts and has the best quality of the three;
hybrid-3.14 and 3.0 are smaller standalone packs. Structured JSON schema and
full 1M prompts remain unverified in the project docs.

#### Basalt

Mainline Basalt 0.9.0+ reads a 55.15 GiB pack with vision; MIT.

```sh
git clone https://github.com/jesdga95/basalt
cd basalt
cmake --workflow --preset release
hf download jesdga/Mistral-5-Nano-Basalt Mistral-5-Nano-Preview-MXFP4.basalt --local-dir models
bin/basalt serve models/Mistral-5-Nano-Preview-MXFP4.basalt --vision dynamic
```

For the AktorLab lossless pack plus calibrated EXL3 overlay (branch
`nemochonk-nano-95b`, commit `b95c6b305`):

```sh
git clone --branch nemochonk-nano-95b https://github.com/aktor-lab/basalt.git
cd basalt
cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DBASALT_MODELS=nemochonk -DBUILD_TESTING=ON
cmake --build build
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
mkdir -p weights
hf download aktor-lab/NemoChonk-Nano-95B-A7B-Basalt \
  NemoChonk-Nano-95B-A7B-Preview.basalt --local-dir ./weights
hf download aktor-lab/NemoChonk-Nano-95B-A7B-Basalt \
  nemochonk_trunk_4.0bpw_head_6.0bpw.ncto --local-dir ./weights
./bin/basalt serve ./weights/NemoChonk-Nano-95B-A7B-Preview.basalt \
  --trunk-overlay ./weights/nemochonk_trunk_4.0bpw_head_6.0bpw.ncto \
  --host 127.0.0.1 --port 8080 --mtp-depth 3 --draft-lm-head q80-screen \
  --pack-mxfp8-on-load
```

The newer `b95c6b305` live DGX Spark rerun is pending in that repo; the
Spark rates above are from `35e0a5594` / `30cfd50d8`.

#### TensorFold

Original or NVFP4 experts, FP8 trunk/head, 1M, six slots; Apache-2.0 recipe.

```sh
git clone https://github.com/davidkinnes/NemoChonk-Nano-95B-DGX-Spark.git
cd NemoChonk-Nano-95B-DGX-Spark
cp .env.sample .env   # optional
./start.sh            # TensorFold + NVFP4 experts, 1M, 6 slots
# MODEL_VARIANT=original ./start.sh   # original MXFP4 experts
```

Needs CUDA 13 and Zig 0.17.0; the preparation script downloads Zig if needed.
The native server binds all interfaces and does not enforce an API key;
restrict access with a firewall or authenticated reverse proxy.

#### DS4

Q8_0 dense + original MXFP4 experts GGUF, MTP, vision; MIT.

```sh
git clone https://github.com/antirez/ds4 && cd ds4
make cuda-spark
make -C gguf-tools quants-shared
python3 gguf-tools/mistral5_convert.py \
  --src /path/to/NemoChonk-Nano-95B-A7B-Preview \
  --out gguf/NemoChonk-Nano-95B-A7B-Preview-Q8_0-MXFP4.gguf \
  --quant q8_0 --expert-quant mxfp4
python3 gguf-tools/mistral5_convert.py \
  --src /path/to/NemoChonk-Nano-95B-A7B-Preview \
  --vision-out gguf/NemoChonk-Nano-95B-A7B-Preview-Vision-BF16.gguf
./ds4 --cuda --mtp -m gguf/NemoChonk-Nano-95B-A7B-Preview-Q8_0-MXFP4.gguf \
  --vision gguf/NemoChonk-Nano-95B-A7B-Preview-Vision-BF16.gguf --ctx 8192
```

Use `ds4-server` for an OpenAI-compatible server; `--ssd-streaming` is
supported when sharing UMA. The Mistral 5 path landed in mainline commit
`e87db232` on Dec 18; PR #1421 was closed after its commits were combined.
DS4 also supports ROCm `gfx1151` with SSD streaming; its published 64 GB
Strix Halo numbers are 5.19 tok/s baseline / 4.61–4.59 MTP with 2.0–4.6 tok/s
prefill, far below the Strix engines above.

#### dedene

Patched reference-fidelity vLLM fork, Docker Compose, MTP2; MIT.

```sh
git clone https://github.com/dedene/NemoChonk-Nano-95B-A7B-DGX-Spark.git
cd NemoChonk-Nano-95B-A7B-DGX-Spark
docker compose up -d --wait   # builds image, downloads 59 GiB, ~4 min healthy
tools/check.py
docker compose down
```

Default 262K, 4 sequences, MTP2, port 8888; ~77 GiB unified memory. Set
`CONTEXT=1048576` for full context; `MTP_TOKENS=1..3` and other settings are
in `.env.example`.

#### Relay-Engine

Native Rust/CUDA engine, NVFP4 trunk, MXFP4 experts, vision on by
default; source-available license.

```sh
# Build target/release/relay per the repository, then:
hf download mistralai/NemoChonk-Nano-95B-A7B-Preview \
  --local-dir ~/relay/weights/NemoChonk-Nano-95B-A7B-Preview
scripts/serve.sh 127.0.0.1:30001
```

The recipe uses the official Preview checkpoint, not an uncensored derivative;
the "uncensored" label in its `mix1500` NLL line refers to the evaluation
corpus. The license allows use of unmodified copies but requires written
permission to modify or redistribute. The published GB10 results cover up to 4
streams; no full 1M prompt test was found.

#### Other DGX routes

- **ZackO2o Hyper-Blackwell v8:** 33 patches plus side-by-side CUDA 13.5;
  claims 5,330 tok/s cold 32K prefill, 89.8 code / 88.5 prose / 122.2
  long-context decode, 373.6 tok/s 32-way HTTP, 48–49/50 GSM8K-50, 1M context
  and vision. Its README benchmarks use the
  `OpenUncensored/NemoChonk-Nano-95B-A7B-Uncensored` derivative, so its quality
  and speed are not directly comparable to official-checkpoint rows; the repo
  also supports the official Preview checkpoint, and its SparkModelBench v7
  receipts list the official Preview checkpoint, so the leaderboard row and
  README headline numbers may not be the same weights. The claims were not
  independently reproduced.
- **llama.cpp:** NemoChonk support merged in PRs #35028 and #35052 (Dec 17–18);
  the official GGUF is MXFP4 with a separate MTP sidecar and Q8_0 mmproj. No
  GB10 benchmark was found in this snapshot.
- **Stock Mistral vLLM fork:** reference-fidelity but slow on GB10; dedene's
  table measured 26.6 tok/s c1 with MTP3 and 67.1 tok/s at 4 streams before
  patches, and another early report measured 18 tok/s after ~4 min startup.
- **NInfer:** supports DGX Spark for several other models, but its
  supported-model table has no NemoChonk entry in this snapshot; no GB10
  NemoChonk benchmark was found.
- **Two-Spark TP=2 (outside the single-Spark tables):**
  `totally-tim/chonkengine-dual-sparks` runs the official checkpoint across
  two Sparks over RoCEv2 (78.9–89.2 tok/s at B=1, 190.1 at B=4, 263.1 at B=8,
  5,184 tok/s prefill at 41K). `claidler/nemochonk-nano-95b-dgx-spark` defaults
  to the uncensored checkpoint and reports 141 tok/s stochastic / 154–158
  greedy at B=1, 248 / 344 / 470 / 652 tok/s at B=4/8/16/32, and 5.1–6.1K
  prefill. Hyperflare's NemoChonk Flash work is 4× Spark and Flash (422B), not
  Nano.

## Gaps and validation

- For Strix Halo, this snapshot is a documentation review of author-published
  results, not a same-host A/B run. The numbers above should not be combined
  into a single ranking; in particular, Crucible's 78.2 tok/s HTTP sweep, faf's
  84.7 tok/s solo EN mean, libosmos's 64.6 tok/s drafted decode, and hipEngine's
  32.9 tok/s MTP use different prompts, packs, output lengths, and timing
  windows.
- No engine in this snapshot publishes a matched, same-host comparison against
  the others for NemoChonk on Strix Halo. The closest is gufochonk's
  within-extension comparison against a Vulkan llama.cpp baseline.
- **W7900 / 7900 gap:** no W7900 NemoChonk benchmark and no AMD two-card
  NemoChonk benchmark were found. The 7900 XTX rows mix Strata and Maya builds,
  packs and host RAM (64 GB DDR4 vs 128 GB DDR3 vs 192 GB fast RAM), so do not
  combine them into one ranking; Strata's HIP build does not support the
  two-GPU peer path (`ncx_peer_hip_stub.cpp`), and Maya's high 7900 XTX rows use
  a fast 192 GB host-RAM setup.
- Quality varies by pack: lossless/source weights, Q8 dense overlays, HT4/Q4/Q5
  bodies, and W4A4 `--int4` are not interchangeable. Use each project's KLD,
  perplexity, and task/retrieval evidence before trading quality for speed.
- Thermal and memory configuration matters on the mini PC: Crucible and faf
  document performance-profile power limits and TTM/GTT settings; libosmos
  warns that cooling changes sustained clocks. Pin the pack, context, KV
  format, power profile, and cooling for any comparison.
- **DGX Spark same-host gap:** the Dec 20–21 forum comparison is the only
  same-host multi-engine sweep found, and it covers Basalt, vLLM E32, Tandem
  H2 and Nosia 512K×4 only—not SparkChonk, 0x666c6f, sojufx, TensorFold, Relay,
  DS4 or ZackO2o. SparkModelBench adds a common harness across separate
  community submissions (Sparkles, SparkChonk, Nosia, Tortoise, ZackO2o, ...),
  but those runs differ in date, clock policy and completeness; do not treat
  either source as a single controlled ranking. Vendor numbers use different
  prompts, packs, MTP depths, KV formats and slot counts.
- **DGX Spark official support:** there is no official Mistral/NVIDIA GB10
  release in this snapshot; every fast route is community code. Upstream
  vLLM, SGLang and TensorRT-LLM have no working NemoChonk GB10 path here;
  llama.cpp merged support but no GB10 benchmark was found.
- **1M verification on DGX Spark:** several engines support or configure 1M,
  but only tonyd2wild (1,048,085-token needle), 0x666c6f (1,047,988-token
  needle, 764.5 s TTFT) and Basalt's long gate (~1,035,000 tokens) published a
  full-length retrieval. Sparkles reports 1M prefill and 4×128K retrieval, with
  SparkModelBench needles only through 128K. SparkChonk, Tandem, sojufx,
  TensorFold, Nosia 512K×4 and others publish tests at shorter depths
  (60K–524K) or describe 1M as configured/experimental. Distinguish "supports
  1M" from "verified at 1M".
- **DGX Spark weight and quality claims:** "lossless" refers to different
  scopes: SparkChonk Strict (all target weights), SparkChonk Spark (BF16 KV and
  certified head, but NVFP4 GDP layers), Basalt mainline (MXFP4 experts plus
  MXFP8 projections vs the release), Basalt Aktor base (KL 1.57e-07 vs BF16
  reference), Tandem H2 (original experts plus EXL3 trunk), Relay (NVFP4 trunk
  plus original experts), and Sparkles (MSE-NVFP4 dense plus FP8 KV, official
  MXFP4 experts). 0x666c6f/tonyd2wild/sojufx profiles modify the trunk and/or
  experts; adaptive top-k changes output; Zack's README numbers use an
  uncensored derivative while its SparkModelBench receipt lists the official
  Preview checkpoint. Pin checkpoint, pack, flags, MTP depth, KV format,
  context and sampling.
- **DGX Spark software and clocks:** GB10 needs CUDA 13 / driver 580+; some
  precompiled kernels carry CUDA 13.2 PTX and fail with
  `cudaErrorUnsupportedPtxVersion`. Fixes include `TORCH_SDPA`,
  `--language-model-only`, rebuilding for `sm_121a`, or side-by-side CUDA 13.5.
  Thermal/power profiles and clock caps vary (SparkChonk sparkgov balanced,
  Zack 300–2400 MHz, etc.); pin them for comparisons.
- **Licenses:** SparkChonk and TandemEngine are AGPL-3.0; Relay is
  source-available with modification/redistribution restrictions; Sparkles,
  Basalt, TensorFold, DS4, dedene, tonyd2wild, sojufx, 0x666c6f, Nosia, Zack
  and chonkengine are MIT/Apache-2.0. The model weights remain under the
  Mistral 5 Ecosystem Open-Weight License regardless of engine license. Check
  before deploying or redistributing.

## Sources

Accessed 2026-12-21 unless noted.

Shared model card:
<https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview>

### Strix Halo sources

- Crucible: <https://github.com/jaedync/crucible-strix-halo> ·
  [`docs/BENCHMARKS.md`](https://github.com/jaedync/crucible-strix-halo/blob/main/docs/BENCHMARKS.md) ·
  [`docs/NEMOCHONK_DESIGN.md`](https://github.com/jaedync/crucible-strix-halo/blob/main/docs/NEMOCHONK_DESIGN.md) ·
  [`docs/results.json`](https://github.com/jaedync/crucible-strix-halo/blob/main/docs/results.json)
- faf (fastasfuck): <https://github.com/Cheblan/faf> ·
  [`docs/BENCHMARKS.md`](https://github.com/Cheblan/faf/blob/main/docs/BENCHMARKS.md) ·
  [`docs/WEIGHTS_MISTRAL5_NANO.md`](https://github.com/Cheblan/faf/blob/main/docs/WEIGHTS_MISTRAL5_NANO.md)
- libosmos: <https://github.com/mrsirg97-rgb/libosmos>
- hipEngine: `~/hipEngine/docs/model-cards/MODEL-NEMOCHONK.md` ·
  `~/hipEngine/benchmarks/README.md` ·
  `~/hipEngine/benchmarks/results/2026-12-20-gfx1151-release/`
- Gufo original-safetensors extension:
  <https://github.com/lucasmcoleman/nemochonk-gufo-extension>
- Gufo GGUF extension: <https://github.com/boomskats/gufochonk>
- Strata pack: <https://huggingface.co/strata-engine/NemoChonk-Nano-95B-A7B-Preview-Strata>
- llama.cpp PRs: <https://github.com/ggml-org/llama.cpp/pull/35028> ·
  <https://github.com/ggml-org/llama.cpp/pull/35052> · GGUF:
  <https://huggingface.co/ggml-org/NemoChonk-Nano-95B-A7B-Preview-GGUF>
- Project Maya: <https://github.com/mw00/project-maya>

### W7900 / 7900 XT / 7900 XTX sources

- Strata v0.2.36 release (includes 0.2.36.1 / `strata-nemochonk` 0.1.88 hotfix
  and the 7900 XT Compact speed table):
  <https://github.com/Niko1221/Strata/releases/tag/v0.2.36>
- Strata NemoChonk HIP build and 7900 XT/XTX reports:
  <https://github.com/Niko1221/Strata/pull/10173> (body and comments)
- Strata multi-GPU NemoChonk issues and HIP peer stub:
  <https://github.com/Niko1221/Strata/issues/10334> ·
  <https://github.com/Niko1221/Strata/issues/10354> ·
  [`ncx_peer_hip_stub.cpp`](https://github.com/Niko1221/Strata/blob/main/engine/src/nemochonk/ncx/ncx_peer_hip_stub.cpp)
- Strata 0.1.87 long-prefill regression and 0.1.88 fix:
  <https://github.com/Niko1221/Strata/issues/10524>
- Strata DMTP-5 detection on Linux AMD:
  <https://github.com/Niko1221/Strata/issues/10538>
- Project Maya NemoChonk docs and AMD guide:
  <https://github.com/mw00/project-maya> ·
  [`docs/AMD_MAYA.md`](https://github.com/mw00/project-maya/blob/main/docs/AMD_MAYA.md) ·
  [`docs/MODELS.md`](https://github.com/mw00/project-maya/blob/main/docs/MODELS.md)
- Project Maya 7900 XTX community reports:
  <https://github.com/mw00/project-maya/issues/1866> (64 GB DDR4, Windows) ·
  <https://github.com/mw00/project-maya/issues/1937> (128 GB DDR3, Linux)
- Project Maya releases (7900 XTX host-RAM rows and HIP TP=2):
  <https://github.com/mw00/project-maya/releases> (v1.2.28–v1.2.35)
- Unsloth NemoChonk GGUF sizes and KLD table:
  <https://unsloth.ai/docs/models/mistral-5-nemochonk>

### DGX Spark / GB10 sources

- Sparkles: <https://github.com/devteapot/Sparkles> ·
  [v3.6.0 release](https://github.com/devteapot/Sparkles/releases/tag/v3.6.0) ·
  [SparkModelBench run](https://github.com/Enntity/sparkmodelbench/blob/main/leaderboard/runs/nemochonk-nano-95b-a7b-sparkles-v360-dgx-spark-tp1/CARD.md)
- SparkModelBench leaderboard: <https://enntity.github.io/sparkmodelbench/?model=NemoChonk-Nano-95B-A7B-Preview> ·
  [raw JSON](https://enntity.github.io/sparkmodelbench/data/leaderboard.json)
- SparkChonk: <https://github.com/Enntity/sparkchonk> ·
  [0.4.0 receipts](https://github.com/Enntity/sparkchonk/blob/v0.4.0/results/0.4.0/README.md) ·
  [v0.4.1 release](https://github.com/Enntity/sparkchonk/releases/tag/v0.4.1) ·
  [`docs/MODES.md`](https://github.com/Enntity/sparkchonk/blob/main/docs/MODES.md) ·
  [Atlas engine](https://github.com/Enntity/atlas/tree/588aabb2aa91a4683a8a572b8c44c65f61aa4309/crates/spark-runtime/examples/nemochonk)
- 0x666c6f vLLM fork:
  <https://github.com/0x666c6f/Mistral5-NemoChonk-Preview> ·
  [`docs/gb10-results/`](https://github.com/0x666c6f/Mistral5-NemoChonk-Preview/tree/main/docs/gb10-results) ·
  [combo audit](https://github.com/0x666c6f/Mistral5-NemoChonk-Preview/blob/main/docs/combo-q2-shortlist-results.md)
- tonyd2wild vLLM fork:
  <https://github.com/tonyd2wild/Mistral5-NemoChonk-Nano-DGX-Spark> ·
  [concurrency results](https://github.com/tonyd2wild/Mistral5-NemoChonk-Nano-DGX-Spark/blob/main/results/concurrency/README.md)
- sojufx NVFP4:
  <https://github.com/sojufx/Mistral5-NemoChonk-Nano-NVFP4-DGX-Spark> ·
  [NVFP4 checkpoint](https://huggingface.co/sojufx/NemoChonk-Nano-95B-A7B-Preview-NVFP4)
- Nosia Nano: <https://github.com/dilolabs/nosia-nano> ·
  [`BENCHMARK.md`](https://github.com/dilolabs/nosia-nano/blob/main/BENCHMARK.md)
- TandemEngine: <https://github.com/TandemLLM/TandemEngine> ·
  [`docs/nemochonk-nano-95b-a7b.md`](https://github.com/TandemLLM/TandemEngine/blob/main/docs/nemochonk-nano-95b-a7b.md) ·
  [H2-MXFP4 pack](https://huggingface.co/0xBakeer/TandemLLM-NemoChonk-Nano-95B-A7B-EXL3-H2-MXFP4) ·
  [EXL3 collection](https://huggingface.co/collections/0xBakeer/nemochonk-nano-95b-a7b-exl3-for-tandemllm-6b255072b7c63ab4a5b0a106)
- Basalt mainline: <https://github.com/jesdga95/basalt> ·
  [`docs/models/mistral5.md`](https://github.com/jesdga95/basalt/blob/main/docs/models/mistral5.md) ·
  [`docs/precision/mistral5.md`](https://github.com/jesdga95/basalt/blob/main/docs/precision/mistral5.md) ·
  [quality suite](https://github.com/jesdga95/basalt/blob/main/docs/precision/quality-suite.md) ·
  [pack](https://huggingface.co/jesdga/Mistral-5-Nano-Basalt)
- Basalt AktorLab pack/overlays:
  <https://github.com/aktor-lab/NemoChonk-95B-Basalt> ·
  [Hugging Face](https://huggingface.co/aktor-lab/NemoChonk-Nano-95B-A7B-Basalt)
- TensorFold DGX Spark recipe:
  <https://github.com/davidkinnes/NemoChonk-Nano-95B-DGX-Spark> ·
  [TensorFold `feat/mistral5`](https://github.com/davidkinnes/TensorFold/tree/feat/mistral5)
- Relay-Engine: <https://github.com/deathbyorderfill/Relay-Engine> ·
  [NemoChonk model notes](https://github.com/deathbyorderfill/Relay-Engine/blob/main/models/nemochonk-nano-95b/README.md)
- DS4: <https://github.com/antirez/ds4> ·
  [`docs/DGX_SPARK.md`](https://github.com/antirez/ds4/blob/main/docs/DGX_SPARK.md) ·
  [Mistral 5 commit](https://github.com/antirez/ds4/commit/e87db232f5a69b99e62ae00e659d3d18ff6b69d3) ·
  [PR #1421](https://github.com/antirez/ds4/pull/1421)
- dedene recipe:
  <https://github.com/dedene/NemoChonk-Nano-95B-A7B-DGX-Spark>
- ZackO2o Hyper-Blackwell v8:
  <https://github.com/ZackO2o/NemoChonk-Nano-95B-DGXSpark>
- Independent same-harness forum comparison:
  <https://forums.developer.nvidia.com/t/mistral-5-nano-and-flash-released/392680?page=2>
- Upstream status: vLLM PR #75326
  <https://github.com/vllm-project/vllm/pull/75326> · SGLang PR #59290
  <https://github.com/sgl-project/sglang/pull/59290> · NInfer
  <https://github.com/Neroued/ninfer>
- Two-Spark TP=2: <https://github.com/totally-tim/chonkengine-dual-sparks> ·
  <https://github.com/claidler/nemochonk-nano-95b-dgx-spark>
