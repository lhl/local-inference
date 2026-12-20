---
status: current
owns: Source-level teardown of how Crucible and faf make NemoChonk fast on gfx1151, where hipEngine loses time, and a prioritized list of techniques for hipEngine to adopt.
---
# hipEngine NemoChonk speedup plan from the Crucible and faf teardowns

Snapshot: **2026-12-21**. Scope: `mistralai/NemoChonk-Nano-95B-A7B-Preview` on
Strix Halo `gfx1151`. This is a **read-only source review** of the local clones
`~/crucible-strix-halo` (`v0.51.3`, `b8d0cec`) and `~/faf` (`2.1.0`, `28882c0`),
compared against `~/hipEngine`. No GPU runs, no model downloads, and no engine
changes were made for this note.

Every Crucible and faf throughput number below is **author-reported** and uses
that project's own prompts, packs, context settings and timing windows. The
hipEngine numbers are from its committed release/benchmark artifacts. Weight
traffic figures are **computed estimates** from the documented geometry and
pack formats; effective bandwidth figures derived from them are **inferred**,
not measured.

## 1. Headline gap

| Engine / pack | Prefill | Plain decode (AR) | MTP / drafted decode | Concurrent |
| --- | ---: | ---: | ---: | ---: |
| Crucible `4.41 bpw` (`v0.50.0` sweep, current `v0.51.3`) | 2,515 tok/s @16K; 2,422 @32K | 53.65 tok/s greedy (`v0.46.7` direct bench) | 78.2 greedy / 76.5 sampled (MTP-5/3) | C=8: 194.3 / 187.2 agg |
| faf `speedy-ht4` (`2.1.0`) | 2,137 @16K; 2,089 @32K; 1,940 @128K | not published | 84.7 solo greedy EN mean; 78.7 All-6 | 4 slots: 125.8 agg (2.0.0 config) |
| faf `near_native` (`2.1.0`) | 2,005 @16K; 2,035 @32K; 1,915 @128K | not published | 70.5 solo greedy EN mean | — |
| hipEngine W8/FP8 (`v0.10.0` release) | 897 @512 median; 871 @4096 | 27.8 tok/s (512 in/128 out) | 32.9 tok/s short run; 32.62 on 9-prompt suite (47.28% acceptance) | C=8 AR 81.3; MTP 96.7 all-accepted, 59.8 distinct vs AR 74.3 |

The gap is roughly **2.5x prefill and 2.4–3x MTP decode** against the published
rows. It comes from three independent causes that compound:

1. **More weight bytes read per token.** hipEngine keeps an 8-bit trunk plus a
   BF16 LM head and a Q8 coarse screen; Crucible/faf run a 4–6 bit packed trunk
   and a shortlist/low-rank head.
2. **Lower effective bandwidth / matrix utilization.** hipEngine launches many
   separate kernels, uses a sequential per-token GDP prefill recurrence, and a
   single MXFP4 WMMA tile shape for MoE prefill. Crucible/faf fuse projections
   into shared grids, use load-time panel/swizzled layouts, double-buffer LDS,
   and use matrix-unit kernels for GDP/MoE/attention.
3. **Speculation is expensive and shallow.** hipEngine's MTP draft step scans
   the full 262,144-row W8 LM head (~805 MB) for every draft token, caps depth
   at 3, and has no suffix/lookup source or tree leaves. faf's two-stage head
   reads ~69 MB per draft step; Crucible's draft reads ~40–50 MB; both also get
   more tokens per target pass from deeper chains, suffix/lookup drafts and
   tree verification.

### 1.1 Active weight traffic per token (computed estimate)

Using the checkpoint geometry in `docs/NEMOCHONK_DESIGN.md` (40 blocks, 32 GDP
+ 8 DSA, 28 MoE + 4 dense, 512 experts top-10, 262,144×3072 head) and each
engine's format:

| Engine path | GDP body | DSA body | Dense + shared + routed proj | Router gate | Routed experts (MXFP4) | LM head | Total MB/token |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| hipEngine W8 trunk + Q8 screen | 1,972 | 230 | 1,183 | 88 | 936 | 805 (screen) | **5,214** |
| hipEngine W8 trunk + BF16 head | 1,972 | 230 | 1,183 | 88 | 936 | 1,611 | **6,019** |
| Crucible `4.41 bpw` + Q4 screen | 1,029 | 179 | 712 | 44 | 936 | 428 (Q4 screen) | **3,327** |
| Crucible `4.41 bpw` full head | 1,029 | 179 | 712 | 44 | 936 | 654 (Q8/Q6) | **3,554** |
| faf `speedy-ht4` + 2-stage head | 981 | 129 | 635 | 44 | 936 | 75 (PCA Q4 + gather) | **2,801** |
| faf `near_native` + 2-stage head | 1,963 | 230 | 1,183 | 44 | 936 | 75 | **4,430** |

This is why the packs matter before any kernel work: hipEngine's active decode
traffic is ~1.6x Crucible and ~1.9x faf `speedy-ht4`. The gap in effective
bandwidth is real too: hipEngine AR at 27.2 tok/s moves ~5.2 GB in ~36.8 ms
(~142 GB/s effective on a ~273 GB/s theoretical bus), while Crucible AR at
53.65 tok/s moves ~3.3 GB in ~18.6 ms (~178 GB/s). Crucible/faf therefore get
both **fewer bytes** and **more bytes/s**.

## 2. How Crucible gets its speed

### 2.1 Load-time packing of every dense projection, with quality kept per bit

`engine/model/nemochonk/weights.h` (`ProjectionBits`, `PackG64`, `PackLow`) and
`docs/NEMOCHONK_DESIGN.md`:

