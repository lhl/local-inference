---
status: current
owns: Local coding-model shortlist, provisional recommendations, and comparable evidence for agentic coding.
---
# Local coding models

**Reviewed: 2026-12-19.** This is a living shortlist of open-weight models for
local coding and agent workflows, not a universal leaderboard. The tiers below
record our current working judgment, not a ranking established by a common
local benchmark. Choose for the available memory, usable context, runtime and
task—not parameter count alone. No models have been independently benchmarked
for this guide.

## Top picks by memory/weight class

Our default local coding picks, grouped by approximate memory class. These are
working deployment budgets, not verified minimums: check the exact
quantization, KV cache, lookup/offload tables and runtime overhead for the
machine.

| Memory class | Top pick | Notes |
| --- | --- | --- |
| 320 GB+ | [DeepSeek-V4.1-Flash-1214](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214) | Large quantized/offloaded target; see the planning caveat below. |
| 128 GB | [Mistral 5 Nano (NemoChonk) Preview](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview) | 95.2B-A6.7B; preview; provider targets one H100/H200. See [NemoChonk review](NEMOCHONK-REVIEW.md) for current Strix Halo and DGX Spark runtimes. |
| 24 GB | [Qwen4-35B-A3B Unbound v1.4](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound) | nokeepai tune of Qwen4-35B-A3B; offload the n-gram/embedding table when needed. |
| 16 GB | [Inkling 2 Mini](https://huggingface.co/thinkingmachines/Inkling-2-Mini) | Needs a suitable quantization/engine below its 32 GB VRAM recommendation. |

## Starting points

1. **If extraordinary hardware is available:** Kimi K3.1 Pro is the frontier
   candidate, but its 2.8T parameters make local deployment impractical for most
   people. DeepSeek-V4.1-Flash-1214 replaces 1017 as our preferred large local
   candidate at roughly a 320 GB memory budget using an appropriate
   quantized/offloaded configuration. That budget is a planning target, not a
   verified fit for the original checkpoint; weights, KV cache, lookup tables
   and runtime placement must all be accounted for. The 1214 update is better
   than 1017 on the provider's published coding and agentic comparisons.
2. **High-capability, smaller weights:** Mistral 5 Nano (NemoChonk) Preview is
   our working pick ahead of GLM-5.3-Flash on capability per size: 95.2B total
   and 6.7B active versus 320B total and 18B active. Published same-harness
   Artificial Analysis coding numbers still put GLM ahead on the absolute
   composite score (36.8 vs 31.1) and Terminal-Bench 4.1, while Nano leads
   FrontierCode 2.0; treat "leaps ahead" as a size-efficiency judgment until
   the local suite confirms it. GLM-5.3-Flash remains a strong
   absolute-capability option. Hy4 flash and Qwen3.8-Flash-Next are the next
   candidates; Ling-3.2-air is competitive, but not established as better than
   either. These placements are provisional.
3. **Smaller local systems:** Qwen4-35B-A3B is close to Qwen3.8-Flash-Next on
   several coding evaluations at much smaller weight; our current local pick is
   the nokeepai Unbound v1.4 tune, which benches about as well, uses less
   thinking and behaves well in use. On Basalt with NVFP4 and DFlash 2,
   third-party measurements on one RTX PRO 6000 report about 40K tok/s prefill
   and 600 tok/s single-stream decode (measured on the Qwen4 pack; Unbound v1.4
   has its own Basalt packs). Qwen3.8-27B and Inkling 2 Mini are the next
   starting points. Inkling is especially interesting on 8–16 GB GPUs with a
   suitable quantization and engine; this is not a promise that every context
   or configuration fits in VRAM. For smaller budgets, test K2-Horizon-7B,
   Ling-3.0-tiny, Spark-X2.6-4B and Nemotron Bolt E4B. LFM3's text and omni
   models are edge candidates, particularly when their size or modalities
   matter; their placement for coding needs testing.
4. **Test next:** Muse Glimmer 1.5 30B is a newly released 29.6B dense
   multimodal candidate with Apache-2.0 weights, 1M+ context, QAD INT4/NVFP4
   and GGUF releases, and strong author-reported coding and agentic results
   (34 on AA Intelligence Index v5.0.2, 74.1 DeepSWE v1.1, 34.9 on
   Terminal-Bench 4.1). Native upstream support is still landing (llama.cpp
   vision/video support merged; SWA KV-cache, vLLM and SGLang PRs open), so
   verify engine support, quantization fit and local behavior before ranking
   it. MiroThinker-2.0 preview remains a 35B-A3B agentic candidate with
   promising author-reported results; its placement relative to the above is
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
| [DeepSeek-V4.1-Flash-1214](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214) | Dec 12 (repo; news Dec 14) | V4.1 Flash update; HF reports 763B params; 1M; text/image | MIT. 320 GB is our quantized/offloaded planning target, not original-weight size; replaces 1017, so 1017 results do not apply. |
| [Mistral 5 Nano (NemoChonk) Preview](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview) | Dec 17 (release; repo Dec 16) | 95.2B-A6.7B MoE; 1M; text/image; MXFP4 | Preview. Provider targets one H100/H200 (FP8). Mistral 5 Ecosystem Open-Weight License (modified MIT; MaaS or >$1B revenue needs agreement). |
| [GLM-5.3-Flash](https://huggingface.co/zai-org/GLM-5.3-Flash) | Aug 25 (repo) | 320B-A18B MoE; multimodal | Large-memory option; compare quant and harness before ranking. |
| [Hy4 flash](https://huggingface.co/tencent/Hy4-flash) | Nov 17 (repo) | 220B total including 64B Engram, about 12B active; 1M; text/image | Lookup storage and model weights both matter; custom license. |
| [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) | Dec 3 (repo; Dec 4 release) | 35B-A3B MoE plus 20B n-gram and 2B MTP; 1M native; text/image | Apache-2.0. Current local pick is [nokeepai Unbound v1.4](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound) (uncensored tune; BF16, GGUF, NVFP4 and Basalt packs; add moderation and tool approvals). |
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
| [Muse Glimmer 1.5 30B](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B) | Dec 10 (repo; weights Dec 18) | 29.6B dense incl. ~1.8B vision encoder; 1M+; text/image/video in, text out | Apache-2.0 plus Usage Policy. QAD INT4 (16.0 GB) and NVFP4 (17.4 GB) weights with 1.8–1.9 GB DFlash-2 drafters; GGUF Q4_K 15.7 GB plus 1.7 GB mmproj and 1.9 GB drafter; BF16 59.6 GB (+5.5 GB drafter). Upstream engine support still landing; `muse-inference` reference runtime. **Watchlist, not yet ranked.** |
| [MiroThinker-2.0 preview](https://huggingface.co/miromind-ai/MiroThinker-2.0-preview) | Nov 24 (repo) | 35B-A3B MoE; 262K; text/image | Qwen3.6-35B-A3B fine-tune. Provider lists 70.2 GB BF16 and 24.2 GB NVFP4 artifacts, plus GGUF variants. **Watchlist, not yet ranked.** |

## Coding and agentic evidence

The following are **published results**, not local measurements; they are
author-reported unless marked third-party. A row shares a source and benchmark,
but different models may still use different harnesses or sampling; see the
conditions. Rows cannot be combined into a single ranking. In particular,
SWE-bench Pro and Verified, and Terminal-Bench 2.1, 4.0 and 4.1, are different
tests. A dash elsewhere in the inventory means a comparable result has not yet
been recorded, not a score of zero.

| Comparison | Benchmark | Result | Conditions and source |
| --- | --- | --- | --- |
| Kimi K3.1 Pro / DeepSeek 1214 | Terminal-Bench 4.1 | 68.2 / 61.1 | [DeepSeek 1214 card](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214): DeepSeek uses Claude Code; Kimi value is from the card's comparison table, not a controlled same-run comparison. |
| DeepSeek 1214 / DeepSeek 1017 | Terminal-Bench 4.1; Terminal-Bench Science 0.1; SWE-sweep | 61.1 / 39.2; 46.5 / 11.3; 13.1 / 4.9 | [DeepSeek 1214 card](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214): Claude Code harness; author-reported. Confirms the replacement; not comparable to Terminal-Bench 4.0 rows. |
| Mistral 5 Nano / GLM-5.3-Flash | AA Coding Agent Index v2.1; Terminal-Bench 4.1; FrontierCode 2.0 | 31.1 / 36.8; 25.8 / 34.3; 19.2 / 18.8 | [Mistral 5 Nano card](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview): Artificial Analysis scores in the same Mistral Vibe harness; Nano is 95.2B-A6.7B vs GLM 320B-A18B. GLM leads the composite and Terminal-Bench; Nano leads FrontierCode. "Leap ahead" is a size-efficiency judgment. |
| Mistral 5 Nano / Qwen3.8 Flash-Next / Qwen4 35B | AA Intelligence Index v5.0.2 | 35.7 / 28.2 / 24.7 | [Mistral 5 Nano card](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview): composite index, not coding-only; the same card lists Qwen4 and Qwen3.8 Flash-Next. |
| Muse Glimmer 1.5 / Glimmer 1.0 / Inkling 2 Mini / Qwen3.8-27B / Qwen4-35B-A3B | AA Intelligence Index v5.0.2; AA output tokens/task | 34 / 6 / 20 / 20 / 25; 66.2K / 26.1K / 151.8K / 110.0K / 205.1K | [Muse Glimmer 1.5 card](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B): composite index, not coding-only; Glimmer 1.5 and comparison models at xhigh, Glimmer 1.0 at high. Author-reported; Qwen4 is 25 here vs 24.7 on the Mistral card, so the two cards are not a controlled same-run comparison. |
| Muse Glimmer 1.5 / Glimmer 1.0 / Inkling 2 Mini / Qwen3.8-27B / Qwen4-35B-A3B | DeepSWE v1.1; FrontierCode-AA 2.0; Terminal-Bench 4.1 (AA) | 74.1 / 4.4 / 48.2 / 49.1 / 63.0; 26.2 / 1.3 / 15.1 / 14.9 / 16.1; 34.9 / 0.5 / 5.6 / 5.6 / 21.2 | [Muse Glimmer 1.5 card](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B): DeepSWE uses mini_swe_agent_v2; author-reported. Glimmer 1.5 and comparison models at xhigh, Glimmer 1.0 at high; Terminal-Bench 4.1 and FrontierCode scores cited from Artificial Analysis. |
| Muse Glimmer 1.5 | Terminal-Bench-Science 0.1; AutomationBench; OSWorld v2.1; Siren AgentDojo attack / benign pass@5 | 18.1; 65.0; 32.1; 1.3 / 95.9 | [Muse Glimmer 1.5 card](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B): author-reported, xhigh; attack pass@5 lower is better; Terminal-Bench-Science 0.1 is a different test from Terminal-Bench 4.1. |
| Qwen4-35B-A3B / Qwen3.8 Flash-Next | DeepSWE v1.1; Terminal-Bench 4.1; NL2Repo; FrontierCode-AA 2.0 | 61.8 / 58.7; 21.2 / 24.2; 51.7 / 48.1; 16.1 / 27.1 | [Qwen4 card](https://huggingface.co/Qwen/Qwen4-35B-A3B): chart lists both models; Terminal-Bench 4.1 and FrontierCode 2.0 scores are cited from Artificial Analysis. Mixed: Qwen4 leads DeepSWE/NL2Repo and trails Terminal-Bench/FrontierCode. Qwen4 is 35B-A3B plus 20B n-gram + 2B MTP vs 125B-A6B plus 51B n-gram + 4B MTP. |
| Qwen4 Unbound v1.4 / stock Qwen4 | HumanEval; BFCL; Tool-Eval-Bench; MMLU | 94.5 / 95.7; 94.0 / 88.0; 91.7 / 94.5; 81.3 / 72.0 | [nokeepai benchmark report](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound/blob/v1.4/docs/BENCHMARKS.md): BF16 matched tests; provider calls HumanEval/GPQA gaps compatible with sampling variation; BFCL +6, MMLU higher on the 300-question sample, Tool-Eval-Bench slightly lower. Third-party [Basalt retest](https://github.com/TheFaithy/qwen4-unbound-retest) on RTX 5070 Ti reproduced BFCL 91% vs 87% and lower language drift; MMLU parity at 512 tokens. |
| Qwen4 Unbound v1.4 / v1.3 | Tool-Eval-Bench; LiveCodeBench low; LiveCodeBench high (3 seeds); mean completion tokens | 91.7 / 87.0; 73/150 / 64/150; 485/900 / 492/900; 7,482 / 8,556 | [nokeepai changelog](https://huggingface.co/nokeepai/Qwen4-35B-A3B-Unbound/blob/v1.4/docs/CHANGELOG.md) and benchmark report: v1.4 improves tool use and low-effort coding; high-effort accuracy is similar (53.9% vs 54.7%) with about 13% fewer completion tokens. This is the source of the shorter-thinking claim; it compares 1.4 with 1.3, not with stock Qwen4. |
| Qwen4-35B-A3B on Basalt, one RTX PRO 6000 | Prefill / c=1 decode | ~39.2K tok/s / 568.4 tok/s | Third-party [SynAI measurement](https://www.synai.ai/blog/qwen4-basalt-one-gpu/): Basalt 0.7.0 mixed NVFP4 pack plus DFlash 2; 99,975-token prompt, 7.874 s to first token. Basalt's [Qwen4 pack repo](https://github.com/aktor-lab/Qwen4-Basalt-NVFP4) reports 618.8 tok/s c=1 prose decode. Measured on the Qwen4 pack, not separately on Unbound v1.4; Unbound v1.4 has its own Basalt packs. |
| Qwen3.8 Flash-Next / Qwen3.8 27B | DeepSWE v1.1; SWE-bench Pro | 58.7 / 42.2; 62.5 / 61.7 | [Qwen card](https://huggingface.co/Qwen/Qwen3.8-Flash-Next): DeepSWE takes the best of two harnesses; Pro uses Claude Code and a corrected task set, 256K context. Not comparable to other Pro rows here. |
| MiroThinker preview / its Qwen3.6-35B-A3B base | Terminal-Bench 2.1; SWE-bench Verified | 67.2 / 45.5; 74.6 / 71.6 | [MiroMind card](https://huggingface.co/miromind-ai/MiroThinker-2.0-preview): Raven-Code; Terminal avg@5 for Miro, avg@3 for base; Verified avg@3. Provider-built harness and evaluation. |
| K2-Horizon-7B | Terminal-Bench 2.1; SWE-bench Verified | 44.6; 72.4 | [IFM card](https://huggingface.co/IFM/K2-Horizon-7B): Terminus-2, 3 repeats for Terminal; mini-swe-agent for Verified; 256K context. Not comparable to MiroMind's harness. |

Scores for Hy4, Ling, Inkling, Spark, Nemotron and LFM are intentionally not
filled from unrelated benchmarks or unverified graphics. Missing a score is a
research task, not a negative result. Provider tables are useful leads, but
may use selected models, proprietary scaffolds, different quantization, or
longer budgets than a local setup. Report quality and performance together;
fast token generation alone does not establish task completion.

## How to keep this current

- Review when a relevant model, tune, checkpoint, benchmark version, engine, or
  quantization is released, and periodically revisit the shortlist. Change the
  review date only after rechecking the entries affected; this file does not
  update itself and no automatic monitoring is configured.
- Retain old checkpoint names in comparisons; record the actual model revision,
  tune (for example Unbound v1.4), quantization, runtime/engine, context,
  harness, reasoning budget, benchmark version, scoring, date and source.
  Distinguish provider results from independent or local runs. Never compare
  unlike benchmark versions as if they were equal.
- Prioritize a common local agent suite: same tasks and tests, agent harness,
  tool permissions, token/time limits and context across candidates; record
  success, failures, retries, wall time, memory and quality-impacting quant.
  Run untrusted model-generated commands in a sandbox.
- Check weight footprint, KV and scratch memory, offload, license, model and
  engine support on the target machine. The [KV comparison](KV-CACHE-EFFICIENCY.md)
  covers context memory; [external engines](EXTERNAL-ENGINES.md) tracks runtime
  options, including ink4060ti. Neither implies an automatic hardware fit.
