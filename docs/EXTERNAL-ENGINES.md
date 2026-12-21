---
status: current
owns: The external inference-engine landscape, split into AMD-focused, NVIDIA-focused, Apple-silicon, and cross-platform engines — repositories, target hardware, distribution model, license, and the strengths that make each one worth knowing about.
---
# External inference engines

A reference list of other local inference engines: what each project is, what
hardware it targets, how you get it, and what it is genuinely good at. It is a
landscape page, not a scoreboard. Listing an engine here says nothing about its
relationship to hipEngine — a few are comparison targets, and most are simply
worth knowing about. For the model shortlist and coding-evaluation evidence,
see [Local coding models](LOCAL-CODING-MODELS.md).

Entries are grouped by what they are built for. **AMD-focused** engines target
RDNA hardware — usually one specific APU or GPU — and tune for it.
**NVIDIA-focused** engines target consumer and prosumer GPUs.
**Apple-silicon** engines target unified-memory Macs, where the device-specific
choices are a fixed memory budget and a Metal-only kernel path.
**Cross-platform** engines target many vendors and treat any single device as
one configuration among many. The first three groups are where device-specific
technique is being worked out; this group is what that technique has to beat on
the same device.

Grouping follows the hardware an engine is tuned for, not every vendor it can
build for. Several entries in the first two groups also compile for other
backends, and where that changes how a result should be read, the entry says
so.