- **Per-projection bit allocation at load time.** GDP input (concatenated
  `wq/wk/wv/wo_gate`) is Q4; GDP output and DSA q/k/v/o are Q6; dense/shared
  FFN and routed-down are Q5; router/indexer and the first 65,536 head rows are
  Q8_G64; the remaining head rows are Q6; MTP projections are Q4. Total
  `4.41 bpw` (52.69 GB text+MTP) with author-reported KLD 0.01101 nats
  (96.9% top-1) over 162 rows vs its exact path, and 0.01315 over 288 OOD rows.
- **Fitted scales, not RTN.** `kernels/g32.h` `PackLowGroups` fits a signed
  BF16 scale per 32 weights with 9 trial scales and warp-shuffle reductions
  (least-squares fit on the quantized codes); `kernels/g64.h` `PackGroups`
  uses a per-64 scale for Q8. `PackLow` supports Q4/Q5/Q6 with a split bit
  plane for the high bits.
- **Experts stay native MXFP4** (codes untouched), but UE8M0 scales are packed
  in memory (`kernels/expert_scales.h`): W1 stores a base exponent plus twelve
  2-bit deltas per word; W2 stores sixteen 2-bit deltas from 119; tagged words
  escape to a raw block for outliers/collisions. This cuts scale traffic and
  keeps scales in a few cache lines.
- **Exact mode exists.** `CRUCIBLE_EXACT=1` keeps raw scales and BF16/MXFP8
  projections for comparison; the packed path is the default.

### 2.2 Decode kernels: fused dequant+GEMV, streaming hints, row batching, dedup

`engine/model/nemochonk/kernels/decode.h`, `g32.h`, `g64.h`, `fused_decode.h`:

- **Register-level dequant in the dot loop.** E2M1 nibbles unpack through
  `__builtin_amdgcn_perm` LUTs to `half8`; Q4/Q5/Q6/Q8 codes unpack 16 at a
  time from aligned 64-bit loads (`Block::Value`) and accumulate with FP32
  scale applied once per 32-value group. No dequantized weight copy in global
  memory.
- **Cold streaming loads.** `StreamRsrc` + `__builtin_amdgcn_raw_buffer_load_*`
  with `kCold` cache hint for weights that are read once per token; scales are
  read as packed quads and expanded with `expert_scales::ExpandQuad`.
- **Batch rows share a weight pass.** `Rows` template specialization covers
  1..16 rows (`DecodeWidth`), with `Count` routes per expert wave; 32-row
  batched decode (`kPackedRows=32`) for multiple slots. The four-adjacent-lane
  `ExpertFold` uses DPP/perm-lane reduction to keep exact reduction order.
- **Repeated expert IDs across rows are merged** (`ExpertBody<..., Merge=true>`
  uses ballots to find 2–4 slots selecting the same expert and computes them
  in one weight read).
- **Fused grids hide launch gaps.** `fused_decode.h` `InputProjections` puts
  independent projections that share an input into one kernel grid: GDP
  QKV/gate + Q8 decay/beta + DSA index/key/value + next shortcut down + gate.
  `WideMx` fuses the wide residual read/write with MX activation preparation;
  `ProjectExperts` fuses routed W1 and shared W1 in one dispatch;
  `ProjectWide`/`ProjectPair` fuse shared W2 + routed W2 + the next wide read.
- **Lossless Huffman BF16 path** (`kernels/huffman*.h`) for the exact/strict
  head and lossless projections: BF16 rows are entropy-coded in memory and
  decoded in LDS inside the GEMV, so even the strict path reads fewer bytes.

### 2.3 Vocabulary head screening and the draft head

`kernels/head_screen.h`, `gpu_forward.h`, `batch_forward.h`:

- **Exact target screening.** A per-row Q4 table (262,144×3072 Q4 ≈ 402 MB,
  plus per-row BF16 scales and a residual radius) scores the vocabulary first.
  A Cauchy-Schwarz bound plus a rounding allowance proves an ID cannot beat an
  exact candidate; survivors are recomputed with the original Q8/Q6 projection.
  Full-logit requests repeat the full projection from the saved hidden vector.
  The doc reports 0.011 nats KLD and exact winner parity in the operator gates.
- **Draft head is tiny.** Only the first 16,384 IDs use a Q4 draft head; each
  remaining band of 32 IDs contributes one candidate ranked by the previous
  committed row (coarse scores allowed for ranking only); the selected ID is
  scored with target weights. That is ~24k rows of work per draft step instead
  of a full 262k-vocab scan.
- **MTP policy.** Single slot defaults to MTP-5 greedy / MTP-3 sampled; exact
  verification by the target sampler (including a keyed random `p_i/(-log U_i)`
  vendor sampler). `--lookup 7` adds a suffix-copy draft source (default 0,
  enabled by the HTTP scheduler on speculative requests). With one slot and the
  vendor sampler, a full MTP-3 window can use a **2-branch tree**: one extra
  leaf at the root and another at the first proposal, up to 7–8 target rows;
  sparse queries exclude siblings, dense queries pack ancestors, and the target
  selects the surviving leaf. GDP snapshots make rollback cheap.
- **Multi-slot.** Up to 32 target rows concatenated in request order; the trunk
  and head share weight reads across rows; the GDP kernel advances one head per
  slot in token order; W1/W2 share one route permutation across slots without a
  host sync. At six or more active requests the default path skips MTP and
  keeps the draft cache current.

### 2.4 Prefill kernels: panels, double-buffered LDS, packed activation reuse

`kernels/panel.h`, `tiled.h`, `prefill.h`, `g64.h`, `gdp.h`:

- **Load-time panel/striped layouts.** Q8_G64 uses 32-row panel layouts
  (`PanelOffset`) and transposes 128-byte strips for K=4096 projections to avoid
  channel hot spots; MXFP4 experts use a striped W2 layout (`W2Offset`) and
  route tiles coalesce up to 64/128 rows of one expert per weight pass
  (`GroupKernel`, `TileBound`).
