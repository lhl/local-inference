---
status: current
owns: Local coding-model shortlist, provisional recommendations, and comparable evidence for agentic coding.
---
# Local coding models

**Reviewed: 2026-11-29.** This is a living shortlist of open-weight models for
local coding and agent workflows, not a universal leaderboard. The tiers below
record our current working judgment, not a ranking established by a common
local benchmark. Choose for the available memory, usable context, runtime and
task—not parameter count alone. No models have been independently benchmarked
for this guide.

## Starting points

1. **If extraordinary hardware is available:** Kimi K3.1 Pro is the frontier
   candidate, but its 2.8T parameters make local deployment impractical for most
   people. DeepSeek-V4.1-Flash-1017 is our preferred large local candidate at
   roughly a 320 GB memory budget using an appropriate quantized/offloaded
   configuration. That budget is a planning target, not a verified fit for the
   original checkpoint; weights, KV cache, lookup tables and runtime placement
   must all be accounted for.
2. **Large but more accessible:** GLM-5.3-Flash is a strong option. Hy4 flash
   and Qwen3.8-Flash-Next are the next candidates; Ling-3.2-air is competitive,
   but not established as better than either. These placements are provisional.
3. **Smaller local systems:** Qwen3.8-27B and Inkling 2 Mini are the next
   starting points. Inkling is especially interesting on 8–16 GB GPUs with a
   suitable quantization and engine; this is not a promise that every context
   or configuration fits in VRAM. For smaller budgets, test K2-Horizon-7B,
   Ling-3.0-tiny, Spark-X2.6-4B and Nemotron Bolt E4B. LFM3's text and omni
   models are edge candidates, particularly when their size or modalities
   matter; their placement for coding needs testing.
4. **Test next:** MiroThinker-2.0 preview is a 35B-A3B agentic candidate with
   promising author-reported results. Its placement relative to the above is
   not yet established.

## Model inventory

Dates are **Hugging Face repository creation dates**, not necessarily public
release dates or dates when final weights were published, except Inkling's
explicitly labelled release date. Links go to the source model cards; each
creation date can be checked at `https://huggingface.co/api/models/<model-id>`.
`A` means active parameters per token; MoE total parameters still matter for
weight storage. Artifact sizes below do not include runtime or context memory.