Every throughput number a project publishes about itself is author-reported.
Treat those tables as leads, not evidence, until the run is reproduced on this
host under [CROSS-ENGINE-PROTOCOL.md](../CROSS-ENGINE-PROTOCOL.md). The
confound checklist that has caught every inflated external row reviewed so far
lives in
[QWEN4EXP-EXTERNAL-FORKS-REVIEW.md](../archive/QWEN4EXP-EXTERNAL-FORKS-REVIEW.md#reading-any-external-throughput-row-protocol-confounds).

## At a glance

| Engine | Repository | Hardware | Model format | How you get it | License | Best at |
| --- | --- | --- | --- | --- | --- | --- |
| strix-llama.cpp | [halo-box/strix-llama.cpp](https://github.com/halo-box/strix-llama.cpp) | Strix Halo only (`gfx1151`) | GGUF | Source build | MIT | Deepest public llama.cpp tuning for one APU, without giving up llama.cpp's surface. |
| strixite | [shawnshekari/strixite](https://github.com/shawnshekari/strixite) | Strix Halo (`gfx1151`), Linux, 128 GB | Own `.strixw` weights and n-gram table | Source build or container image | AGPL-3.0 | A single-model HIP engine with long-context serving and native multi-token prediction. |
| Gufo | [gufo-org/gufo](https://github.com/gufo-org/gufo) · [gufo.blog](https://gufo.blog/) | Strix Halo (`gfx1151`), Linux tested, Windows development ZIP; two machines over USB4 | GGUF, Loom packages | Podman image, Nix flake, packages, or CMake source build | MIT | Per-model kernel specialization, one-model-per-task breadth, extensions, and quality reports to match. |
| halogen | [peonist-ai/halogen-flash-server](https://github.com/peonist-ai/halogen-flash-server) · [docs](https://peonist-ai.github.io/halogen-flash-server/) | Strix Halo only (`gfx1151`) | Own `.hgn` checkpoints (Qwen3.8-Flash-Next, Qwen3.8-27B, Qwen4-35B-A3B), or a llama.cpp GGUF of the same model | Container image only | Proprietary EULA | Qwen-family kernels tuned down to the last kernel, with agent-session serving and exact speculation. |
| libosmos | [mrsirg97-rgb/libosmos](https://github.com/mrsirg97-rgb/libosmos) | Strix Halo 128 GB (`gfx1151`), Linux, ROCm 7.15+, NVMe | GGUF packs, curated per model family | Source build; SHA-256-pinned pack installer | MIT | Deterministic unified-memory serving for large models, with NVMe expert streaming, 1M context, and multi-agent concurrency. |
| PaoAI | [HF model page](https://huggingface.co/PaoAI/Qwen4-35B-A3B-PaoAI-STRIX-GGUF) · image `ghcr.io/guevae2/paoai-engine` | Strix Halo (`gfx1151`) | Own STRIX quant tiers plus PLE shards | Container image | Engine source private; weights Apache-2.0 | Qwen4-35B-A3B 1M-context serving with per-tier quant selection and MTP. |
| faf (fastasfuck) | [Cheblan/faf](https://github.com/Cheblan/faf) (formerly `Cheblan/fastasfuck`) | Strix Halo 128 GB (`gfx1151`), Arch-compatible Linux | Own `.faf` packs, plus legacy `.strixw` | Source build or container image | AGPL-3.0 | Multi-agent Strix Halo serving with statically planned unified memory and native 1M context. |
| Crucible | [jaedync/crucible-strix-halo](https://github.com/jaedync/crucible-strix-halo) | Strix Halo (`gfx1151`), 96 or 128 GB, Linux | EXL3 and MXFP4/Q8_G64 packs | Install script, source build | Apache-2.0 | Six model families on one Strix Halo with exact speculation and a tiered KV cache. |
| MBufo | [dardeaw/MBufo](https://github.com/dardeaw/MBufo) | Strix Halo (`gfx1151`) GPU and NPU | GGUF; K-quants, IQ4, MXFP4, ROCmFP4 | Source build | MIT | Fair high-concurrency serving with a mixed prefill/decode batch and a multi-model router. |
| hipfire | [warpfront/hipfire](https://github.com/warpfront/hipfire) · [hipfire.dev](https://hipfire.dev/) | AMD RDNA1–4, Vega/CDNA; tuned for `gfx1100`/`gfx1151`/`gfx1201` | Own MQ/MFP4 formats | Source build, container image, prebuilt kernels | Apache-2.0 | A torch-free engine with its own transport layer (Redline), a 94-entry registry, and image generation. |
| radiance | [StillDeadcode/radiance](https://codeberg.org/StillDeadcode/radiance) | AMD RDNA2/3/3.5/4, Vega 20, CDNA1; x86 CPU fallback | `.rad` containers and unquantised HF checkpoints | Source build, Docker Compose | Apache-2.0 | Text, image, video, speech, and music behind one server, with a real plugin boundary. |
| Brilliance | [Dad_Vibes/Brilliance](https://codeberg.org/Dad_Vibes/Brilliance) | Two RDNA4 R9700 cards, Windows 11 | `.rad` containers | PowerShell setup and build scripts | Apache-2.0 | radiance on native Windows, without WSL or Docker. |
| vllm-radiance | [magiccodingman/vllm-radiance](https://github.com/magiccodingman/vllm-radiance) | RDNA4 R9700, qualified on two | Native FP8 or Quark MXFP4 checkpoints | Container image, Docker Compose | Not stated; vLLM and radiance are Apache-2.0 | vLLM's serving with RDNA4 kernels underneath, with explicit qualification boundaries. |
| paiton-vllm-plugin | [Eliovp-BV/paiton-vllm-plugin](https://github.com/Eliovp-BV/paiton-vllm-plugin) | RDNA4 R9700 (one or two), RX 9070/XT 16 GB for Inkling; Linux | vLLM checkpoints and its own W3A8/W4A8 weights | Docker launchers per model, pip plugin | Apache-2.0 | Per-model vLLM containers and kernels for R9700, from Qwen4 chat to images, video, and 3D. |
| DS41Engine | [vincalkr/DS41Engine](https://github.com/vincalkr/DS41Engine) | One or two RX 7900 XTX (`gfx1100`), Linux | DeepSeek-V4.1-Flash Q2 GGUF plus Engram tables | Source build, fetch script | MIT | Exact routing: every selected expert is computed, from VRAM, RAM, or NVMe. |
| Almond | [vincalkr/Almond](https://github.com/vincalkr/Almond) | One or two RX 7900 XTX (`gfx1100`), Linux | GGUF and EXL3 across seven model families | Source build, fetch script | MIT | Exact MoE routing plus a multi-model router and agent chat on RDNA3. |
| Citron | [kazuho/citron](https://github.com/kazuho/citron) | Radeon RX 7900 XTX (`gfx1100`); other RDNA3 cards with enough memory; macOS port branch | GGUF: GSQ-RCO IQ3_XXS plus Q8_0 n-gram shard, or Unsloth UD quants | Source build (Ruby + Vulkan toolchain) | MIT | A single-card RDNA3 Qwen4 engine with a 256K default window and native DFlash2. |
| WHIRL | [tsaipifong/whirl-llm](https://github.com/tsaipifong/whirl-llm) | Radeon 8060S (`gfx1151`) or R9700 (`gfx1201`), Windows 11 | Its own MXFP4 GGUFs | Zip download, run | Apache-2.0 | Zero-install Windows HIP, with three explicit numerics modes. |
| Lucebox | [Luce-Org/lucebox](https://github.com/Luce-Org/lucebox) · [lucebox.com](https://www.lucebox.com/) | AMD RDNA (`gfx1201`/`gfx1151`) and NVIDIA; separate CUDA and HIP builds | Its own checkpoints and quants | Source build | Apache-2.0 | Heterogeneous execution across a discrete card, an iGPU, and SSD. |
| Loom (HRX) | [ROCm/hrx-system](https://github.com/ROCm/hrx-system) · [docs](https://rocm.github.io/hrx-system/loom/) | AMD GPUs (`gfx1151` qualified); CPU, Vulkan and XDNA paths | `.loom` model packages over GGUF checkpoints | PyPI `hrx-loom`, source build | Apache-2.0 | A compiler and runtime for native model programs, with shared serving and per-model packages. |
| StrixFold | [Shoestring-dev/StrixFold](https://github.com/Shoestring-dev/StrixFold) | Two Strix Halo boxes (`gfx1151`), 128 GB each, USB4 or RDMA link | EXL3 DeepSeek-V4.1-Flash pack plus Engram shards | Source build | Apache-2.0 | Two-box tensor parallel over consumer USB4 or RDMA, with Strix Halo kernels for one large MoE. |
| QEngine | [bpx03/QEngine](https://github.com/bpx03/QEngine) | NVIDIA RTX 30/40/50, Linux and Windows; one to four cards | INT4/INT8/NF4/KF checkpoints, GGUF, safetensors | Source build, container image, Windows installer | MIT (PolyForm Noncommercial through 1.3.5.7) | Seven model-specific engines behind one server, with multi-GPU serving, Windows support, and quality reports. |
| NInfer | [Neroued/ninfer](https://github.com/Neroued/ninfer) | RTX 5090 (`sm_120a`) or one/two DGX Sparks (`sm_121a`) | Own v3 `.ninfer` artifacts | Source build; official HF artifacts | Apache-2.0 | Single-GPU and two-Spark serving for selected Qwen/GLM/Inkling models, with residency and long-context reuse. |
| NInfer-all | [iamwavecut/ninfer-all](https://github.com/iamwavecut/ninfer-all) | NVIDIA Pascal to consumer Blackwell, 8 GB+, up to 8 GPUs; Linux/Windows | Own artifacts and GGUF block formats | Release packages, Docker, source build | Apache-2.0 | One NInfer lineage across GPU generations, with RAM/disk experts and multi-GPU splitting. |
| Infernix | [Wallawalla47/Infernix](https://github.com/Wallawalla47/Infernix) | One NVIDIA RTX 50-series GPU (5090 and similar RTX PRO 6000 Blackwell) | Own `.infernix` artifacts, plus NInfer `.ninfer` | Source build, release zip | Apache-2.0 | Qwen and Inkling agent serving on one 32 GB card, with a prefix cache built for linear-attention layers. |
| Hyperflare (Flare) | [NVIDIA/hyperflare-inference](https://github.com/NVIDIA/hyperflare-inference) | NVIDIA SM103/SM120/SM121 only (Blackwell generation) | Its own exported runtime core (`.safetensors`) | Source build, prebuilt Linux/Windows binaries, Dockerfile, Windows client | Apache-2.0 | Prepared CUDA-graph serving from a Python-free Rust runtime, with complete conversation state and multi-Spark tensor parallelism. |
| CapyFlash | [ValerioDolci/capy-flash](https://github.com/ValerioDolci/capy-flash) | NVIDIA RTX 50-series (`sm_120`), 16 GB cards, one or two; Linux | Own `.ninfer` artifacts, converted from NVFP4 or GSQ checkpoints | Installer script, release tarball, Docker | Apache-2.0 | Five models on consumer 16 GB cards, with host-RAM expert offload and agent-session serving. |
| Seppia | [sfumato-ai/seppia](https://github.com/sfumato-ai/seppia) | NVIDIA RTX 3090/4090/Blackwell (`sm_86`/`sm_89`/`sm_120`/`sm_120a`), Linux/Windows | Qwen4/Inkling checkpoints, GGUF, safetensors, EXL3 | Prebuilt binaries, source build | BUSL-1.1 (Apache-2.0 after 4 years) | A zero-runtime C++ engine for Qwen4 and Inkling, with expert LRU spill for 12/16 GB cards. |
| FreeToken | [FlashML-org/FreeToken](https://github.com/FlashML-org/FreeToken) | NVIDIA RTX 30/40/50, Linux/Windows; AMD ROCm WIP | HF safetensors and GGUF | PyPI/uv, desktop app, source build | Apache-2.0 | Edge-native MoE serving with CPU-GPU co-execution, semantic checkpoints, and elastic VRAM. |
| qwen38-megakernel | [cutlerbenjamin1-cmd/qwen38-megakernel](https://github.com/cutlerbenjamin1-cmd/qwen38-megakernel) | One 24 GB NVIDIA Ampere+ GPU (RTX 3090 tuned); Linux/Windows | Qwen3.8-27B GGUF | Prebuilt packages, source build | AGPL-3.0 | Bit-exact MTP speculation and full 262K context for Qwen3.8-27B on one 24 GB card. |
| Penny Royal | [jpezzulli/pennyroyal](https://github.com/jpezzulli/pennyroyal) | One RTX PRO 6000 Blackwell 96 GB (`sm_120`); two-GPU recipe documented | Qwen3.8-Flash-Next ModelOpt NVFP4 | Docker, native launchers, source build | Apache-2.0 | 524K-context Qwen3.8-Flash-Next serving with HiCache/NIXL persistence and qualification gates. |
| Hyperburst | [aiueo52/sglang-rtxpro6000](https://github.com/aiueo52/sglang-rtxpro6000) (branch `flash-next-fast`) | One RTX PRO 6000 Blackwell 96 GB | Qwen3.8-Flash-Next NVFP4 | Source build, SGLang fork | Apache-2.0 | Editioned SM120 SGLang optimization stack, public MTP head, and HyperLoop adapters. |
| Xolotl | [Indras-Mirror/Xolotl](https://github.com/Indras-Mirror/Xolotl) | NVIDIA compute capability 7.5+, 24 GB measured; Linux, Windows 11 for DeepSeek | Own XQ/GSQ quants, EXL3, and GGUF | Source build | MIT | A 552B MoE on one 24 GB card, plus a growing per-model roster, by tiering experts across VRAM, RAM, and NVMe. |
| Basalt | [jesdga95/basalt](https://github.com/jesdga95/basalt) | NVIDIA Blackwell (`sm_120`; `sm_121` on DGX Spark / RTX Spark), one or more cards | One `.basalt` pack per model | Source build, release archives | MIT | One-file model packs, with peer/split/pool multi-GPU modes and an older-card expert tier option. |
| MegaCapybara | [perkel666/MegaCapybara](https://github.com/perkel666/MegaCapybara) | NVIDIA RTX 5090, Windows 11 and Linux | Own MXFP4/MXFP6 conversions | Prebuilt binaries, HF quants | MIT | Many coding agents on one 5090, with a launcher that prices each setting. |
| Decapybara | [giveen/Decapybara](https://github.com/giveen/Decapybara) | One RTX 5090 (`sm_120`), Linux x86_64 | MegaCapybara `.mcapy` containers | Source build | Not stated | A readable reconstruction of a closed engine's server and kernel structure. |
| SparkInfer | [gittensor-ai-lab/sparkinfer](https://github.com/gittensor-ai-lab/sparkinfer) | NVIDIA Blackwell (`sm_120`), desktop RTX to RTX PRO 6000; 32 GB for full 262K | In-house NVFP4 or FP8 checkpoints | Container image | MIT | A short model list optimized under an automated per-PR eval. |
| tqLLM | [turbo-tan/tqllm](https://github.com/turbo-tan/tqllm) | NVIDIA RTX 30 or newer with 24 GB, or a GB10; Linux | TurboQuant TQ3/TQ4 GGUF | Source build, Docker, release images | Apache-2.0 | A 3-bit 27B and Flash-Next on one 3090, with a built-in request monitor. |
| fngine | [satellitedown/fngine](https://github.com/satellitedown/fngine) | One RTX 5090 (`sm_120a`), ~60 GiB host RAM, AVX-512 CPU | Its own pack, built from upstream IQ GGUF shards | Source build, pinned installer | Apache-2.0 | Keeping native IQ expert formats while splitting experts across GPU and CPU. |
| FastLocalExperts | [sirfyyn/FastLocalExperts](https://github.com/sirfyyn/FastLocalExperts) | One 32 GB GPU plus 120 GB RAM; Qwen4 dense line on 16-32 GB cards | Own FLE GGUF quants | Source build, releases, FLE Link | MIT | A hot-expert GPU cache in a llama.cpp fork, documented with a measured report, plus a dense Qwen4 line. |
| lean-qwenflash | [MaxDevv/lean-qwenflash](https://github.com/MaxDevv/lean-qwenflash) | One NVIDIA card with 16 GB VRAM, 8 GB host RAM, NVMe | EXL3 quant plus its own packed expert store | Source build | Not stated; ExLlamaV3 is MIT | A 125B MoE at full 262k context inside 8 GB of host RAM, by streaming experts from NVMe to the GPU. |
| ink4060ti | [leochencipher/ink4060ti](https://github.com/leochencipher/ink4060ti) | RTX 4060 Ti or 5060 Ti 16 GB (`sm_89`/`sm_120a`), Windows x64 | Own `.ik4060` pack, built from the model's safetensors | Release zip with a scripted, hash-pinned weight download | Apache-2.0 | Inkling 2 Mini fully resident on one 16 GB card, with 4-way joint batching and a zero-dependency Windows install. |
| Betelgeuse | [Betelgeuse-AI/Betelgeuse](https://github.com/Betelgeuse-AI/Betelgeuse) | NVIDIA RTX 20-50, SM86 reference; Linux, Windows GGUF packages | Qwen4 GGUF, native Inkling safetensors, generic GGUF | Release installer, source build | MIT | Host-backed NVFP4 KV (BasinKV) and native Inkling on 12 GB cards. |
| llamAmpere | [JakeATX/llamAmpere](https://github.com/JakeATX/llamAmpere) | NVIDIA RTX 30-series (Ampere, `sm_86`), 8-24+ GB; Linux/Windows/Docker | GGUF, EXL3, EXL3-KFC safetensors | Prebuilt archives, Docker, source build | MIT | Ampere-tuned llama.cpp with 4-bit KV, tiered KV, expert streaming, and P2P multi-GPU. |
| Splash | [incoai/splash](https://github.com/incoai/splash) · [blog](https://inco.ai/blog/splash/) | Apple silicon, M3 or newer, 24–48 GB | Unsloth GGUF, MLX, NVFP4, Ternary Bonsai 2 | Homebrew | Apache-2.0 | Per-model Metal kernels and drafts behind one agent-ready server. |
| MTPLX | [youssofal/MTPLX](https://github.com/youssofal/MTPLX) · [mtplx.com](https://www.mtplx.com/) | Apple silicon, M1–M5, 16 GB and up; macOS 14+ | MTPLX MLX packs | Mac app, Homebrew, PyPI | Apache-2.0 | Lossless MTP/DFlash2 speculation and Qwen4/Flash-Next/Inkling packs on Apple Silicon. |
| llama.cpp | [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) | Almost everything: CPU, NVIDIA, AMD, Apple, Intel, RISC-V, mobile | GGUF | Source, prebuilt binaries, Docker, curl installer | MIT | Breadth. The reference GGUF runtime and quant zoo. |
| Strata | [Niko1221/Strata](https://github.com/Niko1221/Strata) | NVIDIA RTX 20–50, AMD RX 6800+/R9700/RX 9000, Intel Arc, Apple Silicon, Strix Halo; Windows, Linux, macOS | GGUF, from a curated model set | Desktop app, one-line CLI installer, source build | MIT | A curated set of frontier MoEs on almost any consumer PC, with agent setup included. |
| Project Maya | [mw00/project-maya](https://github.com/mw00/project-maya) | NVIDIA cc 7.0+ up to 16 GPUs; AMD RDNA3/4 and Strix/Gorgon Halo; Windows/Linux; Intel Arc preview | Maya quants, GGUF, EXL3, FITQ | Setup script, source build | MIT; Qwen4/Mistral engines under Maya Attribution 1.0 | 700B-class MoEs and dense models on consumer memory pools, with per-model engines and calibration. |
| SmallTide | [raspy135/SmallTide](https://github.com/raspy135/SmallTide) | NVIDIA CUDA `sm_80`/`86`/`89`/`120`/`121` (Ampere+, 16 GB+ recommended) and AMD RDNA4 (`gfx1200`/`gfx1201`); Windows/Linux | Original HF checkpoints (NVFP4/MXFP8/MXFP4/BF16) plus its own `.stide` expert packs | One-line installers, release archives with embedded kernels, Linux container, source build | MIT | Native-weight MoE residency that shrinks and regrows its VRAM pool mid-decode, with a live expert map. |
| PolyStrata | [simplexai-labs/PolyStrata](https://github.com/simplexai-labs/PolyStrata) | NVIDIA RTX 20-50, AMD RX 6000-9000/Strix Halo, Apple M1-M5; Windows/Linux/macOS | GGUF, curated packs | One-click installers, source build | MIT | Broad model roster on 8 GB cards with shared RAM/VRAM and model switching. |
| RustingStrata | [RustingStudio/RustingStrata](https://github.com/RustingStudio/RustingStrata) | NVIDIA Pascal+ (CUDA), Vulkan (Intel Arc etc.), HIP experimental; Windows/Linux | GGUF | Installer, AUR, source build | RustingStrata License 1.0 (source-available) | A pure-Rust GGUF engine with CPU-GPU expert overlap, broad model support, and batched serving. |
| Kyojin | [Yamz-Labs/kyojin](https://github.com/Yamz-Labs/kyojin) | AMD Strix Halo, NVIDIA RTX 3090, Apple M5 Ultra | EXL3 packs, Hy4 GGUF | Source build, HF packs | MIT | 100 GB-class models on one desktop, with per-platform ports and quality/long-context reports. |
| ds4 (DwarfStar) | [antirez/ds4](https://github.com/antirez/ds4) | Metal on Apple Silicon, CUDA including multi-GPU, ROCm on Strix Halo | Its own GGUF releases | Source build, one `make` target per platform | MIT | A few large models on consumer hardware, with SSD streaming and multi-machine tensor parallelism. |
| vLLM | [vllm-project/vllm](https://github.com/vllm-project/vllm) · [docs](https://docs.vllm.ai/) | NVIDIA, AMD, Intel GPUs and CPUs | HF checkpoints, many quant formats | pip/uv, container, source | Apache-2.0 | Serving throughput at scale: paged KV, continuous batching, every parallelism axis. |
| SGLang | [sgl-project/sglang](https://github.com/sgl-project/sglang) · [docs](https://docs.sglang.io/) | NVIDIA, AMD Instinct, TPU, Intel, Apple Silicon, Ascend | HF checkpoints | Docker, pip/uv, source | Apache-2.0 | Prefix-heavy agentic serving through a radix cache and a structured-generation frontend. |
| ExLlamaV3 | [turboderp-org/exllamav3](https://github.com/turboderp-org/exllamav3) · [TabbyAPI](https://github.com/theroyallab/tabbyAPI/) | NVIDIA Turing+ (CUDA, Linux/Windows); AMD RDNA (ROCm, Linux) | EXL3 quants, HF checkpoints | Wheels, PyPI, source | MIT | Quality per bit (EXL3/QTIP), plus consumer tensor and expert parallelism. |
| TensorFold | [ashhart/TensorFold](https://github.com/ashhart/TensorFold) · [tensorfold.dev](https://tensorfold.dev/) | Apple Silicon (Metal), NVIDIA (CUDA, incl. GB10), AMD (ROCm/HIP) | MLX, HF, NVFP4, EXL3, and other checkpoints | Homebrew, release archives, desktop app | Apache-2.0 | One Zig binary across Metal, CUDA, and HIP, with explicit capacity reporting. |
| kvmem | [kvmem/kvmem](https://github.com/kvmem/kvmem) | NVIDIA CUDA, AMD ROCm/HIP; Windows packages and Linux source | Whatever the backend loads (PolyStrata, NInfer, radiance, llama.cpp) | Windows packages, source build, Docker | Apache-2.0 | Virtualizing KV history across RAM and SSD across four backends with backend-exact restore. |

## AMD-focused engines

These target AMD GPUs specifically, and usually one AMD part: Strix Halo
(`gfx1151`) and RDNA4 (`gfx1200`/`gfx1201`) account for most entries, with
`gfx1100` and CDNA appearing on a few single-model engines and where an engine
spans more. Several are forks of each other or of the same upstream, so each
entry names its parent.

### strix-llama.cpp (halo-box)

[`halo-box/strix-llama.cpp`](https://github.com/halo-box/strix-llama.cpp) —
llama.cpp fork for AMD Strix Halo (Ryzen AI Max/Max+ 300, `gfx1151`, RDNA 3.5,
up to 128 GB unified LPDDR5X), MIT.

A community fork that keeps everything upstream and adds changes that only make
sense on this one APU, or that need more measurement on it before anyone
proposes them upstream. Vulkan/RADV is the default recommendation; HIP is
supported for `gfx1151` builds.

Strengths:

- **The deepest public `gfx1151` tuning of llama.cpp.** Additions include
  speculative prefill, adaptive speculative draft length, Vulkan coopmat and
  batched-matvec fixes for RDNA 3.5, ROCm/HIP quantized matmul tiles and
  register prefetching, compact `MUL_MAT_ID` for 256-expert MoE prefill, fused
  MoE decode, a fused Gated DeltaNet decode chain, grouped decode matvecs,
  WMMA flash attention for `D=256` prefill, and device-resident speculative
  checkpoints. Every HIP change is guarded on architecture, shape, and layout,
  so other devices see upstream behavior.
- **ROCmFPx quant types**, so ROCmFP4 GGUFs published for Strix Halo load and
  run.
- **You keep llama.cpp.** Same tools, same server, same GGUF surface, plus
  `--help` for the additions. Nothing is removed.
- **Fork policy that welcomes outside work**: AI coding agents may open pull
  requests here, and device-specific claims must carry numbers measured on the
  device against a baseline the contributor built.

Limits that matter for comparison:

- Fork drift. Its `gfx1151` deltas are ahead of what a pinned upstream
  comparator has, so an A/B needs both trees built, not a version bump.
- Non-Strix changes go to the companion
  [`halo-box/llama.cpp`](https://github.com/halo-box/llama.cpp) instead, so the
  Strix tree is not the route to upstream for general work.

hipEngine has reviewed its kernel deltas commit by commit in
[QWEN4EXP-EXTERNAL-FORKS-REVIEW.md](../archive/QWEN4EXP-EXTERNAL-FORKS-REVIEW.md).

### strixite

[`shawnshekari/strixite`](https://github.com/shawnshekari/strixite) — a
from-scratch HIP engine for Qwen3.8-Flash-Next on Linux and Strix Halo
(`gfx1151`), AGPL-3.0. The published setup requires 128 GB of system memory and
fast NVMe storage; model weights have a separate license.

Strengths:

- **Model-specific kernels and weights.** Hand-written HIP kernels run the
  model's mixture of experts, Gated DeltaNet, and sparse attention; its n-gram
  table streams from SSD. The project provides converted weights and a tool to
  make them from the original checkpoint.
- **Long-context serving.** The server supports 512k context, an 8-bit KV
  cache, and prompt caching in RAM and on disk.
- **Native multi-token prediction** using the model's own draft head, plus
  concurrent conversations whose decode steps share a forward pass.
- **OpenAI-compatible chat serving**, including streaming, tool calls,
  structured output, and image inputs from a separate weights file.

Limits that matter for comparison:

- One model and one tested hardware configuration; arbitrary GGUF models and
  other GPUs are not the target.
- Its own `strixw` weight format and SSD-resident n-gram table differ from a standard
  GGUF setup, so comparisons need to account for model artifacts and storage.

### Gufo

[`gufo-org/gufo`](https://github.com/gufo-org/gufo) — C++20, MIT, ROCm 7.2.3
qualified, Strix Halo (`gfx1151`) only.

A deliberately vertical engine: one APU, and a short curated list of models per
size class rather than a general model loader. Text, speech recognition,
speech synthesis, embeddings, reranking, image generation, and video are all
first-class under one `gufo serve` with an OpenAI-compatible API. Linux is the
built-and-tested target; a native Windows build exists. A model can also span
two Strix Halo machines joined by USB4 (documented for DeepSeek-V4.1 Flash and
Qwen3.8-Flash-Next). Community extensions add other families, including
Mistral 5 Nano on `gfx1151` from original safetensors or GGUF; see
[NEMOCHONK-REVIEW.md](NEMOCHONK-REVIEW.md).

Strengths:

- **Per-model kernels instead of one kernel set for everything.** Their stated
  policy is not to reuse kernels across models, to bound the blast radius of a
  change.
- **A quality report per model**, recording numerical checks, execution
  consistency, and unresolved gaps alongside the speed tables.
- **Concurrency, cancellation, and conversation caching are treated as primary
  workloads**, not additions bolted onto a single-user loop.
- **Reproducible builds.** Nix pins the whole toolchain and carries a ROCr
  queue-memory patch for Strix Halo; a plain CMake build uses the same source,
  flags, and install rules.
- **Multi-modality in one binary** — the audio, embedding, reranking, image,
  and video models are served by the same engine, not a stack of separate
  projects. Loom text packages run on AMD Loom kernels, and an extension
  registry installs additional models without changing Gufo.

Limits that matter for comparison:

- Portability is not a goal. Smaller-memory Strix configurations should work,
  but no other GPU is a target.
- The model list is intentionally short; an arbitrary GGUF is not the use case.
  Extensions and Loom packages widen it, but each has its own compatibility
  and weight-license terms.
- The two-machine path is documented for DeepSeek-V4.1 Flash and
  Qwen3.8-Flash-Next; other models stay single-machine. Windows is a native
  build path rather than the tested Linux release target.

### halogen

[`peonist-ai/halogen-flash-server`](https://github.com/peonist-ai/halogen-flash-server)
— proprietary EULA, container image only. The engine binary, serving front end,
and benchmark tooling are closed source; documentation and benchmark scripts are
public.

A Qwen-family, single-GPU engine on Strix Halo, with every kernel written for
that one GPU and that one model family. It ships its own `.hgn` checkpoints for
Qwen3.8-Flash-Next, Qwen3.8-27B, and Qwen4-35B-A3B (with images, LoRA, a
calibration quantizer, and Loom programs), plus small models on the NPU.
There is no portability layer and no fallback path, by design.

Strengths:

- **Depth per kernel.** With one model and one device to satisfy, it can take
  routes a general engine cannot afford to maintain.
- **Serving built around agent sessions**: prompt cache, on-disk cache that
  survives a restart, session keep/fork/join, per-request token budgets, and
  documented setups for Codex (Responses API) and Claude Code (Messages API).
- **An exactness guarantee on speculation.** At temperature 0 the output is
  byte-identical to serial greedy decode, verified per release, across both
  draft sources.
- **Reads a llama.cpp GGUF of the same model** directly since 0.7.0, so an
  existing file can run on these kernels with no conversion step.
- **Multi-session Qwen4 serving.** Qwen4-35B-A3B runs many sessions at once
  with its own drafter, and images since 0.22.2.
- **Publishes its own precision accounting** by tensor family rather than
  quoting a format name.

Limits that matter for comparison:

- Closed source. Its mechanisms can be read about but not ported, and the EULA
  governs use of the binary.
- Qwen family only. The main image covers three checkpoints plus GGUF of the
  same models and small NPU models; a separate Flint (40B MoE) preview image
  exists.
- Its published benchmark script is the audited example of the protocol
  confounds listed in
  [QWEN4EXP-EXTERNAL-FORKS-REVIEW.md](../archive/QWEN4EXP-EXTERNAL-FORKS-REVIEW.md#reading-any-external-throughput-row-protocol-confounds).

### libosmos

[`mrsirg97-rgb/libosmos`](https://github.com/mrsirg97-rgb/libosmos) — MIT, C11
with hand-written HIP kernels and no Python at runtime. Targets Linux on AMD
Strix Halo 128 GB (Ryzen AI Max+ 395 / Radeon 8060S, `gfx1151`), with ROCm/HIP
7.15+ and an `O_DIRECT` NVMe drive; the installer's doctor check covers the
TTM memory cap, power profile, and storage.

A deterministic inference engine for unified-memory APUs, served through an
OpenAI-compatible HTTP front end (`osmos-api`) and a separate GPU worker
(`osmos-serve`). It runs a curated set of SHA-256-pinned GGUF packs from small
1.7B helpers up to 768B DeepSeek-V4.1 models at 256K–1M context, including
concurrent agent sessions. Recent releases added first-class NemoChonk (Mistral
5) support: `nemochonk-nano` (95B-A7B) fits all-resident on a 128 GB box, while
`nemochonk-flash` (422B-A24B) streams experts from NVMe; both use lossless
MXFP4 routed experts with BF16/MXFP8 attention and dense weights, an inline MoE
MTP drafter, optional Pixtral 30L vision, and opt-in dense overlays
(`--q8-dense`, `--q5k-dense`).

Other families include Qwen4-35B-A3B, Qwen3.8 177B, Hy4-flash, Inkling-2,
MiniCPM5, and DeepSeek-V4.1-1017/1214.

Strengths:

- **Built around unified memory.** Weights, compressed KV pages and expert
  pools live directly in GPU-accessible system RAM, sized automatically from
  free memory under a strict byte ledger, with no discrete-GPU copy path.
- **Deterministic NVMe expert streaming (the Membrane).** Models larger than
  RAM keep an activation-frequency-ranked resident set (`osmos-picks.bin`) and
  stream cold experts over `O_DIRECT` through a priority queue, with chunked
  demand reads, bounded speculative prefetch, and overlap with compute.
  Engram/n-gram tables stream through a host LRU cache rather than sitting in
  GPU memory.
- **Bit-exact kernel discipline.** Custom `gfx1151` HIP kernels replace
  rocBLAS/hipBLASLt on the hot path, with fixed accumulation orders and
  overflow guards; the project reports 0-ULP outputs across 1–16 concurrent
  streams and between plain and drafted runs, and ships GPU/API test suites
  plus sanitizers.
- **Speculation and long-context serving together.** DSpark, DFlash2, inline
  MTP and DFly2 drafters run across active lanes in one pass, with
  margin-calibrated verification under NVMe streaming. A shared dynamically
  paged KV pool handles 1M-context concurrent streams with architecture-native
  attention (sparse indexers, hybrid DeltaNet/Gated-SSM, D-LSA) and RAM/NVMe
  conversation prefix slots.
- **A wide Qwen/DeepSeek/Mistral feature surface**: native GPU vision,
  recurrent-depth adapters (`--recur`), weight overlays without modifying base
  shards, load-time expert pruning (`--keep`), XDNA 2 NPU prompt assist
  (`--npu`), and a pack installer that verifies SHA-256 hashes.

Limits that matter for comparison:

- One machine class: Linux on Strix Halo 128 GB (`gfx1151`) with ROCm/HIP
  7.15+, NVMe `O_DIRECT`, and the TTM page-limit change. ROCm 7.2 is called
  out as broken for f16 ranges, and sustained cooling matters on the mini PC.
- Model support is a curated, per-family implementation and pack list rather
  than an arbitrary GGUF loader; new architectures need code in
  `src/<family>/` and a converter or pack.
- Large models depend on fast NVMe and residency tuning: performance and
  behavior move with `osmos-picks.bin`, RAM budget, TTM cap, and thermal state,
  so cross-engine comparisons need those pinned.
- The feature matrix is large and fast-moving (dense overlays, drafters,
  vision, NPU, recurrent adapters, many packs); the README's performance and
  quality tables are author-reported and not reproduced here.
- Engine is MIT; model packs keep their own licenses (for example, the Mistral
  5 ecosystem license on NemoChonk).

For current Strix Halo NemoChonk rates and recipes, see
[NEMOCHONK-REVIEW.md](NEMOCHONK-REVIEW.md).

### PaoAI

[`PaoAI/Qwen4-35B-A3B-PaoAI-STRIX-GGUF`](https://huggingface.co/PaoAI/Qwen4-35B-A3B-PaoAI-STRIX-GGUF)
— the engine image is `ghcr.io/guevae2/paoai-engine:2.1.0`; the engine source
is private, and the weights are Apache-2.0. Strix Halo (`gfx1151`).

A closed engine paired with a public four-tier Qwen4-35B-A3B quant family
(`STRIX-Q4/Q5/Q6/Q8-1.0`) plus shared PLE shards for 32/64/128 GB machines and
an optional vision projector.

Strengths:

- **One model, four memory tiers**, each with a published 4×4096 KLD against
  BF16 and a same-top-1 rate, so the quality/size trade is explicit.
- **Full 1M context on the 35B**, with MTP and a 65K draft list, and a needle
  result at every context tier.
- **A 32 GB path** (`STRIX-Q4-1.0` + `PLE-IQ4_NL`) and a 128 GB path, on the
  same engine.

Limits that matter for comparison:

- The engine is closed source; only its behavior and its packs can be
  inspected.
- One GPU architecture and one model family.
- Its speed and KLD rows are author-reported.

### faf (fastasfuck)

[`Cheblan/faf`](https://github.com/Cheblan/faf) (formerly
`Cheblan/fastasfuck`) — AGPL-3.0, source-built or container image for
Arch-compatible Linux on AMD Strix Halo (`gfx1151`, 128 GB). The project
targets heavy concurrent coding workloads (OpenCode 2, Codex CLI, Cursor) and
plans unified-memory allocations statically at startup.

Strengths:

- **Three hybrid MoE models as first-class targets**: Qwen4-35B-A3B,
  Qwen3.8-Flash-Next, and Mistral 5 Nano, each with its own `weights.faf`,
  n-gram table where applicable, and in-engine vision tower. Legacy `.strixw`
  packages load directly without reconversion.
- **Multi-session serving and cache tiers.** A pre-committed Q8 paged KV pool,
  hot prompt-cache snapshots in RAM, and per-conversation checkpoints/deltas
  are sized per model, with a deficit-round-robin arbiter that slices long
  prefills so decode streams do not stall.
- **Agent APIs and speculation.** OpenAI Chat/Completions/Responses (HTTP and
  WebSocket, `previous_response_id`) and Anthropic Messages for Claude Code and
  opencode, vision on by default, MTP with two-stage Act-PCA vocabulary heads,
  lossless suffix drafting, and `lm_head`-only LoRA.
- **Long context.** 1M native on Qwen4-35B-A3B and Mistral 5 Nano; 262K native
  or 512K YaRN on Qwen3.8-Flash-Next, with chunked Q8 KV.

Limits that matter for comparison:

- One machine class: Arch-compatible Linux on Strix Halo 128 GB (`gfx1151`),
  with DRAM budgets planned for 128 GB.
- Three curated models and own `.faf` packs (plus legacy `.strixw`); arbitrary
  GGUF is not the target.
- LoRA support currently accepts `lm_head`-only adapters, not attention/MLP/MoE
  adapters.
- Benchmarks and losslessness claims are author-reported; engine is AGPL-3.0.

For current Strix Halo NemoChonk rates and recipes, see
[NEMOCHONK-REVIEW.md](NEMOCHONK-REVIEW.md).

### Crucible

[`jaedync/crucible-strix-halo`](https://github.com/jaedync/crucible-strix-halo) —
Apache-2.0, native C++20/HIP plugins loaded by a Rust server, targeting AMD
Strix Halo (`gfx1151`) with 96 or 128 GB on Linux x86_64 and ROCm 10.2.

Strengths:

- **Six model families with per-model packs**: Qwen4-35B-A3B,
  Qwen3.8-Flash-Next, Inkling-2-Mini, GLM-5.3-Flash, DeepSeek-V4.1-Flash
  (with 189 GiB NVMe for experts), and Mistral 5 Nano (NemoChonk). Loads EXL3
  packs and native MXFP4/Q8_G64 plugins.
- **Exact speculative decoding** with MTP and DFlash2: the target model verifies
  every draft token.
- **Tiered memory and SSD KV cache** for multi-turn resume across restarts, up
  to 16 concurrent sessions.
- **Agent-facing API surface**: OpenAI Chat/Responses and Anthropic Messages
  with streaming, tools, reasoning effort, vision, `--lora`, and `--ablate`,
  plus the separate Kiln multi-model dashboard/gateway.
- **SHA-256-verified installer** and in-place model switching/updates.

Limits that matter for comparison:

- Research software for one GPU architecture (`gfx1151`) and 96/128 GB
  configurations; ROCm 10.2 is required.
- Large per-model storage footprint (31 to 125 GB per model, 305 GiB for
  DeepSeek) plus up to 200 GiB reserved for KV cache.
- The source includes experimental Qwen4-27B code, and the local server listens
  on `127.0.0.1` without TLS or a key unless configured.
- Benchmarks are author-reported, and model weights keep their own licenses.

For current Strix Halo NemoChonk rates and recipes, see
[NEMOCHONK-REVIEW.md](NEMOCHONK-REVIEW.md).

### MBufo

[`dardeaw/MBufo`](https://github.com/dardeaw/MBufo) — MIT, C++, Strix Halo
(`gfx1151`) GPU and NPU. A Gufo derivative, heavily rewritten.

A high-concurrency server with a built-in multi-model router (22 GPU and 9 NPU
models), GGUF loading across K-quants, IQ4, MXFP4 and ROCmFP4, and blocked
INT8/4-bit KV layouts.

Strengths:

- **One mixed prefill/decode batch.** A prefill chunk and the due decode rows
  advance in one pass over the weights, which cuts the token gap under load and
  keeps short requests from waiting behind a long prefill.
- **A fairness scheduler** with shortest-remaining-time prefill, decode-priority
  preemption and near-done gating, all measured against starvation.
- **KV compression as a first-class choice**: F16, blocked Q8, K8V4 and K4V4
  with published bytes per position and session sizes.
- **Speculation across families**: MTP, DFlash and DSpark, with per-family
  acceptance reporting.

Limits that matter for comparison:

- Strix Halo only, and the model surface is its own curated list plus the
  router's supported families.
- A large, fast-moving surface; its published comparisons mix releases.
- The engine is a derivative of Gufo, so kernel lineage is shared but the
  serving layer is not.

### hipfire

[`warpfront/hipfire`](https://github.com/warpfront/hipfire) — Rust runtime plus
hand-written HIP kernels, Apache-2.0, dynamically loaded ROCm. Tuned first for
RDNA (RDNA1-4) with Vega/CDNA support; validated routes center on `gfx1100`,
`gfx1151`, and `gfx1201`.

The closest architectural peer on this list. It ships its own runtime, model
implementations, quantization formats (MQ3–MQ6, MQ4R, MFP4), typed kernel
dispatch, and HIP kernels. There is no Python, PyTorch, or third-party inference
engine in the hot path — the same torch-free position hipEngine holds, reached
from a different language.

Strengths:

- **Own formats end to end.** Repacking, quantization, and kernels are designed
  together, which is why it can carry formats that GGUF does not express.
- **Ships the hard features, not just the kernels**: speculative decoding with
  DFlash draft models and native MTP heads, expert parallelism and dense tensor
  parallelism on RDNA4, image generation (FLUX, measured on RDNA3/3.5), and an
  OpenAI-compatible daemon behind one CLI (`pull`, `run`, `chat`, `serve`,
  `bench`, `quantize`, `img`).
- **A 94-entry curated registry** of models, quant tiers, and draft sidecars,
  with a per-GPU pick-a-model guide.
- **Redline**, a retained-PM4 replay transport that removes launch overhead
  after the ordinary graph is proven safe, with a published graft contract
  covering ROCr/HSA resource ownership, artifact and kernarg identity, and
  shadow validation. hipEngine's assessment of whether that idea transfers to
  `gfx1151` is in [ROOFLINE.md](../ROOFLINE.md) §9.9.
- **Fast-moving, well-instrumented releases.** Each changelog entry names the
  fixture, method, and kill switch for its figures.

Limits that matter for comparison:

- Model support is the registry. An arbitrary GGUF is not the entry point; you
  quantize into its formats first.
- Several headline routes are architecture-gated (`gfx1201`-only prefill paths,
  `gfx1151`-only sidecars and NPU routes; RDNA1/2 routes are resolve-tested on
  CPU, not validated on hardware), so a comparison has to check which route ran.
- Multi-GPU expert/tensor parallelism is opt-in and described as experimental.

### radiance

[`StillDeadcode/radiance`](https://codeberg.org/StillDeadcode/radiance) — C++20
and HIP, Apache-2.0. AMD RDNA2/3/3.5/4 (`gfx1030`-`gfx1036`, `gfx110x`,
`gfx1150`/`gfx1151`, `gfx1200`/`gfx1201`), Vega 20 (`gfx906`), and CDNA1
(`gfx908`), plus an x86-64 AVX-512/AVX2/AVX/scalar CPU fallback.

An inference server that covers more than text: language and
vision-language models, embeddings, rerankers, speech recognition,
text-to-speech, music, image, video, and 3D generation behind one process and
one port. The API speaks OpenAI, Anthropic, vLLM, and llama-server dialects.
Model architectures, kernel libraries, and quantisers are `.so` plugins using
a stable C ABI, and the bundled ones are built and loaded the same way a third
party's would be.

Strengths:

- **A plugin boundary that is actually exercised.** In-tree kernels (`libr4d`,
  `libr3d`, `libr2d`, `libhalo`, `libv20`, `libcdna`, `libgeneric`) and model
  plugins go through the same loader as an external one, so a new architecture
  or AMD family is a plugin rather than a branch in dispatch code.
- **Multi-modal breadth on one server**: image generation/editing and
  upscaling, video with stereo audio, speech synthesis and ASR, music, 3D shape
  generation, OCR, embeddings, and rerankers beside chat.
- **An honest fallback.** `libgeneric` supplies hardware-neutral HIP kernels,
  and a machine with no GPU builds the x86 host backend that serves every model.
- **Quantisation recipes published per model** — BF16, IQ8R, IQR-V4, EXL3-V3,
  and GGUF containers with a `rad-convert` tool and recipes.
- **Speculation as a menu, not a mode**: MTP, DFlash, DFlash2, and DSpark,
  chosen per model; multi-model configs can load and swap models behind one
  port.

Limits that matter for comparison:

- `.rad` containers and unquantised Hugging Face checkpoints are the entry
  point; legacy 1.x block-FP8/MXFP4/M2XFP4/ParoQuant containers are refused at
  startup, and it is not a general GGUF runner.
- Distributed as Compose files (`tp1`/`tp2`/`tp4`) or source builds; the Docker
  image bundles kernels for a subset of targets (`gfx1201`, `gfx12-generic`,
  `gfx11-generic`, `gfx1150`, `gfx1151`).
- Hardware support varies by kernel library; CPU fallback is slow for larger
  models, and kernel coverage per AMD family is not uniform.

### Brilliance

[`Dad_Vibes/Brilliance`](https://codeberg.org/Dad_Vibes/Brilliance) — a Windows
fork of radiance, Apache-2.0, for RDNA4 R9700 cards.

The Windows port of radiance, built natively against AMD's ROCm 10.1 driver —
no WSL, no Linux, no Docker — and tuned there for two R9700s in tensor parallel.
It forked from radiance 1.10.0 and diverges deliberately: the author states
there is no intention of keeping compatibility with upstream.

Strengths:

- **Native Windows HIP with no Linux layer underneath.** A PowerShell setup
  installs the build tools and the matching ROCm driver, then builds and runs
  the test suite on the cards.
- **A documented port, not just a build.** `docs/WINDOWS-PORT.md` records the
  design decisions and the measurements behind them.
- **Results named by the exact `.rad` file served**, so each row traces to an
  artifact rather than a model nickname.
- **Radiance's model surface comes along**: the same `.rad` containers and the
  same API dialects.

Limits that matter for comparison:

- Pre-alpha, tested on exactly one machine (9950X3D, two R9700s, 128 GB).
- One driver version. Any other Adrenalin or PRO driver replaces the ROCm one
  and breaks the engine.
- Windows gives the two cards no direct peer path, so they exchange through
  system memory, which costs short-prompt prefill most.
- No image or audio input, and the Linux code still in the tree is neither built
  nor tested. It serves `.rad` files and some raw checkpoints, not GGUF.

### vllm-radiance

[`magiccodingman/vllm-radiance`](https://github.com/magiccodingman/vllm-radiance)
— a container image around vLLM 0.30.0 for the R9700, not an engine of its own.

It pairs a pinned vLLM ROCm stack with radiance's hand-written `libr4d` RDNA4
kernels — attention, gated-delta-net, vision, all-reduce, MXFP4, and DFlash —
while keeping vLLM's scheduler and serving surface.

Strengths:

- **vLLM's batching and serving with RDNA4 kernels underneath**, a combination
  neither project ships alone.
- **A qualified default, described as one.** The primary qualified environment
  is two R9700s with FP8 or Quark MXFP4 weights and FP8 KV; speculative modes
  stay opt-in because their cross-mode output-equivalence gate has not passed.
- **Negative results are published.** Its RX4 and RX5 experiments regressed
  inter-token latency and failed greedy and tool-call gates, and the reports say
  so and leave the switches off by default.
- **Capacity tables that separate an admission ceiling from a promise**, plus a
  documented KV-offload pinning policy that falls back coherently when pinned
  registration fails on one rank.

Limits that matter for comparison:

- R9700 only, and qualified on two of them. Other models, quantisation recipes,
  and GPU counts "may work" but are not qualified.
- No licence file in the mirror or its upstream, though both vLLM and radiance
  are Apache-2.0.
- A distribution to run rather than an engine to extend: its value is the pin,
  the kernel selection, and the qualification record.

### paiton-vllm-plugin

[`Eliovp-BV/paiton-vllm-plugin`](https://github.com/Eliovp-BV/paiton-vllm-plugin)
— Apache-2.0, a vLLM plugin plus per-model Docker launchers and guides for AMD
RDNA4 Radeon cards. Primary target is one or two Radeon AI PRO R9700 (32 GB);
RX 9070/XT 16 GB is supported for Inkling 2 Mini, and Linux is required.

A vendor-shaped package: chat and coding models run in vLLM with the Paiton
plugin and its own W3A8/W4A8 kernels behind an OpenAI-compatible API, while
image, video, and 3D models ship with an API, CLI, or ComfyUI workflow. Each
model has a Docker launcher pinning the runtime it was qualified in. It does
not install or replace vLLM, PyTorch, or ROCm.

Strengths:

- **Qwen4-35B-A3B on one R9700** with 3-bit or 4-bit weights, a default
drafter, fast prefill, 262K/499K per-request context, optional vision, prefix
caching, and low-refusal weight sets.
- **Per-model guides with benchmark tables**, so choosing between accuracy,
  speed, and long-conversation profiles is documented rather than guessed.
- **Containers that carry their own runtime**, taking the ROCm and PyTorch
  version matrix out of the user's problem; the plugin also works in an
  existing vLLM environment.
- **Coverage past chat**: Qwen3.8-27B, Inkling 2 Mini (including 16 GB cards),
  Qwen3.8-Flash-Next on two R9700s, FLUX/Qwen-Image images, video, and 3D.

Limits that matter for comparison:

- RDNA4 only; R9700 is the qualified card, with RX 9070/XT 16 GB limited to
  Inkling at one request at a time. Other GPUs are unqualified.
- Two R9700s are needed for Flash-Next; most chat models are one model at a
  time on a single card.
- Fast prefill trades KV capacity and exact output for speed; `--exact-prefill`
  restores the exact path, and 1M context requires host KV.
- A distribution layer over vLLM, so engine-level behaviour is vLLM's; weight
  sets and low-refusal variants carry their own terms.

### DS41Engine

[`vincalkr/DS41Engine`](https://github.com/vincalkr/DS41Engine) — C++/HIP, MIT.
DeepSeek-V4.1-Flash on one or two RX 7900 XTX (`gfx1100`).

An engine for a single large model, built around one promise: every expert the
model routes to is computed, wherever it lives — card 0's VRAM, a second card,
an 80 GiB pinned RAM arena, or the NVMe. No route bias, no skipped experts.

Strengths:

- **Exact routing as a design constraint**, which makes its output comparable to
  a full-precision reference rather than to another approximate engine.
- **A conversation pool in RAM and on disk**: conversations a request does not
  continue wait in pinned memory, survive a restart, and resume without
  re-reading the prompt.
- **Measurement discipline around a host-level problem.** Its power-tune script
  keeps the NVMe and CPU cores awake between expert reads and reports what that
  alone is worth; the expert rank is rebuilt from observed router counts and
  applied only if it measures faster.
- **Quality reported against a reference** — perplexity, top-1 agreement, KL —
  instead of speed alone.

Limits that matter for comparison:

- `gfx1100` only, on Linux with ROCm. A second card is an expert tier, not a
  parallel rank.
- About 570 GB of NVMe for the model and its Engram tables.
- One model, and decode depends on host RAM and NVMe behaviour, so results move
  with the box.

### Almond

[`vincalkr/Almond`](https://github.com/vincalkr/Almond) — C++/HIP, MIT, Linux
with ROCm (10.2 tested). Runs on one or two RX 7900 XT/XTX cards (`gfx1100`),
with the second 24 GB card used as an expert tier; a 128 GB-class host and
NVMe are expected for the largest models.

A multi-model engine for large MoEs and dense models: DeepSeek-V4.1-Flash-1214,
GLM-5.3-Flash, Qwen3.8-Flash-Next, Qwen4-35B-A3B, Qwen3.8-27B dense,
Hy4-flash, and Inkling 2 Mini, using GGUF and EXL3 packs. It ships an
OpenAI- and Anthropic-compatible server, a router serving every model at one
address, and a terminal chat with agent mode, MCP tools, GUI control, and a
Telegram bot.

Strengths:

- **Exact MoE routing**: every routed expert is computed, wherever it lives
  (VRAM, pinned RAM, or NVMe), with no skipped experts.
- **A multi-model router and agent chat** on top of the engine, plus
  `almond-bench`, quantization recipes, model fetch, GPU stress tests, and disk
  read checks.
- **Two-card capacity**: a second 24 GB card acts as an expert tier, while the
  primary card holds the model's hot path; one-card mode is a flag.
- **Quality and speed reported per model** against reference checkpoints,
  with the measurement conditions named.

Limits that matter for comparison:

- `gfx1100`/RDNA3 on Linux with ROCm only; a second card is an expert tier,
  not a tensor-parallel rank.
- Large host RAM and disk are required for the largest profiles (for example,
  DeepSeek's engine holds roughly 94 GB of RAM and the model directory is
  ~300 GB).
- Model support is a curated set of seven families with per-model
  configurations; the initial build takes tens of minutes.
- Benchmarks are author-reported, and the local server has no API key unless
  one is configured.

### Citron

[`kazuho/citron`](https://github.com/kazuho/citron) — MIT, Ruby with Vulkan
compute shaders compiled to SPIR-V. Targets one Radeon RX 7900 XTX (`gfx1100`,
RDNA3); other RDNA3 cards are supported when they have enough memory. A macOS
port lives in a branch, and ports to other hardware are listed on the wiki.

A single-model engine for Qwen4-35B-A3B, designed for long contexts and agentic
work. It defaults to a 256K-token window (262,144 tokens shared by the prompt
and response), loads the GSQ-RCO IQ3_XXS GGUF together with its separate Q8_0
n-gram shard, and also reads Unsloth's UD-IQ4_XS and UD-Q4_K_M GGUFs. It serves
an OpenAI-compatible API with a bundled chat UI, or runs as a stdin/stdout CLI.

Strengths:

- **One model and one card, tuned end to end.** The Ruby host records all 40
  layers and the output head into one Vulkan queue submission per token, with
  expert selection on the GPU and routed experts kept resident instead of
  tiered to host memory. The target, drafter and vocabulary projection are
  specialized for Qwen4's MoE, Gated DeltaNet and sparse attention rather than
  routed through a general graph runtime.
- **Native DFlash2 speculation in Vulkan.** The five-layer drafter, its sliding
  K/V cache and the learned top-16 selector run on the GPU, sharing feature
  buffers and the target's packed vocabulary head. Greedy verification uses an
  adaptive width controller that estimates tokens per second from forecast
  confidence and measured round cost; verified greedy output matches ordinary
  decode at the same prefill width.
- **Session restore and prompt cache.** `prompt_cache_key` keeps conversations
  across requests, and the project's measurements show restored sessions
  matching full-prefill responses byte for byte.
- **Qwen4-specific serving extras**: configurable reasoning levels, a
  language-mixture fix (`--langfix`), a three-pass Looped-Qwen4 adapter
  (`--looped`), and image input through llama.cpp's mtmd vision projector.
- **Same-card benchmark transparency.**
  [`benchmark.md`](https://github.com/kazuho/citron/blob/main/benchmark.md)
  publishes prompts, commits, comparison runs against llama.cpp Vulkan and
  upstream Strata, and reproduction commands, including near-full-window runs.
  Those figures are author-reported and have not been reproduced here.

Limits that matter for comparison:

- One model family and effectively one GPU. The FAQ states there is no plan to
  support other models or video cards; forks are listed on the wiki.
- Source build only: Ruby, Rake, CMake, a C/C++ toolchain with OpenMP, Vulkan
  headers and loader, `glslc`, SPIR-V Tools, Git LFS and `unzip`. There is no
  container image or packaged binary.
- Memory-bound on a 24 GB card. The IQ3_XXS target plus n-gram shard is the
  tested fit; Q4 quants push resident weights and peak VRAM high enough that
  Citron lowers the prefill batch, and wider batches at long context approach
  the card's limit.
- Comparisons must pin the exact configuration: the benchmark records that
  changing the prefill batch or the sparse-attention kernel can change the
  greedy continuation, and DFlash2 acceptance varies by prompt and drafter.
- Vision encoding runs on the CPU and needs a separate mmproj file.

### WHIRL

[`tsaipifong/whirl-llm`](https://github.com/tsaipifong/whirl-llm) — Apache-2.0,
native Windows C++/HIP for the Radeon 8060S (`gfx1151`) and the R9700
(`gfx1201`).

A Windows engine that ships every kernel in the zip: no HIP SDK, no ROCm, no
Visual C++ redistributable, only the AMD driver. It runs two MXFP4 models
quantised for it, Swift-1.5 27B dense and Ornith-1.5-35B-A3B MoE.

Strengths:

- **The lowest-friction Windows install on this page.** Unzip, run
  `whirl.exe devices` to confirm the card, then start a server that speaks the
  OpenAI API.
- **Three explicit numerics modes** (`precise`, `balance`, `fast`), so
  bitwise-lossless output and maximum speed are choices, not hidden flags.
- **Kernels and quantisation designed together**: FP8 prefill on RDNA4 matrix
  units, Q8_0 SSM parameters so MTP verification stays bitwise identical to
  plain greedy decode, and a Q6_K output head chosen for the draft step.
- **A comparison against a pinned llama.cpp release** with the same GGUF files,
  prompts, and greedy decoding, and the caveats — single runs, a noise
  threshold, where speculation differs between engines — written beside the
  tables.
- **RAM and SSD KV tiers** for sessions that outgrow GPU memory.

Limits that matter for comparison:

- Two GPUs supported, one GPU per process; other AMD cards are untested and
  under 16 GB is unsupported.
- Windows 11 only.
- Its MXFP4 models are its own GGUFs, quantised for its kernels; other files are
  not the tested path.
- On the 8060S the user must set the UMA frame buffer first, because Windows'
  shared GPU memory is not used for the model.

### Lucebox

[`Luce-Org/lucebox`](https://github.com/Luce-Org/lucebox) ·
[lucebox.com](https://www.lucebox.com/) — C++17 with separate CUDA 12+ and HIP 7+
builds, Apache-2.0. Tuned on RDNA4 (`gfx1201`) and Strix Halo (`gfx1151`), with
RTX 3090 results published as well.

A speculative inference server built around per-model, per-device
specialization, including a heterogeneous mode that spans a discrete card and
an iGPU in one process.

Strengths:

- **Heterogeneous execution as a first-class mode.** Experts tier across a
  discrete GPU, an integrated GPU and SSD. That is a different split from
  tensor-parallel ranks, and it is the one that matters for APU-plus-card
  machines.
- **Prefill technique published with code and numbers.** PFlash and KVFlash, a
  KV pool sized independently of the context window, and a megakernel experiment
  with its own results page — each linked to a write-up rather than asserted.
- **One stack across model families and modalities**, including DFlash2 and
  DSpark speculation, paged attention with continuous batching, and an image
  generation path on the same server.
- Separate CUDA and HIP build targets, so the AMD path is not an emulation of
  the NVIDIA one.

Limits that matter for comparison:

- Specialization is per optimization: each published result is tied to a named
  model and device pair, and the general path is narrower than the tuned ones.
- A CUDA result does not transfer to HIP; the two builds are maintained
  separately.
- Its most interesting configuration needs both device classes present.
- A company-led project: the repository is open, and the site carries the
  benchmark write-ups and the community channels.

### Loom (HRX)

[`ROCm/hrx-system`](https://github.com/ROCm/hrx-system) —
[docs](https://rocm.github.io/hrx-system/loom/), Apache-2.0. Loom is a language
and compiler for native programs on CPUs, GPUs and NPUs; `loom-serve` is the
inference server built on it. `hrx-loom` ships on PyPI.

A model package (`.loom` programs plus a `model.json` card) supplies its own
implementation; Loom supplies execution, batching, residency, scheduling and
HTTP. Packages can load unmodified GGUF checkpoints and can be changed while
the server is running.

Strengths:

- **A real model/engine boundary.** The model owns its kernels and program;
  the server owns serving. Adding a model means supplying a package, not
  editing a dispatcher.
- **JIT specialization at microsecond scale.** The compiler can specialize on
  shapes and target capabilities ahead of time or inside the process, which is
  how a package can carry per-model kernels without a build step per device.
- **A shared serving layer**: multiple models in one process, 1M-context
  packages, MTP and DFlash2 drafting, and up to 64 pending requests.
- **AMD-native without ROCm.** Native AMD access goes through `libamdf` and the
  OS drivers; the same runtime also has CPU and Vulkan paths.

The Qwen4-35B-A3B ecosystem uses Loom packages directly: Ciru MASTERCLASS v6.0
is a 0-ULP-lossless Qwen4 package for Loom with MTP-3 and DFlash2 drafters,
and the Loom Qwen4 package is the `loom-fun` UD-Q4_K_XL conversion. Their
speed and exactness claims are author-reported.

Limits that matter for comparison:

- Tech preview: interfaces and target coverage are still moving, and it is not
  an official ROCm component.
- The model package is the entry point. An arbitrary GGUF needs a package,
  not just a file path.
- Its strongest numbers come from packages tuned for one model and one APU.

### StrixFold

[`Shoestring-dev/StrixFold`](https://github.com/Shoestring-dev/StrixFold) — a
Zig fork of TensorFold, Apache-2.0, targeting two Strix Halo machines
(`gfx1151`, Radeon 8060S, 128 GB each) joined by plain USB4 networking or RDMA
(over the USB4 cables or network cards such as ConnectX). It adds a HIP
backend, kernels for Strix Halo's EXL3 weights, sparse attention, top-k and
routed experts, and tensor parallelism across the two boxes without CUDA, NCCL
or an NVIDIA driver.

Serves one model family: DeepSeek-V4.1-Flash as a ~2.9 bpw EXL3 pack plus its
Engram shards, which are not distributed with the project. Context runs to 1M
tokens, image input uses the first box's GPU (or a local vision model), and
drafting is output-identical when enabled, disabling itself at higher
concurrency.

Strengths:

- **Two-box tensor parallelism on consumer links.** The split runs over the
  boxes' USB4 ports, with prompt processing overlapping the transfers and the
  traffic spread across both cables. That is a different connectivity class
  from NVLink, ConnectX, or a shared PCIe fabric.
- **Kernels specific to the APU.** EXL3 dequantization, sparse attention, top-k
  and the routed experts are written for `gfx1151` rather than inherited from a
  generic HIP path.
- **Verification tooling alongside the engine**: logits hashes, decode receipts,
  benchmark scripts, and published result tables with their method.

Limits that matter for comparison:

- The target is two identical 128 GB Strix Halo boxes; it is not a
  single-machine engine, and capacity per box bounds the usable packs.
- One model family only, with weights and Engram shards fetched separately.
  TensorFold's main line has its own HIP backend, and StrixFold's DeepSeek and
  two-box changes are being upstreamed, so this fork and its parent may diverge.
- Linux and ROCm only; the Windows-shipping variants of the hardware are
  reinstalled with Debian in the project's setup guide.

## NVIDIA-focused engines

Targets NVIDIA consumer and prosumer cards rather than datacenter parts. The
constraint that shapes these engines is VRAM per card, not bandwidth per
device.

### QEngine

[`bpx03/QEngine`](https://github.com/bpx03/QEngine) — source-available
C++/CUDA engines with a Python server, MIT since 2.x (versions through
1.3.5.7 were PolyForm Noncommercial 1.0.0). Runs on NVIDIA RTX 3000, 4000, and
5000 series cards on Linux and Windows, one to four cards; tuned on RTX 3090.

Seven model-specific engines sit behind one server: Qwen3.8-Flash-Next,
Qwen4-35B-A3B, Qwen3.8-27B, DeepSeek-V4.1-Flash, GLM-5.3-Flash, gpt-oss-120B,
and Inkling-2-Mini. The Windows installer sets up Qwen4-35B-A3B,
Qwen3.8-Flash-Next, and Qwen3.8-27B with a local chat and control panel and
needs only the NVIDIA driver; the other models are Linux-only for now. Source
builds and container images are available, and a conversion tool imports
fine-tunes, LoRA adapters, and W4A16 exports with a quality report.

Strengths:

- **Multi-GPU over PCIe, including mixed replicas.** Qwen4-35B-A3B can run on
  one card, TP2, or three cards as a two-card engine plus a one-card engine
  behind one port, trading single-conversation speed for aggregate throughput.
  A startup probe chooses the transfer path, with host-staged transfers when
  peer access is unavailable.
- **Model-specific engines behind one API surface**: MTP/DFlash2/lookup
  drafting, continuous batching, prefix reuse, dynamic conversation slots, and
  host-memory conversation state; Qwen4 can also stream experts from NVMe with
  16-24 GB of host RAM.
- **Windows and Linux**, with an installer for three models on Windows and
  OpenAI- plus Anthropic-compatible endpoints, tool calls, structured output,
  and optional image input.
- **Quality reported per model**: next-token KL and top-1 agreement against a
  BF16/FP32 reference, or negative log-likelihood where a full-precision
  reference does not fit.
- **BYOM conversion** with verification of checkpoint formats.

Limits that matter for comparison:

- Windows covers only three of the seven models; the others are Linux-only.
- DeepSeek-V4.1-Flash and GLM-5.3-Flash need three 24 GB cards plus about
  170-192 GB of host RAM; gpt-oss-120B and Inkling-2-Mini are tied to compute
  capability 8.6 (gpt-oss runs on 8.9 but is untested; Inkling is 8.6 only).
- Checkpoints are model-specific formats (INT4/INT8/NF4/KF/INT6, or third-party
  GGUF for DeepSeek); arbitrary checkpoints need conversion.
- The local server has no API keys and listens on `127.0.0.1` by default; the
  project is a single maintainer's work measured on one machine.

### NInfer

[`Neroued/ninfer`](https://github.com/Neroued/ninfer) — C++/CUDA written from
scratch, Apache-2.0, targeting an RTX 5090 (`sm_120a`) or one/two DGX Sparks
(`sm_121a`).

An engine with a deliberately small product boundary: one resident model, one
to eight execution lanes fixed at startup, on one RTX 5090 or one/two DGX
Sparks. It serves a curated list — Qwen3.6-27B, Qwen3.8-27B, Qwen3.6-35B-A3B,
Qwen4-35B-A3B, Qwen3.8-Flash-Next, GLM-5.3-Flash, and Inkling-2-Mini — from its
own v3 `.ninfer` artifacts, which carry the model configuration, encoded
weights, logical bindings, and frontend resources together. RTX 5090 can offload
Qwen MoE experts to CPU; Spark execution keeps selected weights on the GPU. Two
Sparks add TP2 (optionally EP2) for Flash-Next and GLM-5.3-Flash, with GLM also
supporting attention DP2. CapyFlash, below, is its two-GPU fork.

Strengths:

- **Residency and scheduling are the design, not an addition.** A startup-fixed
  typed KV pool is shared by active requests and retained prefixes; completed
  conversation endpoints and stable input boundaries are kept as reusable
  checkpoints; under pressure the scheduler reclaims retained resources before
  pausing a request, and a paused request resumes from a snapshot or by
  replaying already-committed tokens.
- **Speculation chosen per architecture**: MTP, DFlash, DFlash2, and DSpark,
  each named for the architecture that implements it, with the unsupported
  combinations stated.
- **A wide KV storage choice** (BF16, INT8, FP8, NVFP4, K8V4) instead of one
  fixed dtype, so context capacity and precision are a startup decision.
- **Two-Spark model parallelism** over RDMA (preferred) or NCCL, for models too
  large for one Spark.
- **A precise capability statement.** The README says which model supports
  which speculative mode, what an architecture does not support, and exactly
  where the product boundary ends.
- **Convert your own weights.** Recipes are published, and an existing v2
  artifact can be upgraded locally without downloading the weights again.

Limits that matter for comparison:

- RTX 5090 (`sm_120a`) or one/two DGX Sparks (`sm_121a`) only — the build
  rejects other architectures, and two-Spark mode is model-parallel rather than
  a general cluster scheduler.
- No install target and no packaged binary: it runs from its source build tree,
  so "how you get it" is a compiler toolchain rather than a download.
- Residency is fixed at startup, so `--spec` and `--vision` are decisions made
  before the server starts, not per request.
- The curated model list is the entry point; an arbitrary checkpoint needs
  conversion and an implemented architecture path.
- A single maintainer's personal project, with direction set by that
  maintainer.

Its fork family is the largest on this page, and a fork is usually what a
specific hardware report means by "NInfer": `iamwavecut/ninfer-all` continues
the line from Pascal to consumer Blackwell, `wamansou/ninfer-tp2-1m` adds
two-GPU tensor parallelism and YaRN context scaling on the 27B,
`ivanov84/ninfer-windows-tp2` moves that to native Windows with a pinned-host
peer mailbox, `parallelno/ninfer-dflash2-tp2` adds DFlash2 on Windows, and
`t-infra/ninfer-tp2-5060ti` targets two 16 GB 5060 Ti cards. CapyFlash began as
this line (`ninfer-tp2`) and Infernix began as a fork as well. Compare a fork
against the upstream commit it names, not against the current NInfer release.

### NInfer-all

[`iamwavecut/ninfer-all`](https://github.com/iamwavecut/ninfer-all) — Apache-2.0,
a C++/CUDA fork continuing NInfer through the NInfer-3090 line, with the work
of several forks credited. Runs on NVIDIA GPUs from Pascal to consumer
Blackwell on Linux and Windows, from 8 GB of VRAM upward, and splits supported
models across up to eight GPUs.

Strengths:

- **One lineage across GPU generations.** Packages ship both CUDA 12.9
  (Pascal through Ada) and CUDA 13.4 (Turing through consumer Blackwell)
  backends, and the launcher selects the right one for the selected cards.
- **Small-GPU MoE recipes.** Routed experts can live in RAM or on disk, letting
  an 8 GB card run Inkling 2 Mini or Qwen3.8-Flash-Next, and Qwen4-35B-A3B with
  experts off-device. Sealed KV supports as little as 2 bits per value.
- **Multi-GPU splitting and expert parallelism** across up to eight GPUs.
- **Broad model surface**: Qwen3.5/3.6/3.8, Ternary Bonsai, Flash-Next, Qwen4,
  Edge0, Gemma 4, Flint, Mistral 5 Nano/Flash, DeepSeek-V4.1-Flash, Hy4-Flash,
  Inkling 2 Mini, and Dexter-1.
- **Serving breadth**: OpenAI, Anthropic, and llama.cpp APIs, image inputs,
  vision-embedding cache, DFlash2 drafting, and conversion/repacking to v4
  artifacts.

Limits that matter for comparison:

- It is a large, fast-moving fork with many recipes and settings; the model
  surface is the published artifact catalog rather than arbitrary checkpoints.
- Multi-GPU support is split/EP within one host; it is not a cluster scheduler.
- Benchmarks are author-reported, and model artifacts carry their own licenses
  (for example, the Qwen Community License on Flash-Next).
- The fork diverges from upstream NInfer and from the other forks; compare
  against the commit a report names.

### Infernix

[`Wallawalla47/Infernix`](https://github.com/Wallawalla47/Infernix) — C++/CUDA,
Apache-2.0, one RTX 50-series GPU (tuned on the 5090; also targets the similar
RTX PRO 6000 Blackwell). Grew from a NInfer fork into its own engine; it reads
NInfer's `.ninfer` artifacts as well as its own `.infernix` files. Windows
first, with native builds, a release zip, and a WebUI launcher; Linux and WSL2
are supported too.

Serves Qwen4-35B-A3B, Qwen3.8-Flash-Next, Qwen3.8-27B, Qwen3.6,
Ornith-1.5-122B, and Inkling 2 Mini. Qwen3.8-Flash-Next keeps experts in pinned
system RAM (with an optional SSD tier), caches hot experts in VRAM, computes
part of each layer's misses on the CPU, and reads its n-gram table from NVMe;
Qwen4 and the 27B can run fully resident.

Strengths:

- **A prefix cache built for Qwen's linear-attention layers**: KV cached by
  content in 64-token blocks, snapshots of the recurrent state at the points
  that get reused, and three tiers — GPU, host RAM, and a file that survives a
  restart. In its own agentic replay this is what most of the time-to-first-token
  gap comes from, and it is the piece such comparisons usually turn on.
- **Four speculative routes in one engine**: MTP, DFlash, DFlash2, and n-gram
  copy drafting, all with exact sampling; `--spec auto` and `--draft-tokens
  auto` choose per model.
- **Many KV formats**, including rotated INT8, `vq2`/`k4v2`, and `bf16p` (BF16
  packed losslessly into about 12 bits a value), plus persistent prefix caches.
- **Agent-facing correctness work, not just API shape**: recovery of broken XML
  tool calls and of calls stranded in unclosed thinking, JSON Schema / GBNF /
  regex constrained decoding, thinking budgets with a repetition guard, and
  `/v1/decide` reading answers off token probabilities.
- **Runtime extras**: LoRA adapters, dynamic refusal ablation for Inkling 2 Mini
  and Qwen4-35B-A3B, and looped recurrent-depth adapters for Qwen3.8-27B,
  Qwen4-35B-A3B, and Qwen3.8-Flash-Next.
- **A Windows-first launcher and API surface**: download/configure/load models,
  live stats, and OpenAI- plus Anthropic-compatible endpoints; Linux builds from
  source.
- **A stated measurement basis.** Its comparisons run on one Windows 11 machine
  and record each engine's recommended settings and drafter.

Limits that matter for comparison:

- It targets one RTX 50-series GPU; the README describes no multi-GPU path.
- The model set is the six listed models; broader support is not claimed.
- Some models need substantial host RAM or NVMe for experts and n-gram tables,
  and artifacts are Infernix-specific conversions.
- Windows is the primary tested platform; Linux/WSL2 support is present but
  secondary.
- **A stated provenance.** The project says everything added since the NInfer
  fork, including most of its README, was written with AI assistance and that
  this is hobby development. That belongs beside any claim taken from it.
- Its ratios against Strata and NInfer come from one machine over a PCIe Gen5
  x8 link, where expert-cache misses cross PCIe on every token. A wider link
  moves the offloaded rows.

### Hyperflare (Flare)

[`NVIDIA/hyperflare-inference`](https://github.com/NVIDIA/hyperflare-inference) —
an NVIDIA research prototype, Apache-2.0. The project is split in two: Ignition,
a Python preparation library, loads checkpoints, autotunes FlashInfer/b12x
kernels, compiles complete forwards, captures CUDA graphs, and exports a runtime
core; Helios, a Rust runtime, serves that core without Python, runtime
compilation, or steady-state GPU allocation. Official model recipes live in a
separate repository,
[`local-inference-lab/hyperflare-recipes`](https://github.com/local-inference-lab/hyperflare-recipes).

Targets SM103, SM120 and SM121 — Blackwell-generation parts — with SM120
covering desktop Blackwell cards such as the RTX 50 series and SM121 the GB10
in DGX Spark and RTX Spark N1X. A core is tied to its architecture, GPU count,
tensor-parallel size and declared capacities, and preparation must run against
the same hardware class: an SM120 core does not satisfy SM121.

The model surface is a recipe list rather than a general loader: Qwen3.8
Flash-Next and Qwen3.8-27B, DeepSeek V4 and V4.1, GLM 5.3, Kimi K3/K3.1,
MiniMax M3.1, MiMo V2.6, Step-5, Inkling 2, Gemma 4, Nemotron and Muse Spark.
It loads its own `.safetensors` runtime core, signed and publisher-trusted,
built from NVIDIA's NVFP4/QAD checkpoints rather than GGUF or EXL3. Distribution
is source plus prebuilt `flare` binaries for Linux and Windows on x86-64 and
ARM64, a Dockerfile, and a Windows desktop client.

Strengths:

- **The preparation/serving split is the product.** Tuning, compilation and
  graph capture happen once at export; the serving process is a small Rust
  runtime that never calls back into Python and allocates no GPU storage in
  steady state. Requests outside the prepared capacities fail admission rather
  than falling onto a slow path.
- **Conversation state is an explicit contract.** KV pages, recurrent matrices,
  selector keys, convolution and n-gram histories and saved hidden state belong
  to a declared checkpoint, so prefix reuse, branching, speculative rollback
  and offload preserve the whole state rather than just token positions.
- **Tiered prefix cache with a shared manager.** Host-memory and disk stores use
  the same checkpoint interface, and the Selene manager lets independent Flare
  instances share records through their own service.
- **Multi-host tensor parallelism is in scope.** Two to four DGX Sparks can
  serve one model over their ConnectX-7 ports with a prepared RoCE collective;
  Orbit places cores and supervises ranks across the hosts. Single-host TP runs
  every rank in one process.
- **Agent-workload behavior is implemented in the runtime**, including tool
  result append to an existing conversation, shared-prefix branches, image
  inputs, and MTP or DFlash2 speculation.

Limits that matter for comparison:

- It is a research prototype and, in its own terms, not a vLLM replacement.
  Model and hardware coverage are deliberately narrow.
- There is no interchangeable compute backend, no CPU path, and no eager
  serving fallback. `debug-serve` is diagnostic only and explicitly not for
  performance comparisons.
- Changing prepared kernels or capacities requires a new export, and the
  preparation toolchain (CUDA PyTorch, FlashInfer, b12x) is a real installation,
  not a single binary. The prebuilt binaries serve cores; they do not make them.
- Multi-host mode is tensor parallelism over NVIDIA's own collective, not
  general cluster orchestration or elasticity.
- On DGX Spark, host memory and GPU memory are one physical budget, so a
  host-side cache tier buys no extra capacity there.

### CapyFlash

[`ValerioDolci/capy-flash`](https://github.com/ValerioDolci/capy-flash) — C++,
Apache-2.0, built for RTX 50-series cards (`sm_120`) with 16 GB of VRAM, one or
two of them. Linux x86_64 is the tested target; WSL2 and Windows-with-Docker
are used, and a community native-Windows port exists but is not in the
releases. Status v0.18.0.

An inference server for five models on hardware that should not fit them:
Qwen3.8-Flash-Next, Qwen3.8-27B, Qwen4-35B-A3B, Inkling 2 Mini, and NemoChonk
Nano (Mistral 5 Nano). Flash-Next and NemoChonk keep routed experts that do
not fit in VRAM in host RAM and compute them on the CPU; Qwen4 and Inkling run
resident across two cards; the 27B is dense and runs on one or two. It was
`ninfer-tp2`, the two-GPU tensor-parallel fork of
[`Neroued/ninfer`](https://github.com/Neroued/ninfer), until v0.5.0.

Strengths:

- **Five models on consumer 16 GB cards.** One card covers the 3-bit 27B; one or
  two cover Flash-Next; two cover Qwen4, Inkling 2 Mini, and NemoChonk Nano,
  with startup checks that refuse with actual numbers when the machine cannot
  hold a model.
- **Agent-first serving, not just an API.** Prefix cache across turns, idle
  conversations moved to RAM and optionally to disk instead of recomputed, KV
  in RAM for long contexts, and an expert cache that follows the conversation.
  It speaks Chat Completions, Responses, and Anthropic Messages.
- **Tuned profiles instead of flag archaeology.** `--model` rows in the
  installer and per-model launchers expand to tested configurations, with
  `--spec auto` choosing a drafter for Inkling and MTP for NemoChonk.
- **An installer that diagnoses the host** — GPUs, driver, AVX2/AVX-512, RAM,
  disk — before it downloads a release and one model repository.
- **A stated measurement boundary.** Its README separates author-measured numbers
  from user reports, states quality costs (for example, Qwen4's KL 0.095 against
  BF16), and notes that expert placement makes output timing-dependent.

Limits that matter for comparison:

- NVIDIA only, specifically `sm_120` with CUDA 13.1. Linux x86_64 is primary;
  native Windows is a community port, not a release target.
- Host-RAM requirements are large for the offloaded models: Flash-Next needs
  64-96 GB of RAM and NemoChonk Nano about 96 GB with AVX2 or AVX-512.
- Qwen4-35B-A3B needs two 16 GB cards and runs only at `--tp 2`; Inkling 2 Mini
  also needs two cards. Qwen4's quantized experts reduce precision against the
  BF16 release.
- Decode of the offloaded MoEs is bound by host-RAM bandwidth and CPU speed,
  which is a different bottleneck from a fully resident engine.
- It is a fork of a fork, with prior TP2 work recorded in `NOTICE`. Upstream is
  `Neroued/ninfer`, not this tree.

### Seppia

[`sfumato-ai/seppia`](https://github.com/sfumato-ai/seppia) — single-binary
C++20/CUDA with no Python or PyTorch runtime, licensed under BUSL-1.1
(converting to Apache-2.0 after four years; free below $1M revenue/funding,
with commercial licenses above that and for hosted APIs). Prebuilt Linux and
Windows releases target RTX 3090 (`sm_86`), RTX 4090 (`sm_89`), and Blackwell
(`sm_120`/`sm_120a`).

Serves Qwen4-35B-A3B (ModelOpt NVFP4, official FP8, GGUF, safetensors, EXL3)
and Inkling-2-Mini (NVFP4 + MXFP8), with DFlash2, DSpark, MTP, and suffix
drafting. The server exposes OpenAI Chat/Responses, Anthropic Messages,
Prometheus metrics, an admin endpoint, and a built-in chat UI.

Strengths:

- **Zero runtime dependencies and a single binary**, with CUDA graphs and a
decode mega-graph; the project reports zero register spills across the three
GPU families.
- **Expert LRU spill for 12/16 GB cards.** `--vram-budget auto` keeps excess
MoE experts in pinned host RAM behind an in-graph GPU LRU cache, with bit-exact
logits.
- **KV quantization and tiering**, including `seal2`, `int8`, and L1/L2/L3
host/disk tiers, for long contexts and concurrent sessions.
- **A narrow, deep model surface**: two model families with native kernels and
per-model drafters rather than a general GGUF loader.

Limits that matter for comparison:

- BUSL-1.1 is source-available, not OSI open source; hosted API use and
companies above the revenue threshold need a commercial license.
- Two model families and specific GPU targets; other GPUs are not claimed.
- The GPU expert cache and PLE table pin roughly 16 GiB of host RAM (32+ GiB
system RAM recommended on Linux, 48-64 GiB on Windows).
- Performance tables are author-reported and measured on named cards and
configurations.

### FreeToken

[`FlashML-org/FreeToken`](https://github.com/FlashML-org/FreeToken) — Apache-2.0,
a Python package with acceleration extras, a Windows/Linux desktop app, and
source builds. Targets NVIDIA RTX 30, 40, and 50 series GPUs; AMD ROCm support
is a work in progress.

An edge-native MoE serving engine for frontier open-weight models such as
DeepSeek-V4-Flash, Qwen3.6-35B-A3B, and GLM-5.2, supporting MXFP4, NVFP4, FP8,
BF16, and GGUF checkpoints. It exposes OpenAI- and Anthropic-compatible APIs
for coding agents such as Codex, Claude Code, and OpenCode.

Strengths:

- **Bandwidth-adaptive CPU-GPU co-execution** (`q*` policy), full-layer
double-buffered prefill streaming, a global LRU expert cache, CUDA-graph-
compatible execution, and its own FTW weight format.
- **Semantic anchor checkpoints** for recurrent state and KV caches, so agent
context edits (tool calls, thinking blocks) avoid recomputing unchanged
context.
- **Elastic VRAM management**: expert-cache and KV memory are reallocated at
runtime without restarting the engine or reloading weights.
- **A published paper and desktop app**, lowering the setup burden for consumer
machines.

Limits that matter for comparison:

- MoE-focused; dense models are not the design center.
- Model and quant support is a curated list rather than an arbitrary loader,
and AMD ROCm is not yet production-ready.
- The runtime is Python with CUDA extensions; the desktop app is the supported
packaging path, with CLI and source builds as alternatives.
- Benchmarks come from the project and paper and have not been reproduced here.

### qwen38-megakernel

[`cutlerbenjamin1-cmd/qwen38-megakernel`](https://github.com/cutlerbenjamin1-cmd/qwen38-megakernel)
— AGPL-3.0, a CUDA C++ engine and server built for one model: Qwen3.8-27B on
one 24 GB NVIDIA Ampere-or-newer GPU (tuned on an RTX 3090; 40-series builds
run but are untested). Prebuilt Windows and Linux packages; source builds use
CUDA 13.2, llama.cpp v1.0.0's tokenizer/image libraries, and Python 3.10+.

Strengths:

- **Full 262K context on a 24 GB card.** Low-bit KV presets keep older K/V at
  5-6 bits while the newest 2,561-3,200 positions stay in a q8_0 ring; the
  q8_0 preset keeps 120K context with exact output.
- **Bit-exact output.** Greedy output is identical at 0 drafts or 7, from a
  cached, edited, or resumed conversation, and between Windows and Linux.
- **Conversation cache and parking** across follow-ups, edits, and agent
  sessions; OpenAI, Anthropic, and Responses APIs; CPU-encoded images/video;
  multi-agent slots (`--agents`).
- **MTP speculation** up to 7 drafts per step (15 with an opt-in deep-pass
  build) and prebuilt packages for both OSes.

Limits that matter for comparison:

- One model and one GPU. Requires at least 80 SMs for more than four drafts or
  multi-agent slots (50 SMs for up to four drafts); 40-series cards are
  untested.
- Low-bit KV presets change replies relative to q8_0; deep-pass and L2 tuning
  are opt-in source builds, not regular releases.
- CUDA 13.2 and ~22 GiB free RAM for compilation; runtime needs page-locked
  host memory for parked conversations.
- AGPL-3.0, and benchmarks are author-reported.

### Penny Royal

[`jpezzulli/pennyroyal`](https://github.com/jpezzulli/pennyroyal) — Apache-2.0
SGLang-derived source (model checkpoints keep their own licenses), targeting
one NVIDIA RTX PRO 6000 Blackwell 96 GB (`sm_120`). Docker and native launchers
are provided; a two-GPU recipe is documented and has community TP2 test
reports.

Serves Qwen3.8-Flash-Next in NVIDIA's ModelOpt NVFP4 checkpoint layout, using
the model's native NEXTN prediction head and FR-Spec. Each request can use up
to 524,288 tokens of context, with HiCache and NIXL persisting history across
restarts.

Strengths:

- **Long-context, persistent agent serving.** HiCache/NIXL restores KV and
  Mamba states after a restart; packed FP8 expert scales (lossless) made room
  for 17.75% more GPU KV cache in 3.2.1.
- **Qualification gates.** Releases ship reasoning, tool-calling, vision,
  long-prompt retrieval, cache-recovery, agent-workflow, and container checks.
- **FR-Spec and native NEXTN** with adaptive draft width, six request slots,
  and Mamba slots.
- **Docker, native, and guided-configurator paths**, plus a prebuilt image for
  the single-GPU RTX PRO 6000 recipe.

Limits that matter for comparison:

- One model and one checkpoint format: distributed Qwen3.8-Flash-Next ModelOpt
  NVFP4 files; user-repacked checkpoints are unsupported.
- One RTX PRO 6000 is the primary qualified target; the two-GPU launch
  configuration was CPU-checked, with community tests on real pairs.
- SGLang-derived build and configuration complexity; model weights keep their
  own license.
- Benchmarks and qualification results are project-reported.

### Hyperburst

[`aiueo52/sglang-rtxpro6000`](https://github.com/aiueo52/sglang-rtxpro6000)
(branch `flash-next-fast`) — Apache-2.0 fork built on
[`jpezzulli/sglang-rtxpro6000`](https://github.com/jpezzulli/sglang-rtxpro6000),
targeting one NVIDIA RTX PRO 6000 Blackwell Max-Q (96 GB, 300-325 W). Other
`sm_120` GPUs are untested.

An editioned SM120 optimization stack for Qwen3.8-Flash-Next NVFP4, with
`normal` (strict lossless baseline), `super`, `hyper`, `hyperpro`, `hyperloop`,
and experimental `minigun`/`minigun32` high-concurrency editions. It publishes
its own MTP H4 head and HyperLoop recurrent-depth adapters, and serves an
OpenAI-compatible API.

Strengths:

- **Explicit quality/speed editions.** `normal` keeps approximate kernels off
  and preserves needle tests; `hyper`/`hyperpro` enable the aggressive SM120
  kernel stack; `hyperloop` adds looped adapters for shorter thinking.
- **Public artifacts**: MTP H4 head, token maps, HyperLoop adapters, launch
  configs, benchmarks, and a "what did not work" document.
- **Deep SM120 work**: CTA-exit PDL fixes, low-M MoE kernels, packed KV,
  sparse-context prefill, and warm-boot caching.
- **Tool-call and long-context testing**, including a 350/350 tool-call gate
  under `HB_STABLE_TOOLCALL=1`.

Limits that matter for comparison:

- One GPU and one model; ~100 GiB host RAM at default and ~25 minutes for the
  first kernel compile with CUDA 13 and FlashInfer 0.6.17.
- Many editions, flags, and experimental kernels; approximate editions trade
  quality for speed and need per-workload validation.
- Binds to `127.0.0.1` with unauthenticated inference endpoints; do not expose
  without a proxy.
- Benchmarks are author-reported on one RTX PRO 6000 Max-Q.

### Xolotl

[`Indras-Mirror/Xolotl`](https://github.com/Indras-Mirror/Xolotl) — MIT, a
heavily extended fork of Strata whose engine, server, and kernels were merged at
0.1.44.1. NVIDIA only.

Where Strata runs one model family across every consumer vendor, Xolotl points
the same tiered-expert design at the largest models and one vendor:
DeepSeek-V4.1-Flash (1017 and 1214, 552B MoE), Qwen4-35B-A3B,
ERNIE-5.5-Flash, GLM-5.3-Flash (320B MoE), Qwen3.8-Flash-Next, Qwen3.8-27B,
Inkling-2-Mini, Muse Glimmer 30B, Ternary Bonsai 2.5 27B, and LFM3-Omni, on
one 24 GB card plus system RAM and NVMe. Linux is the main target, with
Windows 11 documented for DeepSeek-V4.1; NVIDIA compute capability 7.5+ is
supported. It was Strata-DSV4.1 before the rename.

Strengths:

- **Three explicit memory tiers with prefetch**: hot experts in VRAM, a large
  pinned host arena the GPU reads by DMA, and the remainder on NVMe, with the
  next layer's experts fetched a layer ahead.
- **Its own quantization and format work.** GSQ mixed ternary/2-bit/3-bit
  experts, XQ and trellis-coded XQT files, EXL3 models, an SSD-resident Engram
  lookup table, speculative decoding with exact sampling, and a bit-exact
  4-bit KV cache for 512K context.
- **Per-model engines rather than one generic path.** DeepSeek-V4.1, GLM-5.3,
  ERNIE-5.5-Flash, Inkling-2-Mini, LFM3-Omni, and the dense 27B each carry
  their own quantization and tiering work.
- **Runtime extras without requantizing**: LoRA stacks and tensor overrides,
  looped recurrent-depth adapters, think-less control vectors, and an opt-in
  DeepSeek fast mode that reads a 2-bit copy of the largest experts.
- **Agent-loop behavior that ships**: a conversation pool that resumes from the
  longest matching prefix (images included), batch slots, and exact resume
  inside the park window ring.
- **Horizontal options when one card is not enough**: `--layer-split` across
  cards with a PCIe hand-off, and `--remote-device` for a second card that
  holds extra experts (DeepSeek-V4.1 and ERNIE).
- **A stated measurement basis.** Every number names the one machine, the task
  set, and the server path it came through, and numbers from other hardware are
  labelled as reported rather than reproduced.

Limits that matter for comparison:

- NVIDIA only, compute capability 7.5 and newer, with a per-architecture build
  and CUDA 12/13.
- 24 GB of VRAM is what has been measured. 16 GB is expected to load but is
  untested, and below that it will not run.
- RAM size sets the expert cache size, and the expert cache size sets decode
  speed. The storage tier matters too: NVMe on ext4 or NTFS, not exFAT and not
  a hard drive.
- Research code from one developer, measured on one machine; some files and
  formats are explicitly experimental.
- Under a layer split the engine serves one request at a time, and batch slots
  and the conversation pool are single-card features.

### Basalt

[`jesdga95/basalt`](https://github.com/jesdga95/basalt) — a fork of Strata,
MIT, targeting NVIDIA Blackwell (`sm_120`, and `sm_121` on DGX Spark / RTX
Spark) on Linux and Windows.

A model-specific engine for a curated set of 11 checkpoints — Qwen3.8-Flash-Next,
DeepSeek-V4.1-Flash, Qwen3.8-27B, Qwen4-35B-A3B, Qwen3.6-35B-A3B, Hy4-flash,
Inkling 2 Mini, ERNIE-5.5-Flash, Gemma 4, GLM-5.3-Flash, and Mistral 5 Nano —
with the experts that do not fit in VRAM living in system RAM and, optionally,
on more GPUs. It packages each model as one `.basalt` file — weights, tokenizer,
drafter, expert profile, and vision projector where applicable — and ships packs
built from NVIDIA's NVFP4 experts, unsloth's UD GGUFs, and ISTA-DASLab's
GSQ-RCO quants. Linux x64 and Windows x64 cover Blackwell `sm_120`; Linux Arm64
(DGX Spark / GB10) and Windows on Arm (RTX Spark N1X) cover `sm_121`.

Strengths:

- **Several multi-GPU modes, not one.** `peer` uses extra cards as expert
  tiers, `split` divides layers across cards, and the server supports a KV
  `pool` mode. Older Ada/Ampere cards (`sm_89`/`sm_86`/`sm_80`) can serve as
  peer cards in builds that opt in with `-DPEER_ADA=ON` or
  `-DPEER_AMPERE=ON`.
- **One-file model packs with a documented layout**, so what runs is a single
  artifact rather than a directory of shards plus sidecars.
- **Quality measured per pack against Q8_0**, so the trade between an NVFP4, a
  `UD-Q4_K_XL`, and an `IQ3_S` pack is stated rather than implied.
- **`basalt-probe` measures the machine** — including its cold decode speed —
  and suggests configuration values, so the tiering knobs start from a
  measurement instead of a guess.
- **It carries forward Strata's kernel base**, with ggml/llama.cpp
  quantization formats and kernels extracted into its own tree.

Limits that matter for comparison:

- The model surface is the `.basalt` packs, not arbitrary checkpoints;
  Blackwell main cards only — compute capability 12.0, or 12.1 on DGX Spark /
  RTX Spark — with CUDA 13. Older cards are peer-only, not main cards.
- Windows quality and headline benchmarks are not measured; Windows on Arm
  requires CUDA 13.4+ and a recent driver, and the prebuilt Linux archives need
  glibc 2.38 / GCC 13.
- A fork of Strata: it inherits that engine's structure, while its model file,
  packs, and probe are its own. A fix in one tree does not imply the other.
- Its own contribution page asks for spare compute to test on, and community
  comparisons show pack-dependent quality against official checkpoints.

### MegaCapybara

[`perkel666/MegaCapybara`](https://github.com/perkel666/MegaCapybara) — MIT,
prebuilt Windows 11 and Linux binaries for one RTX 5090. The repository carries
documentation, the launcher's explanations and releases; the kernels ship as
binaries.

Serves Qwen3.8-27B and Qwen3.8-Flash-Next from its own MXFP4 and MXFP6
conversions, and treats a team of coding agents as the workload rather than a
single chat.

Strengths:

- **Weight formats chosen for the card.** MXFP4 and MXFP6 are computed natively
  by the 5090's tensor cores, so a step is close to one pass over the weights —
  the roofline argument that applies to any card, applied here through the
  weight format.
- **Multi-agent serving is the design.** One shared pool of 512-token pages
  instead of per-agent fixed slots; eviction that orders candidates by whether a
  waiting request needs them; preemption by swapping the youngest conversation
  to RAM with exact resume; chunked prefill so a 100K-token prompt does not
  stall agents that are decoding; and drafts from several conversations
  verified in one pass.
- **A launcher that prices settings before load.** Each model file carries
  measured top-1 agreement against the original weights, and the launcher totals
  accuracy, speed and memory for the combination chosen.
- Prefix reuse across VRAM, RAM and disk tiers, with the return cost stated per
  tier.

Limits that matter for comparison:

- One card. `sm_120a` and FP4/FP6 tensor cores are the target; nothing else is
  claimed.
- The model surface is its own Hugging Face conversions, and its accuracy
  figures are its own top-1 measurement rather than an independent eval.
- No source in the repository, so a kernel cannot be read, ported or checked; a
  third party has begun a C++/CUDA reconstruction
  ([Decapybara](https://github.com/giveen/Decapybara), below) for that reason.
- Windows and Linux only.

### Decapybara

[`giveen/Decapybara`](https://github.com/giveen/Decapybara) — C++20 and CUDA, no
license file, Linux x86_64, targeting the same model and card as MegaCapybara
(Qwen3.8-27B on an RTX 5090).

A third-party reconstruction of MegaCapybara's server and kernel suite, written
against that project's public documentation because its source is not published.
It is the only readable account of how that engine is put together.

What it covers, following the shape of the original's documentation: a
persistent single-launch decode megakernel, NVFP4/MXFP8 block GEMV,
FlashAttention prefill with KV dequantization, DeltaNet linear-attention state
updates, MTP vocabulary slicing with a DFlash probability-tree drafter, top-8
MoE routing, MXFP8 activation quantization, VRAM-to-pinned-RAM-to-disk KV
paging, and a launcher that estimates capacity and pairs a drafter. It reads
MegaCapybara's own `.mcapy` container format.

Limits that matter for comparison:

- **It is not MegaCapybara, and nothing published shows it reproduces it.** No
  tests and no parity results against the original's outputs, over roughly 73 KB
  of source in 35 files: a reconstruction of the architecture, not evidence that
  the architecture works.
- No license file, so the terms for reading or reusing the code are unstated.
- A single contributor's project, started in October 2026.
- Its value here is as documentation of a closed binary's structure. Treat any
  technique taken from it as an unverified lead.

### SparkInfer

[`gittensor-ai-lab/sparkinfer`](https://github.com/gittensor-ai-lab/sparkinfer)
— C++/CUDA, MIT, Blackwell (`sm_120`), a 2.5 MB binary distributed as a
container image.

Optimizes a deliberately short model list — Qwen3.8-27B NVFP4 is the headline
checkpoint, with an Unsloth NVFP4 variant and a Swift fine-tune also supported —
and is unusual in how it decides what counts as an improvement. Serves text,
images, and video; a 32 GB card fits the full 262K context (131K default).

Strengths:

- **An automated eval scores every pull request** on a pinned RTX 5090 and
  regenerates the published table from that run, with a separate no-regression
  guard on a second checkpoint so an optimization cannot win by making the other
  one worse.
- **Speculation with an explicit degradation path.** Up to eight concurrent
  requests speculate together; at higher concurrency the drafter's memory steps
  aside because it cannot be used; requests with tools, `response_format`,
  vision, penalties, logit bias or logprobs take the ordinary path; and a
  request that outruns the drafter's 16,384-position window ends speculation for
  its group rather than silently changing what is served. DFlash2 is the
  default drafter; DSpark is an alternative.
- **Attested artifacts.** `gh attestation verify` against the image digest, and
  an in-house ModelOpt quantization recipe published with the checkpoint.
- Four API surfaces (OpenAI, Anthropic Messages, Ollama, LM Studio) behind one
  endpoint, with images and video inputs.

Limits that matter for comparison:

- Blackwell (`sm_120`) only, container-first, with a fixed checkpoint layout and
  no multi-GPU path.
- The optimized model list is short by design; breadth is not the goal.
- A 32 GB card is needed for the full 262K context; at that size concurrent
  batching is limited, and the default 131K context trades length for drafter
  headroom.
- In-house quantization means the artifacts are its own conversions, so a
  same-weights comparison against a GGUF engine needs care.
- Development is competition-driven: the eval bot optimizes what it scores, and
  a property that is not scored will not be defended.

### tqLLM

[`turbo-tan/tqllm`](https://github.com/turbo-tan/tqllm) — C++/CUDA, Apache-2.0,
Linux with an NVIDIA GPU (RTX 30 or newer with 24 GB, or a GB10).

An engine with its own weight format (TurboQuant TQ3/TQ4) that targets the
small-VRAM end: a 27B in 3 bits, and Qwen3.8-Flash-Next on a single RTX 3090
with 64 GB of host RAM.

Strengths:

- **A quantization format with a documented contract.** TQ3, TQ4 and the
  compatible formats are specified in `docs/reference/formats.md`, with the
  loader's acceptance rules rather than a naming convention.
- **Observability in the same process.** A monitor on the API port shows prefill
  and output rates per request, with no extra service, second port or frontend
  build.
- **Comparisons against a named peer on the same machine, card, file and
  session**, with the method in `docs/BENCHMARKS.md` — the shape an external row
  needs before it can be reproduced here.
- Long-context cache (TqCache), DFlash2 and MTP drafters, and up to eight
  concurrent users with the same output as a single user.

Limits that matter for comparison:

- Linux and NVIDIA only. There is no ROCm path.
- It loads supported Qwen GGUFs and TurboQuant formats, not arbitrary GGUF.
- The 24 GB floor for the 27B and the host-RAM requirement for Flash-Next are
  hard preconditions, not recommendations.
- One maintainer, community-funded.

### fngine

[`satellitedown/fngine`](https://github.com/satellitedown/fngine) — C++20/CUDA,
Apache-2.0, Linux x86_64 on one RTX 5090 (`sm_120a`) with about 60 GiB of host
RAM and an AVX-512 CPU tier.

One model (Qwen3.8-Flash-Next, `qwen4_exp`), one machine, and a pack format
built around keeping the routed experts in the IQ formats they were published
in.

Strengths:

- **No requantization of the experts.** Routed experts keep their native GSQ-RCO
  IQ bytes, dense weights are FP8-row derived from BF16, the n-gram table is
  page-packed on NVMe, and the MTP experts stay resident.
- **Routing profiles as pack data.** Prefill and decode routing counts are
  collected once and shipped in the pack to rank expert placement, and a draft
  vocabulary trims the drafter's `lm_head` rows — with drafts verified exactly,
  so the vocabulary changes acceptance and never output.
- **It states its own gate.** The README records which HF-reference numerical
  thresholds are not met, what was verified instead, and the PCIe link width
  observed on the target box, rather than reporting a green run.
- An optional pack-level ablation manifest (FP32 refusal directions applied at
  load) shows the pack format carrying more than weights.

Limits that matter for comparison:

- One model on one card, with a required AVX-512 CPU and a specific host-RAM
  budget.
- Building a pack needs the upstream GGUF shards, the BF16 weights, and an
  expensive golden/reference pass.
- The original numerical thresholds are not all met; the project says so.
- The installer path pins a build to one published pack.

### FastLocalExperts

[`sirfyyn/FastLocalExperts`](https://github.com/sirfyyn/FastLocalExperts) — MIT,
a llama.cpp fork with two separate lines: a **dense** line for Qwen4-35B-A3B
on 16-32 GB cards and an **moe** line for very large MoEs on one 32 GB GPU
plus 120 GB of RAM (Qwen3.8-Flash-Next and DeepSeek-V4.1-Flash 763B).

Splits a large MoE along the expert boundary: attention, shared weights, KV
cache and a hot-expert cache on the GPU, the remaining routed experts computed
on the CPU, and the model's own MTP or DSpark drafter. FLE Link installs the
engine, fetches a model, and serves OpenAI- and Anthropic-compatible APIs in
one command.

Strengths:

- **A measured technical report, not a README table.** Paired brackets with
  bootstrap intervals, a stated drift bound between reference runs, and a
  section on what did not work.
- **The split is documented as a decision**, including the expert-cache byte
  budget, overlap of GPU cache hits with CPU misses, and why a llama.cpp fork
  was the cheaper route than a new engine.
- **Quality is checked against the format it replaces**: KL divergence against
  BF16 within the noise of a larger IQ4_XS file, plus benchmark scores reported
  beside the model card's own.
- **A dense Qwen4 line** that reaches 16-32 GB cards with its own MTP head and
  tuning, separate from the MoE line.
- It reports where it loses: prefill is slower than upstream llama.cpp.

Limits that matter for comparison:

- Built and measured on one machine (Ryzen 9 9950X3D, 120 GB DDR5, RTX PRO 4500
  32 GB, Linux); the author says explicitly that it is not a general system.
- The two lines do not share code and each tracks its own llama.cpp base, so
  features and fixes do not transfer automatically.
- Inherits llama.cpp's surface, build and upstream drift.
- Prefill is the acknowledged weak point of the MoE line, which matters for
  agent workloads.
- The speed series used an internal retrained MTP head; the published head
  differs, and that is disclosed rather than smoothed over.

### lean-qwenflash

[`MaxDevv/lean-qwenflash`](https://github.com/MaxDevv/lean-qwenflash) — Python on
a vendored ExLlamaV3 fork, no license stated, Linux x86_64 on one NVIDIA card
with 16 GB of VRAM and a fast NVMe. The headline configuration is an RTX 4090
capped at 16 GB of VRAM and 8 GB of host RAM.

Qwen3.8-Flash-Next (125B MoE, 512 experts, 3.05 bpw EXL3) at its full 262k
context, with the host-RAM budget as the design constraint rather than VRAM.
Uncached experts are read from an NVMe expert store straight into a bounded GPU
cache with `O_DIRECT`, and the 51B-parameter n-gram embedding table (32 GB) is
streamed from disk the same way, so what stays resident is the attention mixers,
the DeltaNet state, the routers, the shared experts, the output head and the KV
cache.

Strengths:

- **Host RAM is the target, not the spillover.** The whole model runs at 8 GB of
  system RAM and 16 GB of VRAM, where several sibling Flash-Next engines ask for
  60 GB or more of host RAM.
- **All expert math stays on the GPU.** A cache miss streams the expert over PCIe
  into the compute stream instead of falling back to a CPU tier, which sidesteps
  the host-DRAM bandwidth ceiling the CPU-offload engines are built around.
- **Prefix caching for recurrent state.** DeltaNet state checkpoints are saved
  beside the KV cache, so a cached follow-up turn starts decoding instead of
  replaying the conversation.
- **A thin layer over a known base.** The server and the offload path sit on
  ExLlamaV3's loader and kernels and were adapted from `sybil-solutions`'
  GLM-5.3-Flash offloader, so the same approach already covers a second model
  family.

Limits that matter for comparison:

- One model on one card, from one named EXL3 checkpoint; the expert store and the
  n-gram table are built by its own packing scripts.
- No license file in the repository. The vendored ExLlamaV3 fork is MIT; the
  engine's own terms are unstated.
- Python and Torch at the server layer, over native offload extensions compiled
  from source, with a CUDA-only path. There is no ROCm build and no CPU
  fallback.
- A fast NVMe is a precondition, not a tuning option. The project's own to-do
  lists 12 GB and 8 GB cards, and the 24 GB and 32 GB cards, as untested.

### ink4060ti

[`leochencipher/ink4060ti`](https://github.com/leochencipher/ink4060ti) —
from-scratch C++20/CUDA, Apache-2.0, Windows x64 only. Targets the 16 GB RTX
4060 Ti (`sm_89`) and RTX 5060 Ti (`sm_120a`), one card.

A single-model engine for Inkling 2 Mini (a 26.4B MoE with vision input and a
DSpark drafter), sized so the model and its KV pool stay in VRAM with no expert
spill to host memory. The install story is the inverse of most engines on this
page: a ~5.6 MB release zip, and a launch script that downloads the ~13.7 GB
`.ik4060` weight pack with resume and a pinned SHA-256, then starts a local web
UI. No CUDA Toolkit, Python, or VC++ redistributable is required — only a
recent NVIDIA driver. The server speaks the OpenAI and Anthropic protocols, so
coding agents point at it directly.

Strengths:

- **Residency as the design constraint.** The quantization plan is built
  backward from the 16 GB budget: lossless NVFP4 for the loop-core experts that
  run on every token, 3.25 bpw for the outer experts, Q6/Q8 for dense weights
  and the drafter, BF16/FP32 for embed and vision — with per-tensor-family
  fidelity figures (KL divergence, top-1 agreement, a long-context recall
  check) published against the original weights. It fits a ~204K-token
  full-VRAM context pool with zero expert spill.
- **Adaptive 1-4 way joint DSpark batching** fuses concurrent requests into one
  CUDA graph for drafting and verification, sharing the unembedding and folded
  Markov-head reads across streams.
- **Supply-chain hardening as a stated feature.** The weight file carries
  tensors, numeric config, and the tokenizer only — no chat template and no
  Jinja2 interpreter; the loader rejects trailing bytes and unmapped gaps; chat
  formatting is hardcoded C++.
- **Session caching across three tiers** (VRAM, host RAM, SSD), with prefix
  reuse and SSD-backed restart so an agent session resumes without re-reading
  the prompt.
- Hand-written kernels for both architectures, with the Blackwell FP4 MMA path
  documented against NVIDIA CUTLASS's MMA specifications.

Limits that matter for comparison:

- Windows-only, and two named cards. The `sm_89` path is tested on physical
  hardware; the `sm_120a` path is compiled but untested on a real 5060 Ti, and
  the README flags it experimental with a fallback environment variable.
- One model, quantized by the project from `nokeepai/Inkling-2-Mini-Unbound`.
  It reads no GGUF and serves nothing else.
- Created in November 2026 and fast-moving. Its performance and fidelity
  tables against Strata's quantized profiles are author-reported and
  unreproduced.

### Betelgeuse

[`Betelgeuse-AI/Betelgeuse`](https://github.com/Betelgeuse-AI/Betelgeuse) — MIT,
C++ based on llama.cpp, with Linux x86-64 CUDA SM86 as the validated target
(driver 580+) and Windows GGUF packages. Other llama.cpp backends and generic
GGUF models can run through the generic path, but the Qwen4/Inkling speedups
are NVIDIA-validated with SM86 as the reference.

Runs Qwen4 GGUF models with host-backed NVFP4 KV cache (BasinKV) at up to 512K
context on a 12 GB card, and Inkling 2 Mini natively from its original
mixed-precision safetensors checkpoint without converting or requantizing the
target weights. A generic GGUF path handles other models.

Strengths:

- **BasinKV host-backed NVFP4 KV** plus hot-KV residency, letting a 12 GB card
  hold a 512K-token capacity; validated on an RTX 3060 12 GB with 16 GB RAM.
- **Unified VMM expert addressing** with permanent-plus-dynamic expert banks
  and elastic NVFP4 history with direct-to-host migration.
- **Native Inkling 2 Mini** with original routing and all routed experts
  evaluated, plus optional routing-oracle, MLA, and low-bit DSpark sidecars.
- **Packaged workflow**: installer, `pull`/`run`/`serve`, interactive launch,
  OpenAI-compatible server, and dashboard.

Limits that matter for comparison:

- SM86 is the validated architecture and 12 GB the validated minimum; other
  GPUs and backends use the generic GGUF path.
- 512K is a validated capacity with host-backed KV; populated generation is
  validated to 64K on the reference setup, and populated-context speed scales
  with host bandwidth.
- Native Inkling execution is Linux-only; Windows packages cover GGUF.
- Performance and fidelity figures are author-reported.

### llamAmpere

[`JakeATX/llamAmpere`](https://github.com/JakeATX/llamAmpere) — MIT, a
llama.cpp fork tuned for NVIDIA RTX 30-series (Ampere, `sm_86`) cards from 8 GB
to 24+ GB. Linux tar, Windows zip, Docker image, and source builds; driver
R550+ with a bundled CUDA 12.4 runtime on Windows.

Targets Qwen4-35B-A3B, Inkling 2 Mini, Qwen3.8-27B Swift, DeepSeek-V4.1-Flash,
Qwen3.8-Flash-Next, Gemma 4 31B, and Nanbeige 4.3 3B across GGUF, EXL3, and
EXL3-KFC safetensors checkpoints, with one-flag presets for 8/10/12/16/24 GB
tiers.

Strengths:

- **Ampere-specific kernels and presets** for MoE, attention, and KV, with
  automatic DFlash2/MTP drafting and per-card presets (`--preset auto`).
- **SJ-KVaRN 4-bit KV cache** and Dynamic Tiered KV host-RAM failover, plus a
  bounded hot-expert RAM tier and direct SSD streaming for giant MoEs.
- **Multi-GPU options** over direct PCIe P2P, including two-card expert
  parallelism and per-GPU replicas, with host-staged fallback when P2P is
  unavailable.
- **Native `.safetensors` directory loading** (EXL3/EXL3-KFC), runtime
  `--decensor`, vision via `--mmproj`, and published KLD/top-1 tables.

Limits that matter for comparison:

- The target is RTX 30-series (Ampere); other architectures are not the tuning
  target.
- Model-specific presets, companion files, and a published quant lineup are
  part of the workflow; arbitrary models may not have a tuned preset.
- Published 24 GB speeds come from tensor-unlocked cards; stock GeForce cards
  see lower prefill tensor throughput.
- Giant MoEs need large host RAM and NVMe, and the fork drifts from upstream
  llama.cpp.

## Apple-silicon engines

Unified memory removes the PCIe boundary that shapes the NVIDIA entries, and a
fixed memory budget shared with the OS replaces VRAM as the constraint. Metal is
the only kernel path.

### Splash

[`incoai/splash`](https://github.com/incoai/splash) ·
[inco.ai/blog/splash](https://inco.ai/blog/splash/) — Apache-2.0, Apple silicon
(M3 or newer, macOS 26.4+), installed with Homebrew.

Built around a short model list rather than a model zoo: per-model Metal
kernels, a matching DFlash2 draft, and an automatic memory plan for each
supported model.

Strengths:

- **Format tolerance unusual for a specialized engine.** Unsloth GGUF from 1 to
  8 bits including mixed-precision UD variants, MLX affine 2–8 bit with mxfp4
  and nvfp4, NVFP4 GGUFs, and Ternary Bonsai 2 in PQ2_0 — while refusing an
  all-BF16/F16/F32 file outright instead of half-loading it.
- **Agent-first serving.** OpenAI Chat Completions, Responses and Completions
  plus Anthropic Messages, prefix reuse, automatic batching, a built-in chat
  page, and `splash opencode|claude|codex|hermes|pi` to point an installed agent
  at the server.
- **Memory is planned, not guessed**: context and memory sized up to the model's
  native window, with `--max-memory`, `--max-context`, `--idle-release` and an
  INT8 KV cache by default.
- Its checkpoints are packaged so LM Studio's Bionic runtime can drive the same
  engine.

Limits that matter for comparison:

- Apple silicon only, so it is not a comparison target for a ROCm card; the
  ideas transfer, the kernels do not.
- A narrow model list, and its Hugging Face packages are built for Splash and
  load nowhere else.
- 36 GB of unified memory for the 4-bit examples (24 GB via smaller GGUFs), on
  macOS 26.4 or later.
- No multi-machine or multi-GPU path.

### MTPLX

[`youssofal/MTPLX`](https://github.com/youssofal/MTPLX) ·
[mtplx.com](https://www.mtplx.com/) — Apache-2.0, custom C++/Metal V3 engine
with MLX model packs, Apple silicon M1-M5, macOS 14+, shipped as a Mac app and
as a Homebrew/PyPI CLI.

MTPLX 3.0 removed Python from the decode, draft, and verification loop and
runs Qwen4-35B-A3B, Qwen3.8-Flash-Next, Inkling 2 Mini, Qwen3.8-27B, Ternary
Bonsai 2 27B, Qwen3.6/3.5, and Gemma 4 from its own MLX packs.

Strengths:

- **Lossless by default.** Full-precision KV cache and attention, lossless
  DFlash2 block drafting on Qwen4 and Inkling, and native MTP through exact
  rejection sampling with residual correction at the model's native
  temperature.
- **DFlash2 across M1-M5** for Qwen4-35B-A3B (36 GB+) and Inkling 2 Mini
  (32 GB+), plus Qwen4 vision packs in BF16 for M3-M5 and FP16 for M1/M2.
- **Depth is measured per machine.** The app benchmarks the host and picks the
  decoding depth, and every published row carries a version, a machine and a
  date, with raw logs where they exist.
- **Memory tiers from 8-12 GB upward**: Qwen3.5 4B on small Macs, Ternary
  Bonsai 2 27B at 16 GB+, Qwen4 from 36 GB, and Flash-Next from 96 GB.
- **S-Mode is an explicit opt-in** that trades precision (INT8 prefill/KV,
  wider verify blocks) for speed; vision stays full precision.

Limits that matter for comparison:

- Apple silicon only, macOS 14+; performance figures are mostly M5 Max/Ultra.
- Model support is the published MTPLX pack catalog; a model without MTP or
  DFlash2 support does not get those drafters.
- S-Mode is not lossless, and image requests moved to the compiled verifier
  without the sampled comparison being repeated.
- Redistribution requires an attribution notice; MLX packs remain model-specific.

## Cross-platform engines

Engines built for many vendors at once, where any single device is one
configuration among many. Before crediting a fast kernel to a new approach,
check what one of these already achieves on the same device.

### llama.cpp

[`ggml-org/llama.cpp`](https://github.com/ggml-org/llama.cpp) — C/C++ over
[ggml](https://github.com/ggml-org/ggml), MIT.

The project every other engine here is either a fork of or a reaction to. It
carries 1.5- to 8-bit integer quantization, `llama-server` with an
OpenAI-compatible API and a built-in web UI, GBNF grammars, multimodal input,
and CPU+GPU hybrid inference that splits a model larger than VRAM.

Strengths:

- **Backend coverage nothing else matches**: BLAS, CANN, CUDA, HIP, Hexagon,
  IBM zDNN, MUSA, Metal, OpenCL, RPC, SYCL, Vulkan, WebGPU, ZenDNN, and tuned
  CPU paths for x86 (AVX/AVX-512/AMX), ARM (NEON), and RISC-V.
- **GGUF is defined here.** Model and quantization support lands upstream
  first, so an unusual architecture or a new quant type usually runs here
  before anywhere else.
- **Distribution.** Prebuilt binaries, Docker, a curl installer, and packages
  in every ecosystem that wraps an inference engine.

Limits that matter for comparison:

- Kernels are written for a large device population, so per-device tuning is
  generic by construction. Device-specific work shows up in forks like
  strix-llama.cpp long before — or instead of — landing upstream.
- The AMD HIP path has device-specific failure modes. halo-box's README
  documents an async-execution correctness bug on `gfx1151` where batched
  inference returns badly wrong output unless `HIP_LAUNCH_BLOCKING=1`
  serializes launches.

### Strata

[`Niko1221/Strata`](https://github.com/Niko1221/Strata) — C++, MIT. Runs a
curated set of frontier MoEs — Qwen3.8-Flash-Next, Qwen4-35B-A3B, Hy4-Flash,
Qwen3.6/Ornith, and Inkling 2 Mini — on consumer PCs.

An engine plus a desktop app for large MoE models on hardware that was never
meant to hold them: the hottest experts stay in VRAM, every expert lives in
RAM, and large lookup tables are read from the SSD. It ships as per-backend
installers for Windows, Linux, and macOS alongside a `strata` CLI. Its kernels
build on ggml/llama.cpp's block layouts, codebooks, and MMQ scheduler.
Xolotl, under NVIDIA-focused engines above, is its fork.

Strengths:

- **Hardware breadth that is unusual at this model size**: NVIDIA RTX 20–50,
  AMD RX 6800 and newer plus Radeon AI PRO R9700 and RX 9000, Intel Arc, Apple
  Silicon, and Strix Halo or other unified-memory systems, across Windows,
  Linux, and macOS. Two or three cards of the same make can share a model.
- **One install story per backend.** The app picks an engine for the detected
  card, so a reader needs no toolchain; `strata doctor`, `strata monitor`, and
  `strata update` cover the operational side.
- **Agent setup as a first-class feature.** `strata connect` prints or writes
  the exact settings for OpenCode, Codex CLI, Claude Code, and other harnesses,
  and an MCP server lets an agent install, start, and stop the engine.
- **Three client dialects on one API surface**: OpenAI Chat Completions,
  OpenAI Responses, and Anthropic Messages.
- **A shareable measurement harness.** `BENCH.bat` and `bench.sh` produce a
  report designed to be posted, which is how its community results table is
  built.
- MIT, no account, no telemetry, and nothing leaves the machine except the
  model download and an optional web search.

Limits that matter for comparison:

- Serves one request at a time by default. `--parallel N` exists, but on a small
  card each answer gets slower.
- The model surface is curated: Qwen3.8-Flash-Next, Qwen4-35B-A3B,
  Hy4-Flash, Qwen3.6/Ornith, and Inkling 2 Mini; arbitrary checkpoints are not
  the use case.
- It is an application rather than a library; the documented integration
  surface is HTTP.
- Large downloads and a first start that pages tens of GB into RAM, which can
  make the machine unresponsive for minutes.
- Community reports describe quality/artifact issues on some lower-bit packs
  and pack-dependent quality; macOS support is an unofficial MLX path
  (`strata-mlx`), not the core engine.

### Project Maya

[`mw00/project-maya`](https://github.com/mw00/project-maya) — MIT for the
project, with the Qwen4 and Mistral 5 Nano engines under the Project Maya
Attribution License 1.0 (programs using those engines must display the
applicable attribution notice). Python/C++/ggml-based, with per-model engines,
Linux and Windows (and experimental Apple Silicon/Intel Arc paths).

Runs GLM-5.3 (744B), GLM-5.3-Flash (321B), DeepSeek-V4.1-Flash-1214/1017
(748B), MiniMax-M3.1-Flash (428B), Hy4-Flash (220B), Ling-3.2-air (128B),
Mistral 5 Nano (95B), Inkling 2 Small (594B), Qwen4-35B-A3B, and Inkling 2 Mini,
plus Qwen3.8-Flash-Next GGUF options. Expert tiers span VRAM, pinned RAM,
and NVMe, with a setup script that measures the machine and tunes itself.

Strengths:

- **700B-class MoEs on consumer memory pools.** Supports NVIDIA compute
  capability 7.0+ (V100/RTX 20 and newer) with up to 16 GPUs, AMD RX 7900
  XT/XTX, R9700/RX 9070, Strix/Gorgon Halo, and preview Intel Arc; several
  models run up to eight requests at once.
- **Per-model engines and quantization work**, with FITQ/EXL3/GGUF/Maya tiers,
  calibration, measured quality figures, and a built-in chat, monitor, and
  model manager.
- **OpenAI- and Anthropic-compatible APIs** with tool calls, vision where the
  model supports it, thinking levels, and agent-oriented setups.
- **Packaged setup**: `./setup.sh` or `START-MAYA.bat`, one-command model
  download/build/start, and a diagnostic `--report` command.

Limits that matter for comparison:

- At start the engine pins most free RAM (all but roughly 6 GB) for its expert
  tier, so the machine can be slow or unresponsive for a few minutes.
- Huge downloads and disk footprints (tens to hundreds of GB per model); setup
  and first build take 20-40 minutes.
- Platform breadth is uneven: Pascal, some AMD cards, Intel Arc, and Apple
  Silicon are experimental or preview, and Windows supports a subset of models.
- Per-model engines and mixed licenses complicate redistribution; the model
  list is curated rather than arbitrary GGUF.

### SmallTide

[`raspy135/SmallTide`](https://github.com/raspy135/SmallTide) — MIT, Rust host
with native CUDA and HIP kernels. Targets NVIDIA Ampere and newer
(`sm_80`/`sm_86`/`sm_89`/`sm_120`/`sm_121`, 16 GB+ recommended) and AMD RDNA4
(`gfx1200`/`gfx1201`), on Windows and Linux. Runs Qwen4-35B-A3B, Inkling-2-Mini,
and Mistral 5 Nano from the published Hugging Face checkpoints, packing routed
experts into its own `.stide` store while keeping the original dense weights and
formats.

Strengths:

- **It gives VRAM back while generating.** SmallTide watches OS free VRAM (DXGI
  on Windows, `amdgpu` sysfs on Linux), shrinks its expert pool in place
  mid-decode when another app claims memory, and grows it again when memory is
  freed, with no restart or reload. `SMALLTIDE_VRAM_PRESSURE=0` disables it.
  The README says Mistral 5 Nano has the same logic enabled by default, but it
  has not been measured there yet.
- **Native weights and tiered residency without GGUF conversion.** Dense weights
  stay in the original NVFP4/MXFP8/MXFP4/BF16 shards; experts stream from VRAM to
  RAM and then NVMe through TideLM-style per-layer LRU residency and mapped
  doorbell staging. Qwen4 BF16 checkpoints can be packed to NVFP4 on load, and
  Mistral 5 Nano keeps its native MXFP4 experts, vision tower, and MTP drafter.
- **Live observability and runtime control.** `/expert-map` serves a live
  WebGL/Grid view of token routes, resident experts, inline rescues, and
  background loads; `/v1/tide/stats` exposes hit rates, rescues, skipped weight,
  and VRAM, and `/v1/tide/config` retunes rescue mode, threshold, and auto-gate
  without restarting.
- **Driver-only distribution across NVIDIA and RDNA4 on Windows and Linux.**
  Releases embed compiled CUDA and HIP kernels, and one-line installers
  auto-profile free VRAM, monitor attachment, and RAM; there are also release
  archives, a Linux Docker/Podman container, and a source build. Windows and
  Linux NVIDIA releases need only the standard driver; the AMD Linux tarball
  still needs the HIP runtime (`libamdhip64.so`), or use the turnkey container.
- **Platform-aware memory and I/O.** WDDM-aware VRAM budgeting uses DXGI,
  expert reads use unbuffered I/O (`FILE_FLAG_NO_BUFFERING` on Windows,
  `O_DIRECT` on Linux), and the server ships an OpenAI-compatible API with
  vision, tool calls, and an anti-loop Inkling-2-Mini checkpoint option.

Limits that matter for comparison:

- **Curated model and format surface.** Qwen4-35B-A3B, Inkling-2-Mini, and
  Mistral 5 Nano are the supported models; arbitrary checkpoints and generic
  GGUF loading are not the use case.
- **AMD support is RDNA4-only.** The HIP kernels use RDNA4 WMMA instructions and
  do not support RDNA3 (`gfx1100`, including 7900 XT/XTX and W7900) or older
  cards. NVIDIA requires Ampere (`sm_80`) or newer; Turing and Pascal are not
  supported. Mistral 5 Nano on AMD RDNA4 is smoke-tested only, with no published
  AMD speed numbers.
- **Default threshold rescue is not bit-exact.** Missing experts below the
  routing-weight gate are skipped and the remaining experts renormalized; exact
  execution needs `SMALLTIDE_RESCUE_MODE=exact` with `SMALLTIDE_SPEC=0`, because
  draft-verify passes only rescue in threshold mode. The resident expert set
  changes with traffic, so greedy answers can differ between runs in threshold
  mode.
- **One GPU at a time and concurrency costs.** There is no multi-GPU split;
  concurrent requests share batched rounds, each gets a fraction of
  single-request speed, and speculative decoding is off for those rounds.
- **Operational constraints.** The server has no built-in authentication and
  binds to `127.0.0.1` by default. Some Windows Adrenalin drivers cap WDDM
  resident VRAM near 9–10 GiB on 16 GB cards; use a fixed driver or
  `SMALLTIDE_RESIDENT_CAP=reservation`. Mistral 5 Nano needs about 115 GB free
  disk for the checkpoint plus expert pack.

### PolyStrata

[`simplexai-labs/PolyStrata`](https://github.com/simplexai-labs/PolyStrata) —
MIT (some parts and models carry their own licenses), built on Strata. Windows,
Linux, and macOS; NVIDIA RTX 20+ and AMD RX 6800/6900, RX 7700/7800/7900,
RX 9060/9070, R9700, Strix Halo, and Apple Silicon (beta) depending on model.

Runs 16 models across two engines: Qwen3.8-Flash-Next and Hy4-Flash on Strata's
engines, and Qwen4-35B-A3B plus 13 others (GLM-5.3-Flash, DeepSeek-V4-Flash,
LFM2.5, Flint, Qwen3.6, Groot, Inkling 2 Mini, Clover, Ornith, Gemma 4, Tiel
Coder, MiniCPM-V, Kolibri 1) on PolyStrata's own engine. Targets 8 GB laptop
cards through 32 GB desktop cards, sharing work across VRAM, RAM, and file
cache, and can switch between installed models while the server runs.

Strengths:

- **A broad model roster on 8 GB cards**, with one-click installers that pick a
  fitting quant, AI-guided setup, and an MCP server for agents.
- **OpenAI, Anthropic, and Responses API surfaces** plus a built-in chat page;
  warm start and an optional RAM expert cap reduce memory pressure.
- **Multi-card support** (two or three cards sharing a model) and a benchmark
  command, with community result tables.
- **Recent RAM improvements** stop holding file pages already resident on the
  GPU and let expert memory move into the file cache.

Limits that matter for comparison:

- PolyStrata's own 13-model engine is experimental: it has run on one 32 GB PC,
  with nine smaller models also run on an 8 GB laptop and Groot on an 8 GB RTX
  5060; support varies by model and OS.
- GLM-5.3-Flash and DeepSeek-V4-Flash are Linux-only on this engine; some Mac
  paths are beta, and AMD HIP is source-portable with hardware validation
  pending.
- The first start can freeze the PC while loading a model (wait several
  minutes); large downloads and disk footprints are required.
- It forks Strata's engines, so upstream changes may diverge, and model
  licenses vary (for example, LFM2.5 has a revenue-capped commercial license).

### RustingStrata

[`RustingStudio/RustingStrata`](https://github.com/RustingStudio/RustingStrata)
— pure-Rust GGUF engine under the source-available RustingStrata License 1.0
(free to use, modify, and distribute, including commercial services, provided
the license and original-author credit are kept; the engine itself cannot be
resold). Windows and Linux; CUDA, Vulkan, and experimental HIP backends.

Runs a broad GGUF model list — Qwen3, Qwen3-Next, Qwen3.5/3.6,
Qwen3.8-Flash-Next, Qwen4-35B-A3B, MiniCPM5, Recursive Flint, Gemma 4,
DeepSeek-V4.1-Flash, GLM-5.3-Flash, Hy4-flash, Inkling 2 Mini, Kolibri 1.1,
GigaChat 4, NemoChonk Nano, and Ternary Bonsai 2 — with experts that do not fit
in VRAM computed on the CPU concurrently with GPU work.

Strengths:

- **No ggml or C++ build step**; CUDA kernels compile through NVRTC, Vulkan
  supports Intel Arc and older GPUs, and HIP is available experimentally.
- **CPU-GPU expert overlap**, batched parallel serving (`serve --parallel N`),
  calibration of the fastest settings per machine, and an RPC mode that runs
  early layers on a GPU in another machine.
- **A built-in chat page, OpenAI-compatible server, model downloads, and
  installers** for Windows, Linux, and AUR.
- **Hardware coverage** from Pascal/Volta through Blackwell via CUDA 12.x/13
  and Vulkan 1.3 (Maxwell and older through Vulkan).

Limits that matter for comparison:

- The RustingStrata License is source-available rather than OSI open source
  and forbids reselling the engine itself.
- CUDA 13 dropped Pascal and Volta (use CUDA 12.x), Vulkan requires specific
  driver features, and HIP is experimental.
- One model per server, and the project is new and fast-moving; benchmarks and
  quality checks are author-reported, with MoE decode varying run to run.

### Kyojin

[`Yamz-Labs/kyojin`](https://github.com/Yamz-Labs/kyojin) — MIT, Python built on
ExLlamaV3 for most paths, with native Hy4 GGUF kernels. Runs on AMD Strix Halo
(`gfx1151`, 128 GB, Linux, ROCm 7.0+), NVIDIA RTX 3090 (`sm_80`+, 24 GB), and
Apple M5 Ultra through the separate `kyojin-mac` MLX port.

Publishes per-machine EXL3 packs for GLM-5.3-Flash, Qwen3.8-Flash-Next,
Qwen3.8-27B, DeepSeek-V4.1-Flash (Mac Studio and Strix Halo SSD tier),
MiMo-V2.6-Flash, Flint-40B-A2.5B, and Nanbeige4.3-33B, plus native Hy4-flash
GGUF support with sparse-attention prefill, graph decode, and MTP drafting.
Long-context paths reach 500K tokens on GLM-5.3-Flash and 983K on DeepSeek
V4.1 Flash on a Mac Studio.

Strengths:

- **Quantization is the product.** Published packs are sized to each machine's
  memory, with quality and long-context reports tied to version and hardware.
- **One project across AMD, NVIDIA, and Apple**, with platform-specific
  toolchains and OpenAI-compatible servers.
- **Benchmark transparency** and client smoke gates, plus an opt-in runtime
  refusal hook/uncensor preset that leaves weights untouched.
- **Hy4 native kernels** with Strix Halo tuning and configurable speed levers.

Limits that matter for comparison:

- Separate per-platform toolchains and installs; each run uses one device (one
  Strix Halo, one RTX 3090, or one Mac Studio), not a multi-GPU pool.
- ExLlamaV3/PyTorch remains on the hot path for most models; Hy4 native kernels
  are a separate path.
- Strix Halo requires Linux and ROCm 7; NVIDIA is tested on one 24 GB 3090;
  the 763B model on one 128 GB machine is experimental and slow.
- The first GLM launch tunes kernels for about 10 minutes; the model list is
  the published pack set, and performance figures are author-reported.

### ds4 (DwarfStar)

[`antirez/ds4`](https://github.com/antirez/ds4) — C, MIT. Metal, CUDA, and
ROCm.

A deliberately narrow engine: it runs a short list of large models — DeepSeek
V4 Flash, V4.1 Flash, and V4 PRO, GLM 5.2, 5.3, and 5.3 Flash, and Qwen3.8
Flash Next — and it loads only the GGUF files the project itself produces. It
does not link against ggml, but keeps the GGML authors' copyright notice
because it retains or adapts MIT-licensed quant layouts, tables, CPU quant and
dot logic, and some kernels.

Strengths:

- **Consumer hardware is the target, not a fallback.** A 64–128 GB Mac, a DGX
  Spark, a Strix Halo Framework Desktop, or a set of Ada Lovelace cards.
- **SSD streaming as a supported mode** for models larger than RAM, with Engram
  tables kept on disk in every mode rather than paged in.
- **Multi-machine and multi-GPU options most local engines do not offer**:
  tensor parallelism over RDMA between two 128 GB Macs, pipeline parallelism to
  sum RAM across systems, and multi-GPU CUDA including Ada and L40S, which
  newer-model implementations usually exclude.
- **A native coding agent beside the server.** `ds4-agent` runs inference
  in-process with live model state and the model's own tool format;
  `ds4-server` serves Pi, OpenCode, Codex CLI, and Claude Code, with session KV
  snapshots on disk that avoid rebuilding a prompt.
- **Per-model extras that actually ship**: DSpark and MTP speculation with an
  exact-sampling mode, direction steering, thinking levels, and a `--power`
  dial that trades throughput for sustained GPU load.
- **An embedded capability harness.** `ds4-eval` runs regression suites against
  a real GGUF, so a model and engine change is checked together rather than
  separately.
- **Two disclosures stated up front**: the code is developed with heavy AI-agent
  assistance under human direction, and the project is beta with fast-moving
  behavior.

Limits that matter for comparison:

- Not a general GGUF runner. A model outside its list, or a GGUF it did not
  produce, is not the use case.
- Model support is opportunistic by design; a model can be dropped when a
  better one arrives.
- Backend coverage is uneven across models. V4.1 Flash runs on Metal for text
  and vision, with text also on a DGX Spark, and Qwen3.8 Flash Next is Metal and
  CUDA only.
- The ROCm build is the Strix Halo path (`make strix-halo`). Discrete AMD cards
  are not listed as a target.
- Beta quality, changing quickly, with regressions possible between releases.

### vLLM

[`vllm-project/vllm`](https://github.com/vllm-project/vllm) ·
[docs.vllm.ai](https://docs.vllm.ai/) — Apache-2.0, Python with CUDA and HIP
kernels; NVIDIA, AMD, Intel GPUs and CPUs.

The serving baseline. Most of the vocabulary on this page — paged KV, continuous
batching, prefix caching — either comes from vLLM or was popularized by it.

Strengths:

- **Throughput at scale is the target.** PagedAttention, continuous batching,
  chunked prefill, prefix caching, and piecewise or full CUDA/HIP graphs.
- **Every parallelism axis, plus disaggregation**: tensor, pipeline, data,
  expert and context parallelism, with prefill, decode and encode as separate
  workers.
- **Kernel and quantization breadth**: FlashAttention, FlashInfer, TRTLLM-GEN,
  FlashMLA and Triton attention; CUTLASS, TRTLLM-GEN and CuTeDSL GEMM and MoE;
  FP8, MXFP8, MXFP4, NVFP4, INT8, INT4, GPTQ, AWQ, GGUF, compressed-tensors,
  ModelOpt and TorchAO; speculation through n-gram, suffix, EAGLE and DFlash.
- **A real plugin boundary** for hardware and quantization, which is why the
  RDNA4 forks above exist at all — the alternative is a private tree.
- 200+ architectures, multi-LoRA, structured outputs, and OpenAI, Anthropic and
  gRPC surfaces.

Limits that matter for comparison:

- PyTorch is on the hot path. That is what buys its model breadth, and it is the
  cost a torch-free engine trades away.
- Batch-1 decode is not where it wins; a hand-written single-model engine beats
  it there, which is the premise of the NVIDIA-focused group.
- Consumer RDNA support arrives through forks and plugins rather than upstream.
- Published throughput is configuration-dependent enough that a row is not
  comparable without the exact launch flags.

### SGLang

[`sgl-project/sglang`](https://github.com/sgl-project/sglang) ·
[docs.sglang.io](https://docs.sglang.io/) — Apache-2.0, Python; NVIDIA, AMD
Instinct, Google TPU, Intel, Apple Silicon, Ascend and Moore Threads.

A serving framework built around prefix reuse as the central abstraction, with a
frontend language for constrained generation.

Strengths:

- **The cache is the design.** RadixAttention keeps KV in a radix tree over token
  sequences, which is why shared system prompts and branching tool calls across
  agent sessions are served well rather than as a special case.
- **The program and the scheduler are one artifact.** Structured output,
  branching and control flow are expressed in its frontend instead of bolted on
  as a post-processor.
- **Large-scale and RL workloads**: tensor, expert and data parallelism across
  hosts, disaggregated serving, and rollouts treated as a first-class use.
- Hardware breadth beyond the two GPU vendors, including Apple Silicon through
  Metal/MLX, and image and video diffusion in the same package.

Limits that matter for comparison:

- PyTorch runtime, like vLLM.
- Optimized for many concurrent requests, not a single-user decode path.
- Upstream AMD coverage is Instinct-first; consumer RDNA is a fork story.
- The frontend is an adoption cost: you serve through its programming model
  rather than a plain OpenAI-compatible endpoint.

### ExLlamaV3

[`turboderp-org/exllamav3`](https://github.com/turboderp-org/exllamav3) — MIT,
Python with compiled CUDA/ROCm extensions. Supports NVIDIA Turing (`sm_75`) and
newer on CUDA (Linux/Windows) and AMD RDNA (`gfx10`) and newer on ROCm
(Linux; wave32 kernels, so CDNA/Instinct is unsupported). The recommended
server is [`theroyallab/tabbyAPI`](https://github.com/theroyallab/tabbyAPI/).

The quantization-and-inference library the EXL3 format comes from, and the
quality-per-bit reference that the IQ/GSQ and NVFP4 families are argued against.

Strengths:

- **EXL3, based on QTIP, plus 2–8 bit KV cache quantization**, with the
  quality-versus-bits curve published rather than asserted.
- **Parallelism for consumer hardware**: flexible tensor and expert parallelism,
  and CPU offload with AVX2/AVX512 so a large MoE fits a small card — the same
  problem the Flash-Next engines above solve, approached from the quantization
  side.
- **Continuous dynamic batching, speculative decoding and multimodal support**
  in the library, with a Transformers plugin and broad Hugging Face model
  support.
- **Prebuilt wheels per CUDA/ROCm/Torch version**, plus a documented JIT path.

Limits that matter for comparison:

- AMD support is RDNA only on Linux; CDNA is unsupported, and there is no
  Apple or CPU-only path.
- Torch is a hard dependency with a CUDA/ROCm/Torch version matrix to satisfy.
- The library is not a server, and TabbyAPI has its own release cadence and
  configuration surface.

### TensorFold

[`ashhart/TensorFold`](https://github.com/ashhart/TensorFold) ·
[tensorfold.dev](https://tensorfold.dev/) — Apache-2.0, a Zig binary with
Metal, CUDA, and HIP backends; Apple Silicon, NVIDIA (including GB10), and AMD
ROCm/HIP (R9700 checked), across macOS, Linux, and Windows.

Reads checkpoints, tokenizes requests, and runs kernels directly, with no
Python or MLX at runtime. Serves MLX, Hugging Face, EXL3, NVFP4, and other
checkpoint formats from qualified recipes, with paired Metal/CUDA ranks and a
router for several models behind one address.

Strengths:

- **One Zig binary across three vendor backends**, a rare shape among the
  cross-vendor engines here, with native HIP rather than a Python fallback.
- **Capacity is reported rather than assumed.** `tensorfold info` prints a
  memory floor, `models` lists fitting checkpoints with quality/speed, and
  `--parallel auto` refuses counts it cannot fit.
- **Coding-agent setup built in**: `tensorfold setup` wires Claude Code, Codex,
  Cursor, OpenCode, and Continue, with an MCP server and control vectors.
- **Contributor process and qualification**: agent traffic control, per-platform
  runbooks, a Windows guide, and receipts for many model/hardware pairs.

Limits that matter for comparison:

- The model/backend matrix is uneven. GLM-5.3-Flash is not qualified on a
  single Mac (two M5 Ultras on Metal; 2-3 GB10s on CUDA); DeepSeek checkpoints
  are not served by release CUDA binaries and remain experimental opt-in on
  Metal.
- Hardware-specific recipes and pinned revisions are the supported path;
  arbitrary checkpoints are not.
- Windows uses a build guide rather than the main release archive, and Linux
  CUDA archives need glibc 2.28+ / driver R580+.
- "Living Weights" is experimental, and the tree moves quickly.

### kvmem

[`kvmem/kvmem`](https://github.com/kvmem/kvmem) — Apache-2.0, a KV-memory
layer over PolyStrata, NInfer, Radiance, and llama.cpp rather than an engine of
its own. Windows packages for NVIDIA CUDA and AMD HIP, plus Linux source and
Docker builds; console, chat, and OpenAI/Responses-compatible APIs.

Keeps full native KV history in host RAM (with optional SSD tiering) while
bounding the active GPU working set, and recalls only the history a query
selects.

Strengths:

- **Bounded VRAM with exact history.** Selected KV blocks return to their
  original logical positions, leaving VRAM for MoE experts; the paper and
  benchmarks cover 256K-context Qwen4 and Qwen3.8-27B runs on 6-16 GB cards.
- **Multi-turn and tool state are the contract.** Exact-prefix and checkpoint
  rules are honored per backend, so a tool continuation, edit, or cancellation
  restores state the way that backend would have.
- **Four backends behind one contract**: PolyStrata (Qwen4, Inkling 2 Mini,
  Qwen3.6, Gemma 4), NInfer (Qwen3.5-3.8 dense, Bonsai 2), Radiance (Qwen3.5/3.8
  dense on RDNA4), and llama.cpp (dense/full-attention GGUF).
- **One-click presets, Auto-Vision, agent tool-turn KV refresh**, split
  prefill/KVMem telemetry, and multi-GPU NInfer DFlash2 splitting.

Limits that matter for comparison:

- Not a serving engine; you still run one of the four backends underneath it.
- Backends are pinned to specific versions/patched submodules, and model support
  differs by backend.
- Published packages are primarily Windows; Linux/ROCm paths are source builds,
  and AMD HIP packages are compilation-checked while Qwen4 256K is runtime-
  qualified on NVIDIA. Pascal/GTX 16 support is experimental.
- Actual maximum context depends on available VRAM and host RAM, and model
  weights are supplied separately.

## Multi-GPU and mixed generations

Several engines spread one model across cards. The mechanism decides whether the
cards may differ: a **layer split** (pipeline) gives each card a contiguous block
of layers, so unequal cards work and each keeps its own expert cache; **tensor
parallel** splits every layer, so it needs symmetric shards and in practice
identical cards. *Mixed generation* here means cards of different compute
capabilities — `sm_86` Ampere beside `sm_120` Blackwell — in one run. Two cards
of the same architecture but different models (a 5090 and a 5060 Ti) are not
that case, and several tensor-parallel engines accept the pair.

The AMD entries have their own multi-card paths: Strata's HIP build shares a
model among AMD cards, Lucebox's headline configuration is an R9700 plus a
Strix Halo iGPU, StrixFold spans two Strix Halo boxes over USB4 or RDMA, and
Gufo can pair two Strix Halo machines over USB4 for two documented models.

| Engine | How it spreads a model | Mixed NVIDIA generations |
| --- | --- | --- |
| llama.cpp | Layer split by default (`--split-mode layer`), with `-ts` proportions per card; `tensor` is experimental | Yes, if the build carries kernels for both architectures. A native build compiles for the cards present at build time; otherwise set `CMAKE_CUDA_ARCHITECTURES`. |
| QEngine | Tensor parallelism, expert distribution, and mixed replicas (two-card engine plus one-card engine) on RTX 30/40/50 cards | RTX 3090 is the tuning target; mixed-generation combinations are not documented as qualified. |
| Strata | Layer split with Main and Helper roles; the faster card runs the last stage | Yes. Its installer recommends an RTX 5080 + RTX 3090 pair, and orders cards by measured speed rather than by model. |
| Xolotl | The same layer split, with a per-GPU expert cache, an optional head device and `--remote-device` | Yes, with the same recommendation: newest generation as Main, older card as Helper. |
| ds4 | Complete layers per device with a per-device VRAM budget (`--gpu-vram auto` or explicit GiB per device); Flash tensor parallelism pairs cards | Not stated. Per-device budgets and a native multi-architecture build would allow it; the tested configuration is eight L40S. |
| Lucebox | Layer split within a backend; a CUDA and a HIP process can split one model through host IPC | Not documented for two NVIDIA cards. Cross-vendor CUDA + HIP is the documented heterogeneous mode. |
| Basalt | `peer` (extra cards as expert tiers), `split` (layers across cards), and server `pool` mode | Yes for peer cards: the main card must be Blackwell (`sm_120`/`sm_121`), while opt-in builds allow `sm_89`/`sm_86`/`sm_80` peer cards. Split/pool require Blackwell. |
| NInfer | TP2 (optional EP2) across two DGX Sparks; GLM adds attention DP2 | Same architecture only (`sm_121a` Sparks). |
| NInfer-all | Split/expert parallelism across up to eight GPUs in one CUDA backend | Dual CUDA 12/13 packages cover Pascal through Blackwell, but all selected devices must fit one backend; mixed-generation qualification is limited. |
| Project Maya | Per-model engines spread one model across up to 16 GPUs with layer/expert splitting | Yes; community runs include mixed NVIDIA generations, and separate AMD/Intel paths exist. |
| PolyStrata | Two or three cards can share a model on the PolyStrata engine | Model/backend-dependent; mixed-generation support is not broadly qualified. |
| llamAmpere | Direct PCIe P2P, two-card expert parallelism, and per-GPU replicas on RTX 30-series | Same Ampere generation; host-staged fallback when P2P is unavailable. |
| Penny Royal | TP2 for Flash-Next via a two-GPU recipe and community-tested image | Same RTX PRO 6000 Blackwell class; primary qualification is one GPU. |
| CapyFlash | Tensor parallel across two cards, experts split between them | Same architecture only (`sm_120`). |
| vLLM | Tensor, pipeline, expert, data and context parallelism | No documented support; the parallelism docs assume a node of identical GPUs. |
| SGLang | Tensor, expert and data parallelism, including across hosts | No. Mixed-architecture nodes are untested, and a reported L40S + 4090 attempt failed inside a Triton kernel on shared-memory limits. |
| ExLlamaV3 | Tensor and expert parallelism | Not documented. |

RustingStrata has an RPC mode that runs early layers on a GPU in another
machine, but one GPU per host. The remaining engines drive one device at a time:
Infernix, MegaCapybara, SparkInfer, tqLLM, fngine, FastLocalExperts,
lean-qwenflash, ink4060ti, Decapybara, Kyojin, Citron, libosmos, Crucible,
faf (fastasfuck), Almond, Loom (HRX), MBufo, PaoAI, Seppia, FreeToken,
qwen38-megakernel, Hyperburst, Betelgeuse, and the two Apple-silicon engines.

Two constraints apply across the table. The build must contain kernels for every
architecture in the machine — a fat binary covering both, not just the card that
was present at compile time. And a layer split distributes by free memory, so
the smaller card still has to hold the layers it is given; the engines that
recommend pairs enforce a floor, and Strata and Xolotl warn below 8 GB.

## Related reference repositories

These repositories collect deployment recipes and measurements rather than
implementing a single inference engine:

- [club-3090](https://github.com/noonghunna/club-3090) — community serving
  configurations, patches, and evaluations for RTX 3090 and other NVIDIA GPUs
  across vLLM, SGLang, llama.cpp, and other engines.
- [rtx6kpro](https://github.com/local-inference-lab/rtx6kpro) — a field wiki
  for RTX PRO 6000 Blackwell PCIe systems, with model runbooks, Docker builds,
  quantization and quality checks, and multi-GPU topology work.

## Adding an engine

One section per engine, plus a row in the at-a-glance table. Put it under
**AMD-focused** or **NVIDIA-focused** if it targets a named part from one
vendor, under **Apple-silicon** if it targets Macs, and under **cross-platform**
if it treats hardware as one configuration among many. A useful entry records:

- repository URL and, if it has one, the project site;
- the hardware it targets, named precisely enough that a reader knows whether
  their machine is in scope;
- the model format it loads, and whether that format is shared or its own;
- how it is distributed (source, package, container, binary) and its license;
- two or three things it is genuinely better at than the alternatives;
- the limits that would distort a comparison — gated routes, a narrow model
  surface, a closed kernel tree, a fork that has drifted from its parent.

Do not put throughput numbers here. If a row is worth reporting, it belongs in
[benchmarks/README.md](../../benchmarks/README.md) with its provenance, not in a
landscape page where it will go stale and lose its method.