- **Weights decode into WMMA fragments, not global memory.** `Q8G64Prefill`
  reads 16 int8 codes as `U32x4` and converts directly to a BF16 `short16`
  fragment; `PanelStage stages[2]` double-buffers LDS so the next K strip loads
  while the current one does WMMA; `PanelExpert` uses a `BfTable` LUT per
  MXFP4 scale byte.
- **Activation reuse across W1/W2.** `PanelExperts` runs W1 with a 128-row panel
  and writes a packed BF16 activation layout for W2 (`StoreActivated`,
  `RoundActivated`), so W2 consumes the same panel layout without a
  repack/transpose. A 65,536-entry activation LUT replaces tanh per route.
- **Prefill shape policy.** Default mode processes up to 4,096 prompt rows per
  pass; unaligned chunks split into `(m/512)*512` aligned rows plus a tail;
  long prompts use 16,384-row launches with the last short part joined in.
- **GDP prefill is one fused, register-resident kernel per head.**
  `kernels/gdp.h` `scan_body`/`FusedScan`: 512 threads per head, state matrix
  in VGPRs (`state[values][4]`), convolution taps and norm weights in
  registers, 8-token tiles prepared in LDS, and conv1d+SiLU, decay/beta, L2
  norm, 3-Householder update, gated RMSNorm fused in the same launch. It
  supports batched windows, snapshots and tree branches in the same kernel.

### 2.5 DSA/indexer and serving

- `kernels/dsa.h`: packed `DsaKvRow` = 256+256 FP8 bytes + 4 FP32 scales (528 B)
  and separate 64-row index pages; split-K MQA with partial merge; panel index
  scoring uses six WMMAs on balanced base-64 digits to recover the exact FP8
  dot product, with 16K-key windows sized for the 32 MiB MALL; radix top-k
  selection.
- Serving (`engine/serve/batched_serve.h`): lookup index on speculative
  requests, interleaved decode (one decode pass before each 512-row chunk when
  another slot is decoding), near-done decoder gets up to 32 extra steps or
  750 ms, host snapshot cache + slot resume, and a 512-token tail recompute
  boundary between prompt and decode reduction orders.
- `docs/how-it-got-fast.md`: lookahead prefetch on a second stream reads the
  next weights into the 32 MiB MALL while main kernels run (1.15–1.21x on a
  layer-sized chain; no gain at ≥4 MiB chunks).

## 3. How faf gets its speed

### 3.1 Two production packs with different precision/speed tradeoffs

`docs/WEIGHTS_MISTRAL5_NANO.md`:

- **`speedy-ht4`** (50.34 GiB): native MXFP4 experts + Block-16 LDLQ + QTIP
  Hadamard Trellis (`HT4`, 4.0 bpw) on the dense/GDP/attention/shared body +
  `Q8_G64` on `latent_proj`, `lm_head`, `mtp` and `tok_embeddings`. Author KLD
  0.00897 WT2 / 0.01617 OOD (96.76% top-1).
- **`near_native`** (52.01 GiB): Q8_G64 across the body, KLD 0.00202 / 0.00336
  (98.68% top-1).
- **`vision.faf`** 3.11 GiB Pixtral BF16, loaded by default.

### 3.2 Decode: split-K HT4/Q8 kernels, 0-ULP across M, fused transforms

`kernels/linear_ht4.hip`, `ht4_device.hpp`, `wmma_gemm.hpp`, `linear_q8.hip`:

- **HT4 decode** (`linear_ht4_decode_kernel`): MR=1..8 row specialization with
  8 split-K waves per output tile, software-pipelined weight prefetch across K
  tiles, hash-based trellis codebook decode to FP16 pairs, `DualTile` computes
  gate and up in one weight pass. M=9..16 uses an LDS-staged single-pass kernel
  so weights are read once; the decode path is bit-identical (0-ULP) across
  M=1..16, which keeps AR/MTP parity.
- **Q4/Q5/Q6/Q8 decode** (`linear_q4/q5/q6/q8.hip`, `q_device_common.hpp`):
  `v_dot2_f32_bf16` (`__builtin_amdgcn_fdot2_f32_bf16`) on BF16 pairs, packed
  `P16` layout for 16-row tiles, split-K per output row, fused gate/up SwiGLU
  kernels, combined `h` output with expert RMSNorm.
- **Fused transforms.** HT4 linear works in a rotated (FWHT-128) basis:
  `gdp_gated_rmsnorm_fwht128_in_f16` fuses the gated RMSNorm and the input FWHT
  for `gdp_wo`; `fwht128_out_clamped_relu2_fwht128_in_f16` fuses the output
  transform, clamped-ReLU² and the next input transform between shared W1 and
  W2. `gdp_front_from_ht4` fuses the GDP conv/decay/beta front end with the
  HT4 output transform for T≤16.

### 3.3 Prefill: WY/UT GDP, raw-code WMMA, specialized MXFP4 grouped tiles

- **GDP WY/UT chunked WMMA prefill** (`kernels/gdp.hpp`): Householder-3
  Gated DeltaProduct in chunks of BT=10 via WY/UT factorization on the matrix
  units, 8 waves, 0 spills, strip length 510 tokens so `gdp_front` →
  `gdp_wy_wmma_prefill` stays resident in the 32 MiB MALL (~16.4 MiB).
  `gdp-precision = half-u` (F16 hi+lo on U/PU/K^T U) is ~1.62x faster than
  the exact sequential scan; `half` is ~1.83x. Default config is `half-u`.