| Candidate | Date (2026) | Model and context | Local deployment notes |
| --- | --- | --- | --- |
| [Kimi K3.1 Pro](https://huggingface.co/moonshotai/Kimi-K3.1-Pro) | Nov 2 (repo) | 2.8T-A104B MoE; 1M; text/image | MXFP4 weights; exceptional memory requirements; custom license. |
| [DeepSeek-V4.1-Flash-1017](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017) | Oct 17 (repo) | Update to V4.1 Flash; 1M; text/image | 320 GB is a quantized/offloaded planning target, not original-weight size. The earlier [V4.1 Flash card](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash) describes a 552B backbone plus 196B lookup memory. Do not substitute the earlier checkpoint's results for 1017. |
| [GLM-5.3-Flash](https://huggingface.co/zai-org/GLM-5.3-Flash) | Aug 25 (repo) | 320B-A18B MoE; multimodal | Large-memory option; compare quant and harness before ranking. |
| [Hy4 flash](https://huggingface.co/tencent/Hy4-flash) | Nov 17 (repo) | 220B total including 64B Engram, about 12B active; 1M; text/image | Lookup storage and model weights both matter; custom license. |
| [Qwen3.8-Flash-Next](https://huggingface.co/Qwen/Qwen3.8-Flash-Next) | Aug 24 (repo) | 125B-A6B plus 51B n-gram and 4B MTP; 262K native, extendable | Offload can reduce GPU requirements; check exact weight and n-gram placement. Gated/custom license. |
| [Ling-3.2-air](https://huggingface.co/inclusionAI/Ling-3.2-air) | Nov 23 (repo) | 124B-A5.5B hybrid MoE; 256K | Competitive candidate, relative coding rank unverified. |
| [Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B) | Aug 5 (repo) | 27B dense; multimodal | Quantized deployments can target smaller GPUs; context and runtime overhead still matter. |
| [Inkling 2 Mini](https://huggingface.co/thinkingmachines/Inkling-2-Mini) | Nov 20 (release) | 26B-A3.5B looped MoE; text/image | Original mixed-precision checkpoint ~20 GB; provider recommends 32 GB VRAM. Smaller cards need different quantization or offload. Looping raises effective compute. |
| [K2-Horizon-7B](https://huggingface.co/IFM/K2-Horizon-7B) | Sep 1 (repo) | 7B-class dense; 512K native | Strong claimed coding results; card calls it 7B-core while HF reports 9B tensors. Long context and large reasoning budgets cost memory. |
| [Ling-3.0-tiny](https://huggingface.co/inclusionAI/Ling-3.0-tiny) | Aug 10 (repo) | 7.9B-A1.3B hybrid MoE; 256K with YaRN | BF16, FP8 and INT4; provider reports tests on DGX Spark and Apple silicon. |
| [Spark-X2.6-4B](https://huggingface.co/XHToken/Spark-X2.6-4B) | Oct 19 (repo) | 4B-class text model; configurable reasoning | On-device candidate; benchmark chart is graphical, so coding scores need extraction and verification. |
| [Nemotron 3.5 Bolt E4B 4GB](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-4GB) | Oct 5 (repo) | 8B total, 4B effective; input/output up to 64K each | 4GB checkpoint targets constrained deployment; inspect NVIDIA license and actual runtime memory. |
| [LFM3-Omni-2B](https://huggingface.co/LiquidAI/LFM3-Omni-2B) | Oct 21 (repo) | 2.17B; 32K; text, image, video, audio in; text/speech out | Non-reasoning multimodal model; value for coding agents is unverified. LFM Open License. |
| [LFM3-1.7B](https://huggingface.co/LiquidAI/LFM3-1.7B) | Oct 23 (repo) | 1.7B-class text model | Small edge candidate; coding-agent ranking unverified. LFM Open License. |
| [MiroThinker-2.0 preview](https://huggingface.co/miromind-ai/MiroThinker-2.0-preview) | Nov 24 (repo) | 35B-A3B MoE; 262K; text/image | Qwen3.6-35B-A3B fine-tune. Provider lists 70.2 GB BF16 and 24.2 GB NVFP4 artifacts, plus GGUF variants. **Watchlist, not yet ranked.** |

## Coding and agentic evidence

The following are **author-reported percentages**, not local measurements. A
row shares a source and benchmark, but different models may still use different
harnesses or sampling; see the conditions. Rows cannot be combined into a
single ranking. In particular, SWE-bench Pro and Verified, and Terminal-Bench
2.1 and 4.0, are different tests. A dash elsewhere in the inventory means a
comparable result has not yet been recorded, not a score of zero.

| Comparison | Benchmark | Scores (%) | Conditions and source |
| --- | --- | --- | --- |
| Kimi K3.1 Pro / DeepSeek V4.1 Flash-1017 | Terminal-Bench 4.0 | 65.7 / 42.3 | [Moonshot card](https://huggingface.co/moonshotai/Kimi-K3.1-Pro): Kimi uses Claude Code at max effort; DeepSeek value is taken from its release. Not a controlled same-run comparison. |
| DeepSeek 1017 / earlier V4.1 Flash | Terminal-Bench 4.0; DeepSWE v1.1 | 42.3 / 31.2; 77.0 / 74.2 | [DeepSeek card](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017): Claude Code for Terminal-Bench, Mini-SWE-V2 for DeepSWE. Distinguish the model versions. |
| Qwen3.8 Flash-Next / Qwen3.8 27B | DeepSWE v1.1; SWE-bench Pro | 58.7 / 42.2; 62.5 / 61.7 | [Qwen card](https://huggingface.co/Qwen/Qwen3.8-Flash-Next): DeepSWE takes the best of two harnesses; Pro uses Claude Code and a corrected task set, 256K context. Not comparable to other Pro rows here. |
| MiroThinker preview / its Qwen3.6-35B-A3B base | Terminal-Bench 2.1; SWE-bench Verified | 67.2 / 45.5; 74.6 / 71.6 | [MiroMind card](https://huggingface.co/miromind-ai/MiroThinker-2.0-preview): Raven-Code; Terminal avg@5 for Miro, avg@3 for base; Verified avg@3. Provider-built harness and evaluation. |
| K2-Horizon-7B | Terminal-Bench 2.1; SWE-bench Verified | 44.6; 72.4 | [IFM card](https://huggingface.co/IFM/K2-Horizon-7B): Terminus-2, 3 repeats for Terminal; mini-swe-agent for Verified; 256K context. Not comparable to MiroMind's harness. |

Scores for GLM, Hy4, Ling, Inkling, Spark, Nemotron and LFM are intentionally
not filled from unrelated benchmarks or unverified graphics. Missing a score is
a research task, not a negative result. Provider tables are useful leads, but
may use selected models, proprietary scaffolds, different quantization, or
longer budgets than a local setup. Report quality and performance together;
fast token generation alone does not establish task completion.

## How to keep this current

- Review when a relevant model or checkpoint, benchmark version, engine, or
  quantization is released, and periodically revisit the shortlist. Change the
  review date only after rechecking the entries affected; this file does not
  update itself and no automatic monitoring is configured.
- Retain old checkpoint names in comparisons; record the actual model revision,
  quantization, runtime, context, harness, reasoning budget, benchmark version,
  scoring, date and source. Distinguish provider results from independent or
  local runs. Never compare unlike benchmark versions as if they were equal.
- Prioritize a common local agent suite: same tasks and tests, agent harness,
  tool permissions, token/time limits and context across candidates; record
  success, failures, retries, wall time, memory and quality-impacting quant.
  Run untrusted model-generated commands in a sandbox.
- Check weight footprint, KV and scratch memory, offload, license, model and
  engine support on the target machine. The [KV comparison](KV-CACHE-EFFICIENCY.md)
  covers context memory; [external engines](EXTERNAL-ENGINES.md) tracks runtime
  options, including ink4060ti. Neither implies an automatic hardware fit.
