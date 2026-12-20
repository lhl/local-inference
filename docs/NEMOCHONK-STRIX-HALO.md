---
status: current
owns: Current ways to run Mistral 5 Nano / NemoChonk Nano 95B-A7B on AMD Strix Halo (gfx1151), with published throughput, memory, quality, and run recipes.
---
# NemoChonk Nano (Mistral 5 Nano 95B) on Strix Halo

Snapshot: **2026-12-21**. Scope: `mistralai/NemoChonk-Nano-95B-A7B-Preview`
(95.2B total, ~6.7B active, 1M context, Pixtral vision, native MXFP4 routed
experts, depth-3 MTP head, Tekken v15 tokenizer; checkpoint snapshot
`9cd610c3f4de49ebdaed5ca745acee74757713d6`). The Mistral 5 Ecosystem
Open-Weight License applies to the weights (modified MIT; Model-as-a-Service or
organizations above $1B annual revenue need a separate agreement).

Every external throughput and quality number below is **author-reported** by
the engine project and has not been reproduced in this repo. The projects use
different prompts, output lengths, packs, context settings, sampling, and
concurrency protocols, so rows are leads, not a controlled leaderboard. For the
general engine landscape, see [External inference engines](EXTERNAL-ENGINES.md).

## Short answer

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
  Dec 17–18, 2026, but no Strix Halo benchmark has been published yet.
- **Not a Strix Halo route today:** upstream vLLM and Mistral's vLLM fork. The
  fork's NemoChonk path rejects ROCm `gfx1151` quantization and capability
  checks and depends on NVIDIA FlashInfer/CuTe-DSL kernels.

## Packs, filesize, and quality vs the released model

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

## Published rates

Quantization, filesize, and KLD for each pack are summarized in
[Packs, filesize, and quality vs the released model](#packs-filesize-and-quality-vs-the-released-model).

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

## Run recipes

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

## Gaps and validation

- This snapshot is a documentation review of author-published results, not a
  same-host A/B run. The numbers above should not be combined into a single
  ranking; in particular, Crucible's 78.2 tok/s HTTP sweep, faf's 84.7 tok/s
  solo EN mean, libosmos's 64.6 tok/s drafted decode, and hipEngine's 32.9
  tok/s MTP use different prompts, packs, output lengths, and timing windows.
- No engine in this snapshot publishes a matched, same-host comparison against
  the others for NemoChonk on Strix Halo. The closest is gufochonk's
  within-extension comparison against a Vulkan llama.cpp baseline.
- Quality varies by pack: lossless/source weights, Q8 dense overlays, HT4/Q4/Q5
  bodies, and W4A4 `--int4` are not interchangeable. Use each project's KLD,
  perplexity, and task/retrieval evidence before trading quality for speed.
- Thermal and memory configuration matters on the mini PC: Crucible and faf
  document performance-profile power limits and TTM/GTT settings; libosmos
  warns that cooling changes sustained clocks. Pin the pack, context, KV
  format, power profile, and cooling for any comparison.

## Sources

Accessed 2026-12-21 unless noted.

- Model card: <https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview>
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