- **Dense WMMA with raw codes in LDS** (`kernels/wmma_gemm.hpp`): stage Q4/Q8
  codes as BF16 in LDS and apply group scale/min to the FP32 accumulator
  (`acc += s * Σ bf16(x)·q + m * Σ bf16(x)`), avoiding a dequantize+round per
  element; or an F16 dequant path. HT4 large-M WMMA uses BM=64/128, BN=128,
  BK=32, with fused gate+up SwiGLU staging x once (`linear_ht4_wmma_swiglu_kernel`).
- **MXFP4 grouped prefill** (`kernels/moe_mxfp4.hip`): one route grouping for
  W1/W2; pre-gather x (`mxfp4_pregather_x_kernel`); weight tile decoded once
  per tile of up to 64 or 128 rows; multiple tile shapes selected by
  rows-per-expert (`64x64 2x2`, `128x64 1ts/4ts`, `128x128 bk32/bk64`,
  256 threads, 16–32 KiB LDS); XOR-swizzled LDS for 0 bank conflicts and
  0-ULP parity with the simple kernel; software-pipelined K loop; combine
  fused with expert RMSNorm.
- **Small-T paths**: `T >= 17` uses grouped WMMA; `2 <= T <= 16` uses a
  deduplicated gather/combine (each expert read once for repeated routes);
  `T=1` uses the 8-lane per-row decode kernel. `dedup` and `M=1` are
  bit-identical.
- **Chunking**: solo `chunk = 8192`, `chunk-shared = 512`, `prefill-yield = 4`
  with a DRR GPU arbiter; 3D+1P mixed decode rose from 5.61 to 14.31 tok/s/slot
  after the `chunk-shared=512, prefill-yield=4` default. `chunk` is chosen at
  the RDNA 3.5 compute-saturation knee; `chunk-shared` keeps enough rows per
  expert (~20 tokens/expert at 1024) while bounding decode ITL.

### 3.4 MTP: two-stage Act-PCA heads, calibrated cost gating, suffix drafting

`kernels/draft2s.hip`, `runtime/act_pca.cpp`, `serve/mtp_calib.cpp`,
`serve/suffix_draft.hpp`, `serve/engine.cpp`, `docs/CONFIGURATION.md` §4–5:

- **Two-stage vocabulary heads.** At first startup, capture ~1,022 real BF16
  hidden states and compute an orthonormal rank-512 basis `E[512, 3072]`
  (FP64 dual-Gram eigensystem), cached as `draft2s_pca_r512.bin` (~2.6 MB).
  Stage 1 projects `x_r = x·E^T`; Stage 2 scores compressed Q4 (`G=64`)
  projection weights over the vocabulary and shortlists top `M_cand` rows with
  a zero-overflow two-pass 24-bit radix histogram; Stage 3 runs exact Q8 gather
  dots on only the shortlisted rows. Draft: `M_cand=512, cap=1024` (~74 MB for
  the full 248k Qwen vocab; ~35 MB with `en` filter), cuts draft step latency
  30–44% (1.28→0.88 ms on Qwen) and raises draft top-1 vs Q8 from 96.5% to
  100%. Verify: `M_cand=1536, cap=2048` (~74 MB vs 676 MB full Q8), saves
  2.2–2.7 ms per verify round (+6–12% end-to-end tok/s). Auto-fallback to full
  Q8 for `top_k=0`, `top_k>20`, grammars, `logit_bias`, FP32.
- **MTP policy.** Default `mtp-draft = 7`, margin 1.5 with escalating slope
  0.08 per step, `mtp-gate-rule = cost`, `sampled-gate = cost`: startup
  calibration measures draft/verify latency grids on the actual GPU
  (`mtp_calib.cpp`), and each step compares expected emitted tokens per ms
  against the calibrated verify cost curve with an online Renewal-Reward EMA.
  Multi-slot draft depth is capped to `max_verify_rows / n - 1` (16 verify rows
  total for Mistral 5; 2 slots → 7, 3 → 4, 4 → 3).
- **Lossless suffix drafting** (`suffix_draft.hpp`): per-slot LZ77-style hash
  chains over the prompt + generated history; a suffix match agrees with the
  MTP head's first draft, then replaces the chain with the copied continuation.
  A per-position Beta-smoothed `SuffixAcceptance` model chooses the draft length
  maximizing expected emitted tokens per verify millisecond; `strip_line_numbers`
  creates a lookup view that ignores tool-output line prefixes. Defaults:
  `suffix-draft-max=10`, `suffix-min-match=4`. Published agentic suite gains:
  +7.1% geomean on Qwen4, +3.9% on Flash-Next; up to +28% on rewrite/refactor
  turns. Drafts are verified by the target (greedy argmax or Leviathan with
  point-mass q), so they never change output.
- **Lossless draft vocab filter** (`mtp-vocab-filter=en`): prunes non-English
  blocks from the draft head only (93,294 of 248,320 rows on Qwen); full
  verifier untouched. Q4 footprint 161.1→134.3 MB, draft step 1.58→1.28 ms.

### 3.5 Attention, KV8, and serving

- **DSA prefill WMMA v2** (`kernels/attention_mqa.hip`): 256 threads, Bc=128
  keys/iteration, zero `s_K` LDS (K loaded direct to registers with half-wave
  shuffle packing and software prefetch), 256B-contiguous V reads into LDS,
  streaming `topk_idx` loads, ≤24 KiB LDS (2 workgroups/CU), 0 spills.
- **KV8** (`kernels/kv8.hip`): asymmetric 8-bit KV with per-channel K scales
  over 32-row groups and per-block V scales; tail rows kept in a spare buffer
  and committed on keep; verify can swap the whole tail on full accept.
- **Multi-tier prompt cache** (`docs/CONFIGURATION.md` §2.8): RAM hot snapshots
  plus NVMe `O_DIRECT` delta checkpoints, memory governor (`low-memory=adapt`),
  write throttling and free-space floors.
