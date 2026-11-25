# Roadmap: from fixed-rate simulator to a hardware recommendation engine

The working execution plan is [PLAN.md](PLAN.md). This document is the original
product brief and long-term direction.

## Goals

Answer the questions: “Given what I already own, where I can shop, the engines I can actually run, and my target workload/quality, what is the least expensive path to acceptable prefill/decode speed?” and “Where are the hardware architecture and VRAM capacity crossovers?” The existing app is a usable seed, not yet a predictive optimizer.

## 1. Normalize source data (next milestone)

Split seed catalog into versioned entities: `models`, `quant_packs`, `engines`, `engine_versions`, `gpu_skus`, `cpu_skus`, `motherboards`, `memory_kits`, `systems`, `observations`, `offers`, `sources`. Use stable IDs, JSON Schema validation, explicit decimal GB vs GiB, and uncertainty fields. Archive exact benchmark command/settings, source URL + retrieval date, test context, output length, workload type, batch size/concurrency, cache warmness/hit, tail skipping, speculative acceptance, quantization and quality tests. Store PP and TG as independent nullable observations. Distinguish measurement, user measurement, interpolation, extrapolation and unsupported.

Prefer immutable raw observations and reproducible derived estimates. Implement provenance and source hashes; change derived model versions without overwriting measured numbers. Define a quality tier or pass/fail evaluation per pack; do not mix different quality tiers automatically.

## 2. Hardware inventory and offers

Represent user inventory as individual physical assets with count, condition, location and opportunity cost. Build BOMs from owned components plus purchasable offers; never count the same owned device twice within one configuration. Model motherboard electrical lane topology, CPU PCIe generation, bifurcation, NUMA, firmware/ReBAR, case clearance, PSU/connectors, cooling, memory channel population and max DIMM speed. Distinguish VRAM per GPU from aggregate and P2P connectivity. Offer entities need region/currency, seller, condition, price, taxes, shipping, stock quantity, timestamp, source link and expiry. Distinguish actual sold prices from asking prices and unknown availability. Start with manual CSV/JSON import; later add official retailer/marketplace APIs, respecting provider access terms and rate limits. Keep FX and tax assumptions explicit; preserve offers in original currency.

## 3. Workload and calibrated performance

Add exact matching observations, interpolation within the same engine/model/quant/host configuration and benchmark protocol, and explicit extrapolation uncertainty. Context-sensitive rates must consider total resident context, not just uncached input. Prefix restoration overhead, cache hit versus expert-cache hit, prefill chunking, output spec acceptance, batching and multi-user queueing matter. Use a calibrated roofline/hybrid model with measurable features, not advertised TFLOPS alone:

- GPU dense/resident work: bytes, effective memory bandwidth, quantized kernel compute rate.
- CPU expert work: effective memory bandwidth and instruction/kernel throughput, NUMA placement.
- Streaming: actual routed bytes × misses / sustained PCIe bandwidth, with overlap and synchronization.
- Capacity: usable VRAM = installed minus runtime, context, dense weights and workspace; resident expert coverage depends on measured routing skew.

Fit to controlled sweeps. Do not infer throughput from raw specs when evidence is absent. Hold out GPU generations and hosts to measure prediction error. Report ranges, calibration status and nearest observations. Add separate performance and quality/approximation filters.

## 4. Optimizer / recommendation UI

Generate feasible candidates from inventory and market offers. Filter for available engine/driver support, quant memory requirements, lane layout and power. Optimize Pareto front for incremental cash, TCO, latency, TTFT, throughput, power, noise/space and quality. Surface marginal value of replacing a single bottleneck rather than always recommending an entire new system. Add break-even price/latency charts, region switching, context/workload presets, cold and warm metrics, scenario comparisons, and budget/currency controls. Distinguish absolute performance from acquisition value and opportunity cost. Mark fully owned systems as zero-cost without dividing by zero.

## 5. Continuous updates and validation

Implement scheduled, opt-in engine release/source/offer refresh with change detection, reviewable diffs, and provenance; never overwrite curated evidence with an unreviewed scraped claim. Add user benchmark import, a reproducible bench runner and a source review queue. Store timestamps, package/git versions and raw logs. A benchmark test suite should sweep 4K/32K/128K, prose/code, matched quant and tail skipping disabled; instrument GPU/CPU/PCIe throughput, power and cache hit. Separate cache warming from model cold load. Verify exact model variants and validate quality.

## Engineering direction

The current project intentionally uses plain HTML/JS and JSON with zero dependencies to preserve easy local use. The pure core is independently testable. A reasonable next iteration is TypeScript + JSON Schema, SQLite/DuckDB for observations/offers, a static web frontend (or Svelte/React if justified), and a local-first data import pipeline. Keep the browser able to use snapshots offline, and a CLI able to reproduce every recommendation. No framework/DB or network integration is chosen irrevocably here.
