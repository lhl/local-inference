# Flash-Next cospa

An offline, dependency-free starter project for comparing the cost and performance of inference hardware running Qwen3.8-Flash-Next. The seed dataset is reconstructed from a research conversation on November 25, 2026, not a live pricing feed.

## Run

Open `index.html` directly in a browser. It embeds all source data and JavaScript; no server, network, npm install, credentials or cloud API is required.

For cross-model memory sizing, see the [KV cache efficiency reference](../docs/KV-CACHE-EFFICIENCY.md). The calculator does not model KV capacity.

For development (Node 18+):

```sh
npm test
npm run validate
npm run build
# optional localhost development server
npm run serve
# http://localhost:8000
npm run compare -- --context 131072 --output 8192 --cache 80 --budget 2500 --json
```

`npm run build` regenerates `index.html` from the template, CSS, JS, and `data/catalog.json`.

## Features

- Both original conversation simulators: request latency / performance per dollar, and same-host GPU break-even prices.
- Original ten-build simulator plus the full 22-build candidate list, 31 benchmark observations, 20 GPU reference entries, 36 source links.
- Restore the original default workload (32K input, 1,024 output, 0% prompt cache), or the user's last observed settings (128K input, 8,192 output, 80% cache).
- Edit total purchase price, owned-component value, shipping/tax/upgrade cost, estimated wall power, prefill/decode rates, uncertainty ranges and availability; add custom builds.
- Full replacement or incremental cash cost, an optional electricity allowance, budget filters, chosen baseline, rate scenarios, and sortable results.
- Scenario persistence in browser local storage when permitted, explicit JSON scenario import/export, CSV results export.
- Raw reported observations separate from estimates; links and qualifications appear in the UI.
- PCIe theoretical payload calculator; the same-host NVIDIA crossover uses the archived measured rates.

## Repository layout

```
index.html                  Generated standalone app
src/core.js                 Pure math and catalog validation
src/app.js                  Browser state, editing, visualization
src/index.template.html     UI template
src/style.css               UI styles
data/catalog.json            Seed observations, estimates, GPU specs, links
data/archive/                Verbatim share export (transcript, messages, raw payload)
 tools/build.cjs            Standalone HTML build
 tools/compare.cjs          Headless CLI comparison
 tools/validate.cjs         Catalog validation
tests/core.test.cjs         Node built-in test runner
docs/RESEARCH.md            Reconstructed research archive and key tables
docs/PLAN.md                Execution plan: data model, methodology, phases
docs/ROADMAP.md             Original product brief and long-term direction
docs/CONVERSATION.md        Reconstructed conversation outline, source link
AGENTS.md                   Instructions for coding agents
```

## Math and semantics

For context `N`, cached fraction `c`, output `O`, prefill rate `P`, decode rate `D`:

```
uncached = N * (1-c)
request_seconds = uncached/P + O/D
requests_per_hour = 3600 / request_seconds
requests_per_hour_per_$1000 = 3600000 / (request_seconds * effective_cost)
relative_value = candidate_value / baseline_value
```

Effective cost is either total replacement cost plus extras or incremental cash (total replacement cost minus value of already-owned components plus extras), plus the optional energy allowance. Budget applies to incremental cash, not TCO. An entirely owned system with zero additional expenditure has no finite cost-efficiency quotient; it is not silently assigned an infinite score. Opportunity cost and resale value are not modeled.

```
energy_cost = watts / 1000 * hours_per_day * 365 * years * $/kWh
```

For equal system-level throughput per dollar comparing GPU A to B with fixed host cost H:

```
GPU_B_break_even = (H + GPU_A_price) * (rate_B/rate_A) - H
request_based_break_even = (H + GPU_A_price) * (time_A/time_B) - H
```

Low/high rates are scenario endpoints, not confidence intervals. The UI preserves the fixed-rate behavior of the original simulators. The benchmark table contains context-specific measurements, but those are NOT automatically interpolated into the current predictions. The original comparative numbers mixed quants, engine releases, workloads and speculation; do not mistake this for a controlled benchmark leaderboard.

## Adding/updating data

1. Add a stable source ID and URL to `sources` in `data/catalog.json`.
2. Append an observation with explicit host, GPU, engine/version, quantization, context, workload, rate fields, and notes. Use null for missing numeric data. Never invent a paired measurement for an observation reporting only one metric.
3. Edit a `build` independently of the observation. Include source IDs, evidence type and notes describing any extrapolation.
4. Run `npm run validate`, `npm test`, `npm run build`.

Prices in the seed dataset are historical approximate asking prices/estimates; availability is a user input, not an automated stock check. A build's aggregate VRAM is not universally usable as one allocation. No automatic BOM generation, compatibility solver, listing scraper or quality calibration is implemented yet. See `docs/ROADMAP.md` for the next iteration.

## Conversation archive

The user provided https://chatgpt.com/share/6b06f534-b464-83e8-b0eb-5c3350543951. The share page is client-rendered, so it was decoded from the page payload with `tools/chatgpt_share_export.py` in the parent directory. Verbatim artifacts live in [`data/archive/`](data/archive/README.md): a Markdown transcript, a structured message JSON, and the raw conversation payload. `docs/CONVERSATION.md` is a condensed outline and `docs/RESEARCH.md` a curated digest; neither is a substitute for the archive. Do not add unrelated account exports, credentials, personal information or raw scraped data containing secrets.