- **Concurrency** (`docs/BENCHMARKS.md`): 4 slots, 3D+1P prefill/decode
  isolation via DRR `GpuArbiter` with `chunk-shared` and `prefill-yield`.

## 4. Where hipEngine loses time now

### 4.1 Decode (27.8 AR / 32.9 MTP vs 78–85 MTP)

- **Weight bytes:** W8 trunk + BF16 head/Q8 screen is ~5.2 GB/token vs ~3.3 GB
  (Crucible) and ~2.8 GB (faf speedy). GDP `gdp_in_proj` alone is 1.97 GB at
  W8 vs ~0.9–1.0 GB at Q4/HT4. This is the single largest term in decode.
- **Draft head:** every draft token reads the full 262,144×3072 W8 LM head
  (~805 MB) for argmax (`ensure_w8_lm_head`, `argmax_logits`); faf's two-stage
  draft reads ~69 MB, Crucible's ~40–50 MB. At depth 3 the extra draft steps
  are a large fraction of the cycle, which is why hipEngine's own experiments
  found depth 4–5 slower and why adaptive MTP only uses depth 1/3.
- **Target head:** the exact greedy screen uses a Q8 coarse table (~805 MB)
  plus BF16 rescore; a Q4 screen (Crucible) or rank-512 PCA shortlist (faf)
  reads 2–11x less.
- **Fusion/launches:** hipEngine issues separate kernels for wide residual
  read/write, RMSNorm, MX prep, copies (`_copy_rows` for q/k/v), each
  projection, and MoE stages. Crucible packs independent projections into one
  grid and fuses residual/MX prep and shared/routed W1/W2. The 2026-12-18
  profile found single-token GPU-busy 99.87%, so host launch overhead is not
  the issue; the per-kernel memory traffic and wave utilization are.
- **Multi-slot MTP regression:** on distinct prompts at width 5–8, MTP is
  0.89–1.04x AR. Width-8 caps depth at 1; the shared cycle depth/AR fallback
  helps but does not fix the underlying cost of verifying/drafting wide batches.

### 4.2 Prefill (871–897 tok/s vs 2,137–2,515)

- **GDP recurrence is a sequential token loop.** `nemochonk_gdp_recurrence_prefill_bf16_kernel`
  and the rowsplit variant loop `t = 0..tokens` with block-wide `__syncthreads`
  per token. 32 GDP layers make this a large serial component. faf uses a
  chunked WY/UT WMMA prefill (1.62–1.83x faster than its own sequential scan);
  Crucible fuses conv/decay/beta/L2/gated-RMSNorm into a register-resident
  512-thread-per-head scan with 8-token tiles.
- **MoE prefill kernel is a single simple WMMA tile.** hipEngine's sorted
  MXFP4 WMMA kernel uses 128 threads, BN=128, BK=64, 16-row tiles up to 64
  rows, decodes MXFP4 into BF16 shared memory every K block, and has no
  double-buffering, XOR swizzle, tile-shape selection, pre-gather, or fused
  combine/norm. The 2026-12-19 profile put sorted MoE at ~1.06 s of ~2.95 s
  wall at 4096 tokens (~36%). faf has 4 tile shapes (64×64, 128×64, 128×128
  BK32/64), XOR-swizzled LDS, software-pipelined K, raw-code LDS + FP32
  accumulator scales, pre-gather, dedup small-T and fused combine+norm;
  Crucible has 128-row panels, scale LUTs, packed activation reuse and shared
  W1/W2 panel layout.
- **Dense prefill uses BF16 weights for most shapes** and separate
  activation/wide-residual kernels. Crucible/faf run 4–6 bit weights through
  WMMA panels and fuse gate/up+SwiGLU or the output/input transforms.
- **Chunk size:** single-slot chunk is 2048; a 4096-token prompt takes two
  full weight passes. Crucible uses 4096-row passes (16K-row launches for long
  prompts) and faf uses 8192 solo. Larger chunks also improve MoE expert row
  density and amortize weight reads.
- **Attention/indexer:** hipEngine's dense FP8 WMMA attention is ~125 ms at
  4096 (~4%); faf's Bc=128 register-K kernel and Crucible's WMMA-emulated FP8
  panel indexer are faster and scale better to long context.

### 4.3 MTP and serving

- Max depth 3, binary adaptive depth 1/3, group depth shared across the batch,
  no tree, no suffix/lookup drafts, no margin/cost gate, no calibrated verify
  curve. Sampled MTP keeps host logits (greedy uses device screen).
- Explicit-only MTP admission because mixed-acceptance batches lose to AR.
- Prefix reuse is 512-token radix entries with paged KV; no multi-tier NVMe
  delta cache, no suffix index per slot, and no prefill-yield/DRR arbitration
  beyond 512-row chunks when a decoder is active.

## 5. Prioritized improvements for hipEngine

Ordered by expected end-to-end gain per unit of risk. P0 items are the ones
that move the headline number; P1 and P2 close the remaining gaps and harden
the serving path.

### P0-1. Add a load-time low-bit packed trunk (Q4/Q5/Q6 G32 + Q8_G64)

**Adopt:** Crucible's `ProjectionBits` mapping and `PackLowGroups` least-squares
scale fit; faf's `Q8_G64` group layout and raw-code-in-LDS WMMA idea.

**Where:** `hipengine/runtime/nemochonk_device.py` (`_maybe_quantize_bf16`,
`_w8_trunk_key`, `_gemm_bf16`), `hipengine/kernels/hip_gfx1151/nemochonk.hip`,
and a new packer module near `hipengine/loading/nemochonk.py`. Extend the
existing `w8a16_linear` kernels (or add a gfx1151 packed-linear family) to
4/5/6-bit codes with per-32 BF16 scales and group-scaled FP32 accumulation.

**Mapping to start with (matches Crucible's 4.41 bpw path):**

| Projection | Bits |
| --- | ---: |
| GDP input (`wq/wk/wv/wo_gate` concatenated) | Q4 G32 |
| GDP decay/beta logits, router gate, indexer | Q8 G64 |
| GDP output (`wo`), DSA q/k/v/o | Q6 G32 |
| Dense FFN, shared FFN, routed-down | Q5 G32 |
| Routed-up / latent projections | test Q5 vs Q8 |
| LM head first 65,536 rows | Q8 G64 |
| LM head remaining rows | Q6 G32 (or 2-stage head, P0-2) |
| MTP projections | Q4 G32 |

**Kernel techniques to copy:**
- Decode: 16-row template specialization (`Rows=1..16`, plus batched 32),
  aligned 64-bit code loads, E2M1/perm LUT decode, group scale applied once per
  32 weights, fixed split-K reduction order so outputs stay bitwise equal across
  row counts (needed for AR/MTP parity), streaming cold cache hints for
  one-shot weights, packed scale quads.
- Prefill: load-time panel layout (32-row panels, K=4096 strip transpose,
  striped W2), 128-row WMMA panels with double-buffered LDS stages, weight
  decode directly into WMMA fragments where possible (Crucible Q8_G64 reads
  int8 → BF16 fragment in registers), activation LUT for clamped-ReLU², and
  packed BF16 activation output from W1 for W2.
- Experts: keep native MXFP4 codes; pack UE8M0 scales in memory (base exponent
  + 2-bit deltas with escape) and use the permute-LUT decode.

**Expected impact:** ~1.5–1.9x lower active weight traffic (5.2→~3.3 GB/token),
plus lower prefill weight bandwidth. Crucible's author-reported KLD is 0.011
nats / 96.9% top-1 vs its exact path; validate with hipEngine's own gold NLL,
retrieval and task battery before making it default. Keep `strict` BF16.

**Risks:** quant quality on hipEngine's quality gate; reduction-order changes
break bitwise AR/MTP parity unless the kernel keeps one contraction order per
row; load-time packing adds startup time (hipEngine already spends ~2.7 s on W8
quantization; parallelize and stream shards like the existing loader).

### P0-2. Replace full-vocab heads with two-stage/low-rank shortlist heads

**Adopt:** faf's Act-PCA two-stage pipeline (`runtime/act_pca.cpp`,
`kernels/draft2s.hip`) for both draft and target verify, or Crucible's simpler
Q4 screen + banded draft if rank-512 calibration is too invasive at first.

**Where:** `NemochonkDeviceRunner._lm_head_screen_argmax` and the MTP runner's
`enable_w8_lm_head`/`argmax_logits`; add a resident Q8_G64 (or Q8) copy of the
head built at load time, and a calibration cache file.

**Details:**
- Calibrate an orthonormal `R=512` basis from ~1,000 real hidden states on
  first load (or ship a precomputed basis in the model cache); cache it so
  restarts are ~0.2 s.
- Stage 1: `x_r = x·E^T` (3072→512 BF16).
- Stage 2: Q4 G64 preview over 262,144 rows (~67 MB) + two-pass 24-bit radix
  histogram to shortlist top `M_cand` (512 for draft, 1536 for verify; cap
  1024/2048).
- Stage 3: exact Q8 (or BF16 for strict) dot on the shortlisted rows, then
  argmax/top-k. Auto-fallback to full head for grammars, `logit_bias`,
  unsupported sampling/top-k, and FP32.
- Keep exact winner values/token parity tests like hipEngine's existing screen
  test; measure NLL/top-1 vs BF16 strict.

**Expected impact:** draft step traffic ~805 MB → ~69 MB (~11x); target verify
head ~805 MB → ~69 MB (~11x). faf measured 2.2–2.7 ms saved per verify round
and 30–44% draft-step latency cut on Qwen; on hipEngine the draft step is a
bigger share, so the win should be larger and makes depth 3/5 profitable.

### P0-3. Rework MTP policy, add suffix/lookup drafts and tree verification

**Adopt:** faf's calibrated cost gating and escalating margin, suffix drafting
and line-number-stripping lookup view; Crucible's lookup index and 2-branch
tree.

**Where:** `hipengine/generation/nemochonk.py` (`_AdaptiveMTPDepth`, resident
draft/verify loop), `hipengine/runtime/nemochonk_device.py` (MTP runner,
rollback), `hipengine/models/nemochonk.py` (capability declaration).

**Details:**
1. **Cost-gated depth:** measure draft-step and verify-row latency grids at
   startup (or from the benchmark harness), persist in a cache; compare
   expected emitted tokens per ms; use margin gate 1.5 + 0.08/step for greedy.
   Raise max depth to 5 greedy / 3 sampled (Crucible defaults) once the draft
   head is cheap.
2. **Suffix/lookup drafting:** per-slot hash-chain `SuffixIndex` over prompt +
   generated tokens; match with the head's first draft; choose length via a
   per-position acceptance model (`best_len` maximizing tokens/ms); enable on
   speculative requests by default with `min_match=4`; include the
   line-number-stripped view for tool outputs. Crucible's lookup uses min 8
   IDs, max match 32, and a per-request proposal cap `floor(32/active)-1`.
3. **Tree speculation:** at minimum add the 2-branch leaf at the root and
   first proposal (up to 7–8 target rows) for single-slot vendor sampling;
   requires tree-mask handling in sparse MQA/indexer and branch rollback. GDP
   snapshots and `KVLiveSpans` copy-on-write are already present, but the
   attention/indexer kernels need sibling-exclusion/ancestor-packing support.
4. **Multi-slot row budget:** cap per-slot draft depth by
   `max_verify_rows / n - 1`; share draft/verify weight passes across slots;
   use per-row cost gating or drop to AR for rows below the acceptance floor.
5. **Revisit automatic MTP admission:** after the draft head and cost gate are
   in, rerun the width-1..8 serving evidence; if mixed-acceptance widths beat
   AR, ship MTP enabled on the default path (currently explicit-only).

**Expected impact:** removes the ~5 ms/draft-step cost, raises accepted tokens
per target pass, and adds large code/edit/tool-call gains from suffix drafts
(faf: +7% geomean agentic, up to +28% on rewrite turns; Crucible copy workloads
reach 155.9 tok/s with lookup).

### P0-4. Replace sequential GDP prefill with chunked WY/UT WMMA or fused scan

**Adopt:** faf's `gdp_wy_wmma_prefill` (BT=10, 510-token strips sized for the
32 MiB MALL, `half-u` F16 hi+lo on U/PU/K^T U) and/or Crucible's
register-resident `FusedScan` (512 threads/head, 8-token tiles, fused
conv/decay/beta/L2/gated RMSNorm).

**Where:** `hipengine/kernels/hip_gfx1151/nemochonk.hip`
(`nemochonk_gdp_recurrence_prefill_bf16_kernel` and rowsplit variant) and
`hipengine/runtime/nemochonk_device.py` (fuse the conv/copy/decay/gated-norm
sequence around it).

**Details:** keep an exact FP32 scan for `strict`; use chunked WY/UT WMMA on
the production path with the same BF16 activation boundaries as the model
contract; fuse `gdp_in_proj` + decay/beta projection scheduling where possible;
fuse conv1d+SiLU, decay/beta, L2 norm, recurrence, gated RMSNorm to cut kernel
launches and global round-trips. Size the strip so intermediate qkv/beta/g
buffers fit in MALL.

**Expected impact:** GDP is 32 of 40 blocks and currently serial per token; the
faf doc reports 1.62x over its exact scan and Crucible runs it register-resident
with fused glue. This is likely the largest single prefill win after packed
weights.

### P0-5. Overhaul MXFP4 MoE prefill kernels

**Adopt:** faf's specialized XOR-swizzled WMMA tiles + Crucible's packed panel
experts.

**Where:** `hipengine/kernels/hip_gfx1151/nemochonk.hip`
(`nemochonk_sorted_mxfp4_wmma_kernel`, grouped path) and the route/workspace
code in `nemochonk_device.py`.

**Details:**
- Route grouping once for W1/W2, pre-gather x into grouped slots.
- Weight tile decoded once per tile of up to 64/128 rows; select tile shape by
  `rows_per_expert` (`64x64`, `128x64`, `128x128` with BK=32/64).
- XOR-swizzled LDS layout for 0 bank conflicts and 0-ULP parity; software
  pipeline the K loop; 256 threads / 8 waves for large tiles.
- Stage raw MXFP4 codes as BF16 in LDS and apply the group scale to the FP32
  accumulator (plus scale×sum(x) for asymmetric), or use the F16 WMMA path
  with BF16 fallback for out-of-range scales.
- Fuse combine + expert RMSNorm; use the activation LUT for clamped-ReLU²;
  keep a dedup path for 2–16 tokens so repeated experts are read once.
- Keep W1's packed BF16 activation layout as W2's input (Crucible
  `PanelExperts` / `StoreActivated`).

**Expected impact:** MoE prefill is ~36% of hipEngine's 4096-token profile;
tile/bandwidth/occupancy gains of 1.5–2.5x on this stage are plausible.

### P1-1. Packed-weight dense prefill and larger solo chunks

- Use the P0-1 packed formats in WMMA prefill panels (128/256-row tiles,
  double-buffered LDS stages, register fragment decode), and fuse gate/up +
  SwiGLU and output/input transforms like faf's `linear_ht4_wmma_swiglu_kernel`
  and Crucible's `ProjectWide`/`ProjectPair`.
- Raise solo prefill chunk from 2048 to 4096–8192, split unaligned chunks into
  aligned 512-row bulk + tail (Crucible), and keep 512-row chunks with a
  configurable `prefill-yield` when another slot is decoding (faf DRR).
- Expected: fewer full weight passes for 4K prompts, higher expert row density,
  fewer activation/wide-residual launches.

### P1-2. Decode kernel fusion and streaming schedule

- Fuse independent projections sharing an input into one grid (Crucible
  `InputProjections`: GDP QKV/gate + decay/beta + indexer + shortcut down +
  next gate).
- Fuse wide residual read/write with MX input prep (`WideMx`), fuse routed W1 +
  shared W1 (`ProjectExperts`), fuse shared/routed W2 + next wide write
  (`ProjectWide`/`ProjectPair`).
- Eliminate `_copy_rows` q/k/v launches by writing projections into consumer
  layouts; fuse RMSNorm/activation/wide residual glue.
- Add cold streaming hints (`slc dlc`/`kCold`) for one-shot weights, channel
  staggering of weight rows, and optional lookahead prefetch on a second stream
  into the 32 MiB MALL (Crucible measured 1.15–1.21x on a layer-sized chain,
  neutral for ≥4 MiB chunks).
- Merge duplicate expert IDs across rows in batched decode (Crucible
  `ExpertBody` ballot merge; faf dedup) and share one route permutation across
  slots.

### P1-3. Attention/indexer prefill and long-context upgrades

- Adopt faf's Bc=128 register-K WMMA v2 prefill (zero K LDS, direct register K
  with prefetch, streaming index loads, ≤24 KiB LDS, 2 WG/CU) and Crucible's
  panel index scoring (WMMA-emulated exact FP8 dots via balanced base-64
  digits, 16K-key windows sized for MALL, split-K MQA + merge, radix top-k).
- Pack KV + index keys in one row/page layout for locality (Crucible 528 B KV +
  132 B index; 64-token pages).
- Keep hipEngine's checkpoint FP8 semantics; faf's KV8 asymmetric scales are an
  alternative if KV precision needs change, but hipEngine already matches the
  checkpoint's FP8 group-128 format.

### P1-4. Serving/cache and concurrency improvements

- Add a suffix index per slot (shared with P0-3) and a calibrated MTP profile
  cache.
- Consider a RAM hot-snapshot tier + NVMe `O_DIRECT` delta checkpoints like
  faf's prompt cache (hipEngine currently has paged KV + 512-token radix
  entries); at minimum add a persistent disk tier and memory governor.
- Adopt DRR prefill arbitration with `chunk-shared`/`prefill-yield` and
  Crucible's near-done decoder extra steps (≤32 steps or 750 ms).
- Keep the prefix-reuse accounting and COW paged KV; add the prompt-vs-decode
  reduction split / tail recompute boundary (≤512 tokens) for multi-slot
  sessions.

### P2. Smaller/hardening items

- Packed MXFP4 scale planes (base exponent + 2-bit deltas with escape) for ~6%
  less expert traffic and fewer scale loads.
- Lossless Huffman-in-LDS BF16 path for the `strict` head/projections (optional
  memory-traffic win; high implementation cost).
- Exactness/parity test matrix for every new kernel: row counts 1..16/32,
  ragged/unaligned shapes, strict vs packed, AR vs MTP token parity, rollback.
- Keep the `strict` BF16 profile and `CRUCIBLE_EXACT`-style oracle for bisection
  and quality gates; default to packed production only after the quality gate.

## 6. Suggested implementation sequence

1. **P0-1 packer + decode kernel + quality gate** (no prefill changes yet):
   measure AR decode and MTP token parity; expect the first large decode jump.
2. **P0-2 two-stage heads** (draft first, then verify): measure draft-step ms
   and verify-round ms, re-run depth 1/2/3/5 sweeps.
3. **P0-3 MTP policy + suffix lookup + cost gate** (tree after attention
   tree-mask support): measure mixed and code/edit workloads, multi-slot widths.
4. **P0-4 GDP prefill WY/UT WMMA + P0-5 MoE prefill tiles**, then **P1-1
   packed dense prefill + chunk size**: measure prefill at 512/1K/4K/16K/32K.
5. **P1-2 decode fusion + P1-3 attention/indexer**; then **P1-4 serving**.
6. After each stage: same-host A/B on the release harness (AR/MTP, greedy and
   sampled, C=1/2/4/8, 512/1K/4K/16K prefill), gold NLL/retrieval/task battery,
   and stage profiles. Only publish same-host numbers.

## 7. Validation and non-goals

- **Quality gate:** any packed default must pass hipEngine's operator gate
  (kernel vs float64 reference within precision class), gold-text NLL, long
  retrieval and the task battery. Output identity is required only for
  `strict`/exact comparisons; KL/top-1 are diagnostics for packed variants.
- **MTP losslessness:** greedy/sampled token parity, tree paths vs serial
  decode, rollback/replay parity, prefix-reuse parity, and `strict` unchanged.
- **Do not copy blindly:** faf's uncensor preset, Qwen-specific PLE/n-gram
  machinery, or different model families' kernels are out of scope for
  NemoChonk. Crucible's author-reported KLD/top-1 is against its own exact
  path, not hipEngine's BF16 strict; re-measure on hipEngine.
- **Author-reported vs measured:** every external rate in this note is
  author-reported; no same-host cross-engine comparison exists yet. The next
  step after implementation should be a same-host Crucible/faf/hipEngine run
  on the same prompts and context, since both engine packs are now local.

## 8. Source map

- Crucible: `~/crucible-strix-halo/docs/NEMOCHONK_DESIGN.md`,
  `docs/how-it-got-fast.md`, `docs/ARCHITECTURE.md`, `docs/BENCHMARKS.md`,
  `engine/model/nemochonk/{weights.h,decode_forward.h,batch_forward.h,gpu_forward.h,fused_decode.h}`,
  `engine/model/nemochonk/kernels/{g32.h,g64.h,decode.h,prefill.h,tiled.h,panel.h,gdp.h,dsa.h,head_screen.h,huffman.h,huffman_device.h}`,
  `engine/runtime/batch_forward.h`, `engine/serve/batched_serve.h`.
- faf: `~/faf/docs/{WEIGHTS_MISTRAL5_NANO.md,CONFIGURATION.md,BENCHMARKS.md}`,
  `deploy/faf-server.mistral5-nano.conf`, `runtime/mistral5.{cpp,hpp}`,
  `runtime/act_pca.cpp`, `kernels/{linear_ht4.hip,ht4_device.hpp,wmma_gemm.hpp,moe_mxfp4.hip,gdp.hpp,attention_mqa.hip,dsa_indexer.hip,kv8.hip,draft2s.hip,linear_q8.hip}`,
  `serve/{engine.cpp,mtp_calib.cpp,suffix_draft.hpp,memory_plan.cpp}`.
- hipEngine: `~/hipEngine/docs/model-cards/MODEL-NEMOCHONK.md`,
  `~/hipEngine/benchmarks/README.md`, `benchmarks/results/2026-12-20-gfx1151-release/`,
  `benchmarks/EXPERIMENTS.md`, `hipengine/runtime/nemochonk_device.py`,
  `hipengine/kernels/hip_gfx1151/nemochonk.hip`,
  `hipengine/generation/nemochonk.py`, `hipengine/models/nemochonk.py`,
  `hipengine/kernels/hip_gfx1100/quant/w8a16_linear.{hip,py}`.
