# Compare Qwen Hardware Options

Source: https://chatgpt.com/share/6b06f534-b464-83e8-b0eb-5c3350543951  
Conversation: 6b06f534-b464-83e8-b0eb-5c3350543951  
Created: 2026-11-25  
Exported: 2026-11-25

Public ChatGPT share, extracted from the page's serialized payload. Citation markers, hidden reasoning, and canvas widget source removed; prose otherwise unedited.

---

## You

Let's look at all the various engines available (here's a start: [https://github.com/Niko1221/Strata/blob/main/docs/MODELS.md](https://github.com/Niko1221/Strata/blob/main/docs/MODELS.md) - we can look for new ones as well). What's the best bang-per-buck for running Qwen 3.8 Flash Next - here was a review for mini PCs that are $3-7K [https://www.youtube.com/watch?v=dkITChVXii0](https://www.youtube.com/watch?v=dkITChVXii0) , but it seems like buying a used DDR4 machine and a cheap GPU or two would be much better? It seems like you could beat all the machines w/ an old Epyc Rome or even a Desktop system w/ 128GB of RAM, some random used Nvidia GPUs or RDNA4 GPUs and Strata or Radiance? I'd be interested based on what's out there and tested, what the best cospa options are and performance (we should look up approx used pricing on eBay or similar for GPUs and desktop systems w/ system mbw as well)

---

## You

(For these offload systems it'd be interesting to see how important Nvidia/AMD generation is for compute, mbw and the price sweet spots on the same compute system)

---

## You

I'm seeing Xeon systems for ridiculous cheap in particular. $500: [Workstation / Server 18Core / 36T intel Xeon 2686v4 128GB RAM HDMI DP 250GB SSD](https://www.ebay.com/itm/860026122383?_skw=128gb+xeon+server\&itmmeta=01M895EKDBD6W049QDCNEBN85V\&hash=itemc83d8d308f:g:X6QAAeSwFPtqyNej\&itmprp=enc%3AAQALAAAA8CHNgUiiE%2FjQhlDTaMiAde%2BT%2F3vNu3vmCtVeQPS%2FYbhEzMfhq%2FSVWALtOvOCE7R6ZjtjaUOs4oJp1xBtdQ0oLbCsolHeUMn8U5G2dagyy9a1mYnIlWhghxyBiJOFm4cWDTURs%2F1EBL%2B7uzt9oqC2meojUkOiP0Wi8XuPR6c2mxtvhl%2BnpteOnR0HbisU6VrFJFyCzJBMGJj6M6nxQSYnUDr8v2D6ogH0bkexcqdC6MEhhD5AIWIQXJVGoqcJXXEAH0ZI1IWLNl0%2Bs4OtXCkbRzyj%2BtgzpBF4CA2WAG27PQ%2FBTQ162CAO8DXDPe0sJ5ljXA%3D%3D%7Ctkp%3ABk9SR4C3uqXCaA) or <$1000 [1U Supermicro Server X10DRU-i+ 2x Xeon E5-2680 V4 28 Core 128GB 2x 10G SFP+    X](https://www.ebay.com/itm/147343151245?_skw=128gb+xeon+server\&itmmeta=01M895EKDCWPPGKKPWPW797DBJ\&hash=item224e56108d:g:usYAAOSwLvhhBJlS\&itmprp=enc%3AAQALAAAA8CHNgUiiE%2FjQhlDTaMiAde%2Feakt1MBirposnDfPxrIRfdnTrQDLZbfv7RHOILY1HD9KC3dGCFJ9oorsipvnsFY8z5TTw9qyKL0FGhJnZZsSoiseQ6GHT7E6GRnwkZk4LRBh0y1gIKWW8VRYLYk3%2B9e9BKw%2BNm32NUiYMtq1BoqsCg0Q60BobkOMEh8GL6YUCq43i6c5axATwxpt%2FA14JaapzZRAw022Wfs1lmzRPvzuDCdkjuHjzw%2Bz8kACNj3OxrWcnhH8w%2B86t6JkEYlPmKBFxMritsEZzmDRcr61tSWcxFL%2B2Kctf7%2FxSGYGuMuYzhg%3D%3D%7Ctkp%3ABFBMgLe6pcJo) , etc [Lenovo x3850 X6 Server 4x Xeon E7-8870V4 128GB DDR4 RAM No HDD 4x PSU 900W](https://www.ebay.com/itm/188745484792?_skw=128gb+xeon+server\&itmmeta=01M895EKDCC69YQ12BT9F9BDD1\&hash=item2bf21b89f8:g:SIAAAeSwaTJqck4Q\&itmprp=enc%3AAQALAAAA0CHNgUiiE%2FjQhlDTaMiAde8NyqlGZ4FYKeQeFRsju1Dqs7fxMR7Dv%2BeF074OonmEUUAGt9mTn045auJnCPrP%2BP7a7JB%2FXPrR7rCGuGIRazLyAWhagOdvT92jjXrGDFXGAwPKkXzs72BJfr8D9N4pky4EfeSb7tlK14CW8lqUp1Z5Sh5r47CMX0%2B4NtX3JZLKdb6KjhKDRT8lWtk1TY4YWw6MR9mnzuEmZuzx01ZqfL%2F9ss6lXa9IxK8Ok01hgjYx0ulLnI%2BhOc4axMIG6shpPRA%3D%7Ctkp%3ABk9SR4K3uqXCaA)

---

## You

It looks like Strata supports Intel GPUs - depending on compute/mbw, B580 or even A750s might make sense if there's enough PCIe? There are B60/B70 but price/perf probably doesn't make sense. same for comparing used Radeon 7900 XTX (less compute, lots of MBW) vs 9060, 9070, 9070XT, vs the different Nvidia (Ampere, Ada, Blackwell) gens and levels - eg previously people dismissed cards w/ too little memory but maybe not as big a deal depending on where the bottlenecks are for these engines.

---

## You

Epyc machines are more expensive but it does look like you can get [GIGABYTE MZ31-AR0 + AMD EPYC 7452 32C/64T SP3 Server Motherboard CPU Combo](https://www.ebay.com/itm/398078990017?_skw=epyc+cpu+motherboard+combo\&itmmeta=01M8968X2AQK2T0T4151T73FVG\&hash=item5caf5b56c1:g:pEkAAeSwBZ1qM45U\&itmprp=enc%3AAQALAAABACHNgUiiE%2FjQhlDTaMiAde%2BNrkx0tJ2sMfuKbWqsTlIPFaLagSR9Lplm8RYsyGrCNFV7GJbeBzm9h2TVXyLfMFRJHWyV21r7%2B438pgfzZn1%2FFt8QrP8Fzw7wdpraMu1sO0yEyP%2BH4mRS7oVlVfpf0DmPMIvfqGKhLlcgBjDZ1jFjdhZ%2FYH4YZ1PfUMzcZt4q6Y2ZMzZ298oGDA99LpvJdi%2B6H6bms15FLEKby9h%2FuOS86x6NyOJ7lm8B6HArM56lnYZ0H8ol8kB%2BN222GDkpLh4y92RYX6LcHJw424q6BKu00R0wKFIFOpmodsmS2oIEHDJ3RiccuvIBBfdyOeKuqaE%3D%7Ctkp%3ABFBMrNGjpsJo) decent barebones combos for about $500-600, and then spend about $500 or less for RAM? (or whichever epyc gen uses DDR4, which might be even cheaper) if we need better PCIe.

---

## You

a lot of these:
[GIGABYTE MZ31-AR0 + AMD EPYC 7551 32-Core SP3 Server Motherboard CPU Combo](https://www.ebay.com/itm/366777521254?_skw=epyc+cpu+motherboard+combo\&itmmeta=01M8968X2AQ4MWSCTM4N43V993\&hash=item5565a4d466:g:x3QAAeSwcPVq5~6b\&itmprp=enc%3AAQALAAABACHNgUiiE%2FjQhlDTaMiAde%2BRVWEO1sNj73Gxeff2w5TLR27pl7IG7XrLoAgyfBLdWYtkG0d%2B46%2Fpfwcqm%2FflO9SCfzk1TpOI3KM3A%2FU2O%2BvJaCuWwqcrgwrD0CRXvpnbyKYIKn56wEgKElBn5F81jgk0%2B7xsIWVUNUbxsCXF3gubiFhbyeBZnoV3adlX1eDaMWL5QZCQt1cyjymJDkejJYGlx%2FWWEvsSfABG9jfIwcBWnCnk4xkbpjURs3A1IkX37fRJjwz5wEFEgQZfk5Em42aLNJVqHxkP3598HCwHH1XrQArka7zipXWgRpp%2FqEzhdKW%2Fr8qLJAo60G6HVRcXPwE%3D%7Ctkp%3ABFBMrtGjpsJo)
[Supermicro H11SSL-i Motherboard + AMD EPYC 7282 2.8GHz CPU Processors Combo](https://www.ebay.com/itm/800964654712?_skw=epyc+cpu+motherboard+combo\&itmmeta=01M8968X2BX1ETXMBTKJ8D80AP\&hash=itemba7d36b678:g:k0oAAeSwnMJrBrhJ\&itmprp=enc%3AAQALAAAA4CHNgUiiE%2FjQhlDTaMiAde8EiYSynVafynd9l70TSnhwPSe7nEW%2BEeOGeOonytR9ian94rA3WjBSUW0pqK8%2BwcJOyWi%2FNR41gCkipJJcurd5aTOTDFjIxMsUbXOZjkFJgzqpGk86Wb7Rp80cPuSZelwdorA1Ycv7JgrwlO0kQwfBNa9FGGGNrypJJovQH6Az3EedAjmH0DVV4%2FlTUWsMAIoTMSNtRzX%2FUP53gdhAZ6l%2F1xZURKExW6A9jyjJo8JqwqONY90MbTFPSU7I4mTUlIfFOH3VN30QuCSJsTBw1WP4%7Ctkp%3ABk9SR67Ro6bCaA)
[AMD EPYC 7401 24C/48T SP3 CPU + GIGABYTE MZ01-CE1 ATX Server Motherboard Combo](https://www.ebay.com/itm/397875030686?_skw=epyc+cpu+motherboard+combo\&itmmeta=01M8968X2CWXA4KDMCVC0V3V6S\&hash=item5ca3332a9e:g:eLwAAeSw3Hxp6xpv\&itmprp=enc%3AAQALAAABACHNgUiiE%2FjQhlDTaMiAde8eW8qM375L8oW5PdzMMQrdQ0q4Ryyks19%2F8uu%2FcvUoCw%2Bn2YYIQkWOtp%2Bl11HQOa98M5FRMPkhafuuDTwaxiTL7XfTd1xyFGqRnNj8ZXSwicMNasM%2FdD%2F5Urapg1ng8VJ1e28%2FXCIqyFxDQYidv5beWqNFMEA0I%2BH%2Fy8OiC%2FMP8PBaxmFPmrewSiAXEzVnk7kEaaHOBC0c%2F3zm5OyYZI48W4IP5a32%2ForQIWpnc8D3Daf7WprJ6eeqxIpBZ2dtK6FDSqAJQIA6paU67DbHTiGF%2BV9gg2%2Bzt3m%2B4j8lefdBYzl9Cc9L1AlctKdL96ZQ4Zo%3D%7Ctkp%3ABFBMrtGjpsJo)
[Supermicro H11SSL-i SP3 Motherboard + AMD EPYC 7401P CPU Processor CombosOpens in a new window or tab](https://www.ebay.com/itm/800046510725?_skw=epyc+cpu+motherboard+combo\&itmmeta=01M8968X2C9Q2GRV0YY6N5P2JP\&hash=itemba467cf285:g:dekAAeSwh5JowoMu\&itmprp=enc%3AAQALAAABACHNgUiiE%2FjQhlDTaMiAde%2Bk%2Bb7mDvNCz64r4y7wBy%2BN8zTAry8PQ7RIWiT8IpyWYeU%2BoVPZZkeANR5gDt1pWx6vCPGFNCb6rIbZxPL8hVZPJk3l2Eu5ADSzpuwqTpb8rnCHlhliHVSvZSu2BMR3xdsuhHwP6iuG8xnYYBBdw4EHX2SdYeSM7nYo3up6hlpI8OHLaAYQ3ScH7jqsltOJ3LJ4%2Fd6UhEsRbBPUPtf0DhHrI8VDGZeaHhgOLBDeKkdCUI0NgUPHM6A9FZgBWmfUw8oiaf2Il3OLdfJOOPNcF1fOGXrNfQumVT9ISmw26xQN8imXIUS%2BQlicxTqlQdSaVl8%3D%7Ctkp%3ABk9SR67Ro6bCaA)

---

## ChatGPT

**Yes—your used-DDR4 idea is supported by real benchmarks.** A cheap Xeon or older desktop can be a very good host for this model. The strongest value options I found are:

- **Lowest acquisition cost:** a complete Xeon tower plus an RTX 3060 12GB or RTX 3080 10GB, running Strata. The 3080 is my preferred balance if the power supply supports it.
- **A particularly convincing inexpensive configuration:** a single Xeon E5 v4 with **two RTX 5060 Ti 16GB cards**. There is an actual full-model Strata result for this, including long prompts.
- **Best foundation for a new expandable DDR4 build:** **EPYC Rome on a genuinely PCIe 4.0 motherboard**. Of the listings examined, the **MZ32-AR0 + EPYC 7452 at $680** is more interesting than the MZ31 combinations.
- **Higher performance with substantial independent evidence:** two RTX 3090s with QEngine, although the used GPU prices I could verify make this a considerably more expensive option.

The central qualification is that **CPU expert computation, GPU expert streaming, and GPU caching have different bottlenecks**. That distinction matters more than choosing the card with the most advertised memory bandwidth.

*Research snapshot: November 25, 2026. Prices below are approximate asking prices from retrieved listings, generally in USD before tax and shipping—not completed-sale averages. “Measured” means a published benchmark I could inspect; I did not run these machines myself.*

## 1. Your EPYC listings: the motherboard is the important catch

**MZ31-AR0, MZ01-CE1, and H11SSL-i are PCIe 3.0 boards.** Installing a Rome CPU in a compatible revision does not make their slots PCIe 4.0. Their official specifications are clear about this.

| CPU and motherboard | Retrieved asking price | What you get | My assessment |
|---|---:|---|---|
| [EPYC 7401P + H11SSL-i](https://www.ebay.com/itm/800046510725) | **$475** | Naples, eight-channel DDR4, PCIe 3.0 | Reasonable inexpensive server platform, but not a PCIe upgrade over Xeon E5 v4. |
| [EPYC 7401 + MZ01-CE1](https://www.ebay.com/itm/397875030686) | **$550** | Naples, eight-channel DDR4, PCIe 3.0 | Less attractive at this price relative to the Rome combinations. |
| [EPYC 7551 + MZ31-AR0](https://www.ebay.com/itm/366777521254) | Price not reliably retrieved | Naples, PCIe 3.0 | Worth considering only with a meaningful price advantage. |
| [EPYC 7282 + H11SSL-i](https://www.ebay.com/itm/800964654712) | Price not reliably retrieved | Rome CPU, PCIe 3.0 board; special memory-throughput caveat | I would prefer another Rome SKU for a bandwidth-oriented build. |
| [EPYC 7452 + MZ31-AR0](https://www.ebay.com/itm/398078990017) | **$605** | Rome, eight-channel DDR4, but PCIe 3.0 | Useful CPU/RAM platform; fails your “better PCIe” objective. |
| **[EPYC 7452 + MZ32-AR0](https://www.ebay.com/itm/137144865938)** | **$680** | Rome and PCIe 4.0 on appropriate GPU slots | **My pick among these combinations.** |

The verified prices are $475, $550, $605, and $680 respectively; the listings are motherboard/CPU combinations rather than complete computers.

The **$75 premium from MZ31/7452 to MZ32/7452** is particularly worthwhile here. Check the MZ32 manual when selecting slots: it has a mixture of slot capabilities and some resource sharing, so “PCIe 4.0 motherboard” does not imply every connector offers an independent Gen4 ×16 link. It is also a large board requiring an appropriate case.

### The EPYC 7282 caveat

The 7282 is a **four-channel-optimized Rome processor**. It can accept memory on the other channels for additional capacity, but it should not be treated as equivalent to an eight-channel-optimized Rome SKU for CPU memory throughput. Dell’s engineering paper, hosted by AMD, explicitly identifies the 7252 and 7282 this way.

For this workload, I would favor a 7302/7452-class configuration over a 7282 unless the latter is substantially cheaper.

Both **Rome/7002 and Milan/7003 use DDR4 and support PCIe 4.0**; Milan does not force you into DDR5. Motherboard revision and BIOS support still determine which CPUs you can install.

### Your approximately $500 RAM budget is realistic

I found actual eight-module kits:

| 128GB configuration | Price evidence | Interpretation |
|---|---:|---|
| **8 × 16GB DDR4-2133 ECC** | **$450**, plus $6.18 domestic shipping shown | An available sub-$500 example. |
| **8 × 16GB DDR4-2666 RDIMM** | **$479.50 before shipping** | The most attractive RAM price anchor I found. |
| **8 × 16GB DDR4-3200 RDIMM** | Approximately **$800–900** in the offers examined | I did not verify an available matched kit near $500. |

The first two are identifiable eight-module listings, rather than “starting at” prices for one DIMM. The 2666 listing had two lots available when retrieved.

**I would buy the 2666 kit at these relative prices.** Eight channels at 2666 have a calculated peak of 170.6GB/s; 3200 raises that to 204.8GB/s, a 20% increase. Paying several hundred dollars more for that theoretical increase is difficult to justify before establishing that host RAM is your actual bottleneck.

For a complete Rome host, a defensible working budget is:

- MZ32 + 7452: **$680**
- 128GB, 8 × 16GB DDR4-2666: **about $480**
- Case, suitable PSU, cooler, and SSD: **my estimated $250–400 allowance**

That gives **roughly $1.4–1.6K before GPU, shipping, and tax**. Reusing parts can reduce it; a large multi-GPU chassis and premium PSU can increase it.

## 2. Cheap Xeons are viable—but capacity and aggregate bandwidth need scrutiny

The best direct evidence for your argument is this published configuration:

> **One E5-2690 v4, 128GB as 4 × 32GB DDR4-2133, two RTX 5060 Ti 16GB cards, Strata 0.1.39, original Flash-Next GSQ-RCO IQ3_XXS.**

| Fresh prompt length | Prompt processing | Generation | Time to first token |
|---:|---:|---:|---:|
| 4K | 911 tokens/s | **84.8 tokens/s** | 4.54s |
| 32K | 2,087 tokens/s | **86.5 tokens/s** | 15.82s |
| 128K | 2,440 tokens/s | **83.8 tokens/s** | 52.87s |

This was a synthetic code-explanation workload with 256-token outputs, warmed expert caching, and tuned settings. It is strong evidence that an old quad-channel Xeon can work well, rather than a guarantee of identical prose or agent performance.

### How much system memory bandwidth are we talking about?

These measurements use different tools, so they are **examples with their methods attached**, not a homogeneous benchmark ranking.

| Platform | Calculated peak where straightforward | Published measured example |
|---|---:|---|
| Dual-channel DDR4-3200 desktop | **51.2GB/s** | No comparable measurement assigned here. |
| Single quad-channel E5 v4, DDR4-2133/2400 | **68.3 / 76.8GB/s** | Exact DIMM rate and population matter. |
| Dual E5-2680 v4, four DDR4-2400 channels per socket | **153.6GB/s aggregate** | **85.8GB/s STREAM Triad**, or **111GB/s** using an optimized, NUMA-pinned implementation. |
| EPYC 7452, eight-channel DDR4-2400 | **153.6GB/s** | **106GB/s read bandwidth**, reported in Strata’s quantization tests. |
| EPYC 7F52, eight-channel DDR4-3200 | **204.8GB/s** | **135–140GB/s Intel MLC**, in a capy-flash system report. |
| Four E7-8870 v4 processors | Buffered memory topology; ordinary E5 arithmetic is misleading | **269GB/s STREAM Triad** in Fujitsu’s configured test system. |

Sources for the measured rows: the dual-Xeon operator’s benchmark, Strata’s test configuration, the Rome capy-flash report, and Fujitsu’s performance report.

That four-socket figure is real, but **it is not a measurement of the Lenovo listing**. Getting useful inference throughput from aggregate bandwidth requires appropriate placement of expert weights, worker threads, and GPU transfers across NUMA nodes. A GPU attached to one socket cannot simply consume all four sockets’ bandwidth as though it were one large local memory controller.

There is practical evidence that tuning matters: an older dual-E5 workstation with a 3090 Ti reported roughly 87–91 tokens/s warm, increasing toward 99 with placement/calibration changes. Its actual agent workload was slower than the short benchmark.

### My assessment of your three Xeon listings

**The E5-2686 v4 tower is the most interesting starting point.** The retrieved listing showed **€560 including VAT**, rather than a verified US$500 price. Its description specifies four 32GB modules, a **500W PSU**, and two physical ×16 slots, but does not establish both slots’ electrical widths or the RAM’s exact type/rate. Using your approximately $500 local purchase assumption is reasonable for budgeting, but a 3080 or dual-GPU upgrade needs the PSU/connectors and slot layout checked.

**The Supermicro 1U is less attractive at the retrieved $1,099 plus $65 shipping.** It does have two full-height PCIe 3.0 ×16 positions; it should not be dismissed as incapable of taking GPUs. However, the specified card length is 10.5 inches, and riser, cooling, power-cable, and card-width compatibility become part of the purchase.

**The four-socket Lenovo is a specialized option.** I retrieved **$1,184**, but its title and description disagree about RAM/storage configuration. Lenovo’s supported double-width GPU arrangement requires particular I/O books and specifies a 300W-per-GPU envelope. I would choose it only after identifying those components and a workload that benefits from its NUMA topology.

## 3. Why small VRAM works—and why it still matters

The official model has a **125B-parameter main model with approximately 6B active parameters per token**, plus a large n-gram embedding component. The latter is accessed differently from ordinary dense weights, so dividing the entire model’s file size by RAM bandwidth is not a useful tokens/s estimate.

For example, the GSQ-RCO IQ3_S release is approximately **54.8GB of trunk weights plus 28.8GB of n-gram data**. Strata’s model guide lists approximately **50GB of host expert RAM** for that quantization. Some lower-bit configurations work with 64GB system RAM; 128GB gives more flexibility and room for higher precision and caches.

The hardware priorities depend on the path:

| Work being performed | Main hardware constraints |
|---|---|
| **CPU computes uncached experts** | Host RAM bandwidth, CPU vector kernels, thread/NUMA placement |
| **Host sends expert weights to GPU** | Sustained PCIe bandwidth, transfer scheduling, GPU cache hit rate |
| **GPU computes resident/cached work** | VRAM bandwidth, matrix instructions, kernel efficiency |
| **Large fresh prompt processing** | Matrix throughput, batching, transfer volume, available working memory |
| **Long conversation with prefix reuse** | Cache implementation and retained state, as well as hardware |

Strata uses a mixture of GPU residency/caching and CPU expert computation. Radiance’s optimized discrete-GPU path puts much more emphasis on streaming experts to RDNA4 GPUs. Consequently, a configuration that is good for one engine can be poor for another.

### The most useful PCIe experiment I found

One user tested the **same RX 9070 XT and host**, changing the PCIe link for a Radiance run with an 8K prompt:

| Link | Prompt processing | Generation |
|---|---:|---:|
| **PCIe 4.0 ×16** | **1,857 tokens/s** | **41.6 tokens/s** |
| **PCIe 4.0 ×8** | **924 tokens/s** | **19.4 tokens/s** |
| **PCIe 4.0 ×4** | **461 tokens/s** | **10.3 tokens/s** |

This is a particularly clear example of streaming becoming the bottleneck.

PCIe 3.0 ×16 has approximately the same nominal bandwidth as PCIe 4.0 ×8. That does **not** predict an exact Xeon result, but it explains why transferring a modern-host Radiance benchmark onto an E5 motherboard can go badly.

Also:

- RTX **4060 Ti and 5060 Ti are electrically ×8**.
- RX **9060 XT is electrically ×16**.
- A full-length motherboard slot cannot give an ×8 card sixteen lanes.

The successful dual-5060 Ti Xeon result shows that this does not automatically disqualify ×8 cards. **Strata’s caching and CPU work can make them effective despite a constrained link.** It does mean that “16GB is enough” must be evaluated together with the engine’s data movement.

## 4. NVIDIA generations: there is a useful same-host comparison

A community study used the same **5950X/128GB DDR4 host**, IQ3_S, and Strata 0.1.43.1 for the following GPU comparison. These are historical settings and workload-specific medians; expert-tail skipping was not clearly reported.

| GPU | VRAM | Generation | 32K prompt processing | 32K first token |
|---|---:|---:|---:|---:|
| RTX 2070 Super | 8GB | **41.8 tokens/s** | **258 tokens/s** | **129.8s** |
| RTX 3080 | 10GB | **64.8 tokens/s** | **1,530 tokens/s** | **21.9s** |
| RTX 4080 Super | 16GB | **90.2 tokens/s** | **3,044 tokens/s** | **11.0s** |
| RTX 5080 | 16GB | **105.0 tokens/s** | **3,195 tokens/s** | **10.5s** |

The cleanest generation comparison is 4080 Super → 5080: both have 16GB, and this test gained approximately **16% in generation but only 5% in long-prompt processing**. The 2070 Super remains usable for short conversations, while its prompt ingestion is a serious limitation.

### Approximate NVIDIA prices and bandwidth

Bandwidth here is physical VRAM bandwidth, not cache-adjusted “effective” bandwidth.

| GPU | VRAM / bandwidth | Approximate used ask | How I would view it |
|---|---|---:|---|
| **2070 Super** | 8GB / 448GB/s | **$200–250** | Very low-cost short-prompt option. |
| **3060 12GB** | 12GB / 360GB/s | **$300–350** | Useful inexpensive starting point, with more cache capacity than 8GB cards. |
| **3080 10GB** | 10GB / 760GB/s | **$435–500** | **My preferred inexpensive balanced GPU.** |
| **4060 Ti 16GB** | 16GB / 288GB/s | **$700–775** | Difficult to favor when 5060 Ti pricing overlaps. |
| **5060 Ti 16GB** | 16GB / 448GB/s | **$700–850** | Especially interesting as a demonstrated two-card Xeon configuration. |
| **4080 Super** | 16GB / 736GB/s | **$1,300–1,500** | Strong Strata performance; price relative to 5070 Ti matters. |
| **5070 Ti** | 16GB / 896GB/s | **$1,350–1,400** | Attractive primarily when using Blackwell-oriented engines. |
| **3090** | 24GB / 936GB/s | **$1,600–1,850** | Valuable for QEngine and cache capacity; current asks weaken its “cheap VRAM” reputation. |
| **5080** | 16GB / 960GB/s | **$1,800–2,000** | Limited value premium for Strata alone; more interesting for specialized Blackwell paths. |

Price snapshots: lower-cost cards and 16GB midrange cards.  Higher-end price snapshots:  Vendor bandwidth specifications:

The 3080-versus-4080 result is especially informative: **760GB/s versus 736GB/s does not make the 3080 faster.** Compute kernels, supported arithmetic, cache capacity, and scheduling substantially change the outcome.

For the 3060 specifically, a published i7-12700/64GB Strata IQ2_XS run achieved approximately **46 tokens/s at 4K, 41 at 32K, and 38 at 128K**, with prompt processing around 0.8–0.9K tokens/s. Those are useful entry-level results, but they are not measurements of the Xeon tower.

## 5. Radeon: 7900 XTX is credible, but RDNA4 opens different engines

| GPU | VRAM / bandwidth | Native PCIe | Approximate asking price |
|---|---|---|---:|
| **7900 XTX** | 24GB / 960GB/s | 4.0 ×16 | **$1,250–1,500 used** |
| **9060 XT 16GB** | 16GB / 320GB/s | 5.0 ×16 | **$599–640** in retrieved offers |
| **9070** | 16GB / 640GB/s | 5.0 ×16 | **$800–850 used** |
| **9070 XT** | 16GB / 640GB/s | 5.0 ×16 | **$900–1,000 used** |
| **AI PRO R9700** | 32GB / 640GB/s | 5.0 ×16 | **$2,000–2,200 used/open-box** |

Prices are from the corresponding current eBay result sets.  Hardware specifications are from AMD and its board partners.

### 7900 XTX: more promising than older reports suggest

A recent original-model IQ3_S report on an **8700G/64GB host**, Strata 0.2.20 with DFlash2, recorded:

- **71.6 tokens/s** with default settings.
- **85.8 tokens/s** after tuning.
- Approximately **2,575 / 2,911 tokens/s** for 32K prompt processing, default/tuned.

The tuning changed numerical behavior and had limited validation, so I would use the default number as the conservative purchase reference.

Its 24GB and high bandwidth are useful. However, **the optimized discrete Radiance backend I verified targets RDNA4**. The XTX should be evaluated as a Strata/HIP purchase, rather than purchased on the assumption that it inherits the R9700’s Radiance results.

### 9070 versus 9070 XT

The non-XT’s identical **16GB capacity and 640GB/s bandwidth** make it an interesting value candidate at a lower price. The XT’s extra compute can matter when matrix work dominates; identical bandwidth does not establish identical performance.

An older **9070 + 5800X3D + 64GB DDR4** Strata IQ3_XXS report measured approximately **58 tokens/s** across 4K–128K prompts, with prompt processing roughly 0.6–0.8K tokens/s. I did not find a sufficiently controlled XTX/9070/9070-XT comparison to turn their separate reports into a precise ranking.

### 9060 XT: plausible hardware, insufficient exact-model evidence

Its full ×16 interface and 16GB capacity make it technically interesting for an older host. But the concrete Strata benchmark I found used a **pruned “Coder” IQ1_M model**, not the full original model. I would not use that result to promise full Flash-Next performance.

Also, “7900 XTX has less compute” needs a precision qualifier. RDNA4 improves matrix operations and adds useful low-precision capabilities, including FP8; ordinary FP32 TFLOPS are not a reliable comparison for these kernels.

**My AMD assessment:** 7900 XTX is a legitimate Strata option; 9070 is an interesting lower-cost RDNA4 candidate; R9700 is attractive when its extra residency enables a demonstrated Radiance configuration. The 9060 XT needs stronger full-model benchmarks before I would make it the primary recommendation.

## 6. Intel Arc: supported, but the present evidence is less compelling

Strata has an Intel SYCL path supporting Arc A-series and B-series GPUs. The official path is Linux-oriented; the Windows B580 report below used a community port.

| GPU | VRAM / bandwidth | Price evidence |
|---|---|---:|
| **A750** | 8GB / 512GB/s | **$167 refurbished** at ServerPartDeals |
| **B580** | 12GB / 456GB/s | **About $330 used**, roughly $366 new before shipping |
| **B60** | 24GB / 456GB/s | **$900 open-box**, about $1,047 new |
| **B70** | 32GB / 608GB/s | **$1,840 new** at Newegg |

Pricing and specifications:

The model-specific results I found were:

- **A750 + 5600X/64GB:** approximately **18.7 tokens/s** on IQ3_XXS; 4K prompt processing around **110 tokens/s**. Its attractive bandwidth-per-dollar does not translate into equally attractive prompt processing.
- **B580 + Ryzen 5600/64GB:** roughly **18–21 tokens/s** on IQ2_XS in the community Windows report.
- **Two B60s:** roughly **30–35 tokens/s** in a recent UD-Q4_XL report.
- **One B70:** approximately **40–48 tokens/s** in that recent higher-precision comparison, on a different host. These last two must not be compared directly with the lower-bit NVIDIA results.

The A750 is a reasonable **$167 experiment**. At the B60/B70 prices retrieved, I do not see enough performance evidence to prefer them for this particular model.

For the old-Xeon scenario, the B580’s **PCIe 4.0 ×8** link is another consideration, and Intel recommends Resizable BAR for optimal Arc performance. A generic old workstation’s firmware support should be checked before buying around Arc.

## 7. Engines beyond Strata: the configurations worth paying attention to

The relevant shortlist has expanded considerably:

| Engine | Hardware emphasis | Why it matters here |
|---|---|---|
| **Strata** | NVIDIA, AMD HIP, Intel SYCL; CPU/GPU hybrid | Broadest practical starting point for inexpensive mixed hardware. |
| **QEngine** | NVIDIA multi-GPU; particularly 3090-oriented | Strong independent dual-3090 performance. Flash-Next requires multiple GPUs in its documented support. |
| **capy-flash** | One or two suitable RTX 50-series cards | Blackwell-specific arithmetic and CPU expert work; useful agent-workload evidence. |
| **Radiance** | Optimized RDNA4 discrete-GPU path | Strong dual-R9700 results, including an old Xeon host. |
| **Infernix** | Single RTX 5090 | Detailed exact-model benchmarks, including engine comparisons and precision analysis. |
| **Basalt** | Blackwell, including GB10/Spark | Another active offload engine, with substantial performance/precision tradeoffs to evaluate. |

The QEngine, capy-flash, Infernix, and Basalt projects document these hardware targets directly.

### Particularly useful published results

These rows are **not a common-quality leaderboard**. They use different quantizations, prompts, draft methods, and software versions.

| Published configuration | Engine / model format | Generation result | Prompt-processing evidence |
|---|---|---:|---|
| **E5-2690 v4, 128GB DDR4-2133, 2×5060 Ti 16GB** | Strata 0.1.39, IQ3_XXS | **84–87 tokens/s** | **2.1K at 32K**, **2.44K at 128K** |
| **Threadripper 3970X, ~152GiB RAM, 2×3090 at 260W each** | QEngine 1.3.6, custom INT4/INT8 | **203 prose / 234 code** | **4.37K at 10K**, **5.44K at 90K** |
| **Ryzen 9900X, 96GB DDR5, 2×5070 Ti** | capy-flash, NVFP4 | **155 tokens/s** in developer agent replay | **4.83K at 55K** |
| **EPYC 7F52, 256GB DDR4-3200, 2×5080** | capy-flash, independent report | **141–144 tokens/s** in agent replay | **5.54K at 131K** |
| **E5-2686 v4, 2×R9700 32GB, PCIe 3.0 ×16 each** | Radiance 1.11, FP8/IQ4R | **154–156 tokens/s warm** | **About 3.8K at 38K** |

Sources for those configurations, in order:

Three qualifications materially affect purchasing:

**QEngine’s result used NVLink and a working patched P2P setup.** It is excellent evidence for that Threadripper configuration. It does not establish that the same pair will deliver 200+ tokens/s in the $500 Xeon tower. QEngine’s author also reports still higher three-3090 results, but I put more weight on the independent two-card test for this recommendation.

**The Radiance Xeon result is real but historical.** It used the older pack, warmed placement, MTP, and a lossy prefill communication option. That machine had approximately 247GiB installed and reported about **106GB used**, so a 128GB configuration is plausible rather than directly demonstrated by that exact run. Current Radiance 2.x requires a newer pack/configuration and rejects the old format.

**The Rome capy-flash result does not predict the priced 7452/DDR4-2666 build.** Its CPU, RAM rate, GPUs, and workload differ. It does, however, demonstrate that a DDR4 Rome host can support a fast modern dual-GPU offload system.

### What about one 5090?

A detailed same-host comparison on **13900K/96GB DDR5, one 5090 at PCIe 5.0 ×8** reported:

- Strata IQ3_S, tail skipping disabled: **196–223 tokens/s** across its tested context lengths.
- Infernix IQ3_S: **201–250 tokens/s**.
- Basalt IQ3_S: **298–380 tokens/s**, with additional differences in activation, hyper-connection, and output-head arithmetic.

Those results make single-card Blackwell interesting, but the arithmetic and workloads need to remain attached to the numbers.

The problem is price: two concrete used 5090 listings I retrieved were approximately **$6,299 and $6,350 for the GPU alone**. At those asks, it is not my value recommendation for this project.

For completeness, I would retain **llama.cpp/ik_llama.cpp** as useful baselines, and consider the official vLLM/SGLang deployment paths for more conventional GPU serving. I did not find enough exact-model, inexpensive-host evidence to elevate KTransformers or PowerInfer above the configurations here.

## 8. The mini-PC comparison needs current optimized software

I would not treat a general-purpose runtime’s result in a mini-PC review as that hardware’s permanent ceiling.

A recent independent **Strix Halo 395/128GB** test of Halogen reported approximately:

- **65.8 tokens/s prose**
- **100.6 tokens/s code**
- **2,000 tokens/s prompt processing**

That used Halogen’s `ht43` configuration. It is a serious comparator for the inexpensive towers, even though the quantization differs.

Other relevant specialized options include:

| Platform / engine | Published result relevant to this comparison |
|---|---|
| **Strix Halo / Kyojin** | Approximately **47.5 prose / 73.2 code**, using its 4-bit configuration |
| **Strix Halo / Gufo** | Approximately **36–41 tokens/s** on mixed workloads with its higher-precision configuration |
| **M4 Max 128GB / mlx-serve** | Approximately **88 tokens/s code**, using a 4.7-bpw configuration |

These are separate test protocols, not direct rankings.

Thus, the cheap-tower argument is strongest as **“much lower purchase cost for useful speed, with upgrade options.”** The evidence does not support “a $500 Xeon plus any inexpensive GPU beats every optimized mini-PC.”

Power, noise, and space can also change the economics. As a simple sensitivity calculation, an additional **100W continuously** is **876kWh/year**, or **$131/year at an assumed $0.15/kWh**. Measure wall power; neither GPU TDP nor the number of server PSUs gives the answer.

## 9. The builds I would actually shortlist

These are **budget estimates assembled from the prices above**, not quotations for fully tested complete systems. The inexpensive Xeon rows use your **$500 complete-host assumption**, with additional allowances for PSU/storage/installation needs.

| Build | Approximate total | Why I would consider it | Confidence in performance |
|---|---:|---|---|
| **Xeon 128GB + RTX 3060 12GB** | **$850–1,000** | Inexpensive entry; reasonable VRAM capacity and modest GPU power demand | Model demonstrated on a different desktop host; exact Xeon speed unverified |
| **Xeon 128GB + RTX 3080 10GB** | **$1,050–1,250** | **My lowest-cost balanced choice** | Strong same-host GPU evidence; exact Xeon pairing unverified |
| **Xeon 128GB + 2×5060 Ti 16GB** | **$2,050–2,450** | **My favorite inexpensive configuration with direct old-Xeon evidence** | Closely matches the published configuration above |
| **MZ32/7452/128GB + RTX 3080** | **$1,850–2,100** | Better foundation for later GPUs and CPU-heavy offload | Proposed build; do not assign it a published tokens/s number |
| **MZ32/7452/128GB + 2×5060 Ti 16GB** | **$2,800–3,300** | More expansion room and bandwidth than the Xeon build | Plausible upgrade platform; exact combination unmeasured |
| **Rome host + 2×5070 Ti** | **$4,100–4,400** | A capy-flash/Blackwell candidate | Related developer and Rome benchmarks, not an exact replication |
| **Suitable host + 2×3090** | **Roughly $4,600–5,300 using the Rome host budget** | Strong independently demonstrated QEngine performance on another host | Verify topology/P2P and exact host before expecting the reported speed |
| **Xeon + 2×R9700 32GB** | **Roughly $4,750–5,200** | Particularly relevant Radiance evidence on old PCIe | Historical engine result; current pack/settings need replication |

The 5070 Ti asking-price range is particularly sensitive to individual listings; I would compare actual offers against 4080 Super and 5060 Ti prices before committing.

### My purchase priorities

**For a low-cost machine built specifically for this experiment, I would start with the Xeon tower route.** The money saved on motherboard and RAM is substantial. A 3080 is a sensible first GPU; two 5060 Ti 16GB cards are the more convincing demonstrated configuration if the total budget reaches roughly $2–2.5K.

**For a host intended to last through several GPU upgrades, I would choose MZ32 + 7452 + eight 16GB DDR4-2666 RDIMMs.** I would pay the extra $75 over MZ31 immediately. I would not pay a large RAM premium for 3200 until measurements showed that RAM bandwidth was limiting the intended engine.

**For a faster $4–6K machine, I would investigate dual-3090 QEngine and dual-R9700 Radiance first**, with dual-5070 Ti capy-flash as a lower-cost Blackwell alternative. Those choices should be driven by the exact workload and the ability to reproduce the relevant engine configuration.

Before purchasing, the useful evidence to request is narrow: **DIMM population and rate, actual GPU slot widths, sustained host-to-GPU transfer speed, P2P behavior where required, and PSU/card clearance.** For the final software comparison, keep the same full model, quantization, fresh 32K/128K prompts, and prose/code workloads; report prompt latency separately from generation.

Finally, retain the distinction between the **original full model and pruned “Coder” variants**, and record approximation settings. Some historical Strata releases enabled expert-tail skipping by default; current comparisons should explicitly control it. Otherwise, a seemingly large hardware or engine advantage may partly be a change in the computation being performed.

---

## You

can we get a ballpark/expect prefill and decode tok/s? we should compare what we expect to get vs those all-in-ones. I'd expect much better cost/perf

---

## You

Also we still don't answer the crossover dynamics for which GPU architectures/models to use, that'd be useful to have that analysis in an easy to understand way as well.

---

## ChatGPT

I think the economic sweet spot is **a $1,000–2,500 DDR4 workstation**, particularly if the target is interactive coding agents running Flash-Next. Once you reach $4,000–5,000, specialized multi-GPU engines become interesting because you can potentially get substantially better absolute performance than the unified-memory machines.

There are two separate hardware crossovers:

- **Cheap GPU → reasonably modern GPU:** this primarily buys dramatically faster prefill, not just faster decoding.
- **Small VRAM → substantial VRAM:** this allows more experts to remain GPU-resident and opens up specialized inference engines, potentially producing another large jump in performance.

The important question is where each additional dollar stops buying useful performance.

## 1. What we need to beat: the all-in-ones

Using the newer optimized engines rather than just stock llama.cpp, these are reasonable performance targets for the 128GB machines.

| All-in-one | Approx. system cost | Prefill tok/s | Decode tok/s |
|---|---:|---:|---:|
| Strix Halo 395, 128GB | $3,100 | 1,300–2,100 | 45–70 |
| Mac Studio M5 Max, 128GB | $5,100 | See below | 40–75 |
| DGX Spark, 128GB | $6,950 | 600–1,100 | 30–45 |

The prices are anchored to October 2026 comparison pricing. Recent results include Strix Halo running Halogen at 68.8 tok/s decode and 1,603 tok/s prefill at 128K context, and DGX Spark running vLLM with MTP at 44.2 tok/s decode. The Mac's prose and code speeds can differ substantially with speculative decoding.

These are working performance ranges, not matched-quantization results. Most of the unified-memory numbers are around four-bit precision, whereas many inexpensive discrete-GPU results use three-bit packs. I'll keep that distinction visible because it matters for a fair price/performance comparison.

**An important update on the Mac:** I found a benchmark uploaded today (November 25) using oMLX 0.8.3 on an M5 Max 128GB with its four-bit oQ4e-MTP pack. It substantially exceeds the October review's numbers:

| Prompt length | Prefill tok/s | Decode tok/s |
|---:|---:|---:|
| 8K | 2,829 | 88.3 |
| 32K | 3,358 | 86.2 |
| 64K | 3,330 | 80.9 |
| 128K | 3,234 | 76.4 |

A separate submission two days ago showed approximately 2,600 tok/s prefill and 79 tok/s generation at 64K. The Mac is now a considerably stronger absolute-performance competitor, even though its purchase price remains high.

## 2. What GPU generation actually buys you

The most informative controlled test uses the same Ryzen 5950X, DDR4 host, Strata version and IQ3_S model.

| Upgrade | Decode gain | Prefill gain |
|---|---:|---:|
| Turing 2070S → Ampere 3080 | 55% | **493%** |
| Ampere 3080 → Ada 4080S | 39% | **99%** |
| Ada 4080S → Blackwell 5080 | 16% | 5% |

This gives us a much clearer buying heuristic:

**Ampere is the first major sweet spot. Ada is the second. Blackwell's price premium is difficult to justify for Strata alone**, but becomes much more interesting when using an engine designed around native FP4 compute.

The 3080-to-4080 comparison is not purely architectural: VRAM also increases from 10GB to 16GB. That is why the 4080S-to-5080 comparison, with equal 16GB capacity, is particularly valuable.

## 3. Expected performance of cheap Xeon and EPYC builds

Here are the ranges I would actually use for purchasing decisions.

Assumptions: 128GB RAM, all model experts retained, warmed expert cache, single inference stream, fresh approximately 32K prompts, speculative decoding where supported, and no model weights being continuously read from SSD. Most Strata rows assume IQ3-class quantization.

**M** = measured on the listed or closely matching configuration. **E** = my engineering estimate from related benchmarks, not a measured result.

### Single-GPU Xeon E5 v4 builds

| GPU | Total system cost | Prefill tok/s | Decode tok/s | Evidence |
|---|---:|---:|---:|---|
| Arc A750 8GB | $700 | 80–200 | 12–20 | E |
| Arc B580 12GB | $850 | 100–350 | 15–25 | E |
| RTX 2070S 8GB | $750 | 180–300 | 30–42 | E |
| RTX 3060 12GB | $900 | 600–1,000 | 25–45 | E |
| **RTX 3080 10GB** | **$1,150** | **900–1,600** | **45–70** | E |
| RX 9060 XT 16GB | $1,200 | 400–1,000 | 35–50 | E |
| RTX 5060 Ti 16GB | $1,400 | 600–1,700 | 45–80 | E |
| RX 9070 16GB | $1,450 | 600–1,200 | 45–65 | E |
| RX 9070 XT 16GB | $1,550 | 700–1,500 | 50–75 | E |
| RX 7900 XTX 24GB | $2,000 | 1,600–2,800 | 60–90 | E |
| **RTX 4080S 16GB** | **$2,050** | **1,800–3,000** | **70–100** | E |
| RTX 3090 24GB | $2,350 | 1,200–2,500 | 60–95 | E |
| RTX 5080 16GB | $2,550 | 1,800–3,200 | 80–110 | E |

The wider ranges are intentional. In particular, Linux versus Windows, PCIe configuration, context reservation, engine release and expert cache tuning produce large variations.

Useful benchmark anchors include the RTX 3060 at 884 prefill and 27 decode with IQ3_XXS (928 and 41 with IQ2_XS), the 9070 at 804 prefill and 58 decode, and the recently optimized 7900 XTX at 2,575–2,911 prefill and 72–86 decode.

### Multi-GPU and EPYC builds

| System | Cost | Prefill tok/s | Decode tok/s | Engine |
|---|---:|---:|---:|---|
| **Xeon + 2×5060 Ti** | **$2,250** | **2,087** | **86.5** | Strata, M |
| Rome + 2×5060 Ti | $3,050 | 2,000–3,500 | 80–115 | Strata, E |
| Rome + 2×5070 Ti | $4,250 | 3,500–5,000 | 120–160 | capy-flash, E |
| Rome + 2×5080 | $5,350 | 4,000–6,000 | 130–160 | capy-flash, E |
| Suitable host + 2×3090 | $4,950 | 4,400–5,400 | 203–234 | QEngine, M* |
| Xeon + 2×R9700 | $5,000 | ~3,800 | 150–158 | Radiance, M* |

The Xeon/5060 Ti result is a particularly good anchor because it actually uses a single E5 v4 and quad-channel DDR4-2133. The QEngine result uses a Threadripper host with NVLink and patched P2P support; the Radiance result uses 247GiB RAM and an older Radiance release. Those two prices represent approximate replication budgets, not the original owners' expenditure.

## 4. Actual cospa comparison

The following uses representative points from those ranges rather than the optimistic end of every range.

Your intuition is largely correct. The cheap DDR4 systems offer approximately:

- **2–3× the decode performance per dollar of Strix Halo.**
- **1.5–2× the prefill performance per dollar of Strix Halo.**
- **Several times the inference performance per dollar of DGX Spark**, at the quoted retail price.

The M5 Max is a tougher competitor on absolute performance following the recent MLX improvements, but is still relatively expensive.

## 5. An interactive comparison for real agent workloads

For coding agents, I would use completed-request time rather than decode tok/s alone.

A simple model is:

\[
T=\frac{N_{\text{uncached input}}}{R_{\text{prefill}}}
+\frac{N_{\text{output}}}{R_{\text{decode}}}
\]

You can change the workload below, including how much of the prompt the engine can reuse.

At 32K input and 1,024 output tokens, the $1,150 Xeon/3080 is somewhat slower than Strix Halo but approximately **2.3× better value** on a request-throughput-per-dollar basis.

The more interesting result is that the dual-5060 Ti Xeon can be both faster and cheaper than Strix Halo.

## 6. The GPU architecture crossover dynamics

I would think of this as four distinct regimes.

### Regime A: very cheap GPUs, 8–12GB

**Best candidates: RTX 3060, 3080, potentially 3070/3080 Ti at the right prices.**

At this level, the card is primarily providing fast computation for dense layers, attention, frequently used experts and prompt processing. Much of the model's expert storage remains in system RAM.

This is why an old GPU with large VRAM is not necessarily preferable to a newer GPU with less VRAM.

For example, there is an actual **dual Tesla P40 24GB** Xeon result: 35 tok/s decode and 558 tok/s prefill at approximately 22K. A single 3080 with only 10GB achieves considerably higher speed on the DDR4 desktop benchmark.

| Architecture | Assessment |
|---|---|
| Pascal | Cheap capacity, but weak modern inference compute. |
| Turing | Viable for short prompts; poor long-prefill performance. |
| **Ampere** | **Minimum generation I would actively target for NVIDIA.** |
| Intel Alchemist/Battlemage | Very cheap hardware, but current model-specific kernels do not deliver comparable speed. |

For dedicated short-chat machines, older cards can still be reasonable. For coding agents, I would spend enough to reach Ampere.

### Regime B: the 12GB versus 16GB tradeoff

This is particularly relevant to the **RTX 5070 12GB versus RTX 5060 Ti 16GB**.

A recent Strata benchmark actually tested these cards separately and together using IQ3_S:

| GPU | VRAM | Bandwidth | Decode at preferred context | Prefill |
|---|---:|---:|---:|---:|
| RTX 5060 Ti | 16GB | 448GB/s | 84.9 | 1,774 |
| RTX 5070 | 12GB | 672GB/s | 89.5 | 2,436 |
| At 192K context: 5060 Ti | 16GB | 448GB/s | 81.4 | 1,795 |
| At 192K context: 5070 | 12GB | 672GB/s | 77.8 | 1,877 |

The preferred-context measurements use 128K for the 5060 Ti and 64K for the 5070; the 192K rows are more directly comparable.

**This is exactly the crossover you were hypothesizing.**

The more powerful 5070 wins when its VRAM is sufficient. At longer contexts, the 5060 Ti catches up or overtakes it in decode because the 5070 has to sacrifice expert cache and prefill workspace to accommodate other memory requirements.

So I would not automatically dismiss a 12GB RTX 5070 in favor of a 16GB 5060 Ti. For 32–64K coding workloads, the 5070 can be the better card. For 128–256K contexts and tighter VRAM budgeting, the 16GB card becomes more attractive.

### Regime C: memory bandwidth versus matrix compute

This is where RDNA3 versus RDNA4 becomes particularly interesting.

| GPU | VRAM | Bandwidth | Main advantage |
|---|---:|---:|---|
| RX 9060 XT | 16GB | 320GB/s | Cheap capacity, full ×16 link |
| RX 9070 | 16GB | 640GB/s | Twice the 9060 XT's bandwidth |
| RX 9070 XT | 16GB | 640GB/s | More compute than 9070 |
| **RX 7900 XTX** | **24GB** | **960GB/s** | More expert residency and higher bandwidth |
| R9700 | 32GB | 640GB/s | More residency plus RDNA4 kernels |

The theoretical comparison is clearer than the existing benchmark coverage.

**For decode-heavy Strata workloads**, I would expect the 7900 XTX to be very competitive against the 9070 XT. The former has 50% more VRAM and 50% more raw bandwidth. It can potentially have both a higher cache hit rate and faster resident-expert access.

**For compute-heavy prefill**, RDNA4's optimized matrix instructions and kernels can shift the balance in the other direction.

**For Radiance**, the architectural support changes the equation altogether. The RDNA4 card gets access to a highly optimized engine path that the 7900 XTX cannot simply replicate through greater memory bandwidth.

One reason I would not make a definitive 7900 XTX-versus-9070 XT speed claim yet: Strata's recent release notes report **17–22% decode and 44–110% prefill improvements on RDNA3** from software changes alone. These are still moving targets.

At the quoted prices, my AMD value choices would be:

| Budget | GPU choice |
|---|---|
| ~$600 | 9060 XT 16GB |
| ~$800 | **9070** |
| ~$950 | 9070 XT, if prefill/Radiance is important |
| ~$1,350 | 7900 XTX, if Strata and VRAM residency are priorities |
| ~$2,100 | R9700, primarily for specialized multi-GPU serving |

There is a genuine argument for the non-XT 9070: identical capacity and bandwidth to the XT means you are primarily paying the XT premium for more compute, not more memory resources.

### Regime D: Blackwell and large multi-GPU configurations

Blackwell is relatively unexciting if you only compare the 4080 Super with the 5080 in Strata.

It becomes much more exciting when you can use **NVFP4-native engines such as capy-flash, Infernix or Basalt**.

At that point, you're not merely buying 30–50% more physical GPU bandwidth. You're buying a different computational path for quantized model weights.

Likewise, dual 3090s become attractive specifically because QEngine makes such good use of them. Buying two GPUs and running generic layer splitting is not necessarily equivalent.

## 7. When should we pay for a better host?

A simplified decode roofline for an offload engine looks like this:

\[
T_{\text{decode}}\approx T_{\text{resident GPU}}
+T_{\text{exposed host work}}
+T_{\text{synchronization}}
\]

Host work that overlaps GPU computation doesn't necessarily add directly to latency.

For a streaming engine, exposed expert-transfer time scales approximately with:

\[
T_{\text{transfer}}\sim
\frac{(1-h)\times W_{\text{routed}}}
{B_{\text{PCIe}}}
\]

where \(h\) is the effective expert-cache hit rate.

At a 90% hit rate, only half as much routed weight data misses the cache as at 80%. That is why adding VRAM can have disproportionately large benefits, even without increasing GPU compute throughput.

### System bottlenecks by engine

| Engine | GPU compute | GPU bandwidth / VRAM | PCIe bandwidth | CPU/RAM performance |
|---|---|---|---|---|
| Strata hybrid | High | High | Medium–high | Medium–high |
| Radiance streaming | High | High | **Very high** when streaming | Medium |
| QEngine multi-GPU | High | **Very high** | High, including P2P | Configuration-dependent |
| capy-flash | **Very high** | High | High | Can be largely overlapped |
| Unified-memory engines | High | **Very high** | N/A | Shared memory subsystem |

There is some surprisingly useful profiling data for this. In one dual-5080 capy-flash experiment, exposed CPU expert work accounted for only **8–9% of decode time**, and on a single card it accounted for just 1.4%, because GPU computation was the dominant bottleneck.

In that particular configuration, spending much more money on the CPU to accelerate expert work would achieve very little.

Likewise, the dual-Xeon/3090 Ti Strata report reached 95–99 tok/s on warmed synthetic requests despite using PCIe 3.0. Real agent traffic ran at 56–80 tok/s as the cache hit rate fell.

### Host platform crossover

| Host | Typical memory bandwidth characteristic | PCIe | What I'd use it for |
|---|---|---|---|
| Cheap AM4 desktop | Dual-channel, ~51GB/s theoretical | Gen3/4, limited lanes | One GPU |
| **Single Xeon E5 v4** | Four channels, ~68–77GB/s theoretical | Gen3, 40 lanes | Cheapest one- or two-GPU hybrid |
| Dual Xeon E5 v4 | Eight channels aggregate, NUMA | Gen3 | Cheap if well configured; avoid unnecessary NUMA traffic |
| EPYC Naples | Eight channels, up to ~171GB/s theoretical | Gen3 | Only if especially inexpensive |
| **EPYC Rome/Milan** | Eight channels, up to ~205GB/s theoretical | Gen4, up to 128 lanes | Expandable multi-GPU offload host |

PCIe bandwidth per GPU, per direction:

My working hypothesis is that **Rome is most valuable when you intend to use two or more powerful GPUs or PCIe-streaming engines**. It is less obvious that spending an additional $900 on the host makes sense when pairing it with a single inexpensive GPU in Strata.

## 8. GPU purchase-price crossover points

We can calculate this instead of just looking at GPU price/performance.

Using a fixed $650 DDR4 host and the controlled 5950X benchmark results as the performance proxy, here is how much I would need to pay for a GPU before the faster alternative stopped representing better system-level value.

This produces fairly intuitive results.

At a $465 3080 price, a 4080 Super at roughly **$900** is competitive on decode/$, and remains attractive at higher prices if fresh long-context prefill matters.

At a $1,400 4080 Super price, a $1,900 5080 does not make much sense on these Strata results alone.

The more expensive your fixed host cost, the more sensible it becomes to spend money on a faster GPU. Conversely, the existence of $500 complete Xeon machines strongly favors inexpensive GPUs.

## 9. The four-bit comparison is worth doing separately

We should not overstate the cheap-PC advantage by comparing a two- or three-bit desktop pack with a higher-quality unified-memory pack.

Fortunately, this is another area where **128GB cheap DDR4 is quite attractive**.

Strata's current model documentation gives the following host RAM requirements:

| Model quantization | RAM for all experts |
|---|---:|
| UD-IQ4_XS | ~72GB |
| UD-Q4_K_XL | ~88GB |
| UD-Q5_K_XL | ~108GB |
| UD-Q6_K_XL | ~118GB |
| Q8_0 | ~136GB |

You could therefore build a cheap **192GB or 256GB DDR4 workstation** capable of experimenting with higher-precision models that are difficult to fit in a 128GB unified-memory machine.

There is also measured four-bit offload evidence:

| Configuration | Quant | Decode tok/s |
|---|---|---:|
| One 3090, EPYC host | UD-Q4_K_XL | 31.7 |
| Two 3090s, same host | UD-Q4_K_XL | 64–78 |
| One 5060 Ti, recent Strata | UD-Q4_K_XL | 41–63, workload-dependent |
| Strix Halo / Halogen | UD-IQ4_XS | 68.8 |
| M5 Max / oMLX | oQ4e-MTP | 76–86 at 32–128K |

The dual-3090 test increased expert cache hit rates from approximately 80% to 91–94%.

The cheap discrete system still has a strong cost argument at four bits, but the performance difference becomes considerably less one-sided.

## 10. What I would test first with your hardware

Given that you already have Strix Halo, M4 Max, RTX PRO 6000 Blackwell and EPYC hardware available, you have particularly good reference systems for establishing an offload benchmark.

I would be especially interested in doing a controlled GPU sweep on the **same DDR4 Rome host**:

| GPU | What it would establish |
|---|---|
| RTX 3060 12GB | Low-cost CUDA baseline |
| RTX 3080 10GB | High-bandwidth Ampere baseline |
| RTX 3090 24GB | Value of increased expert residency |
| RTX 5060 Ti 16GB | Cheap Blackwell and capacity tradeoff |
| RTX 5070 12GB | Compute versus capacity crossover |
| RX 9060 XT 16GB | Cheap RDNA4 baseline |
| RX 9070 16GB | GPU memory bandwidth crossover |
| RX 7900 XTX 24GB | RDNA3 bandwidth versus RDNA4 compute |
| Arc A750/B580 | Whether inexpensive Intel hardware has unrealized potential |

I'd record effective expert cache hit rate, CPU expert time, PCIe traffic, GPU kernel time, wall power, and fresh versus cached prefill at 4K, 32K and 128K. Those measurements would be much more useful for predicting untested GPUs than advertised TFLOPS.

## Bottom line

For a machine I was purchasing today specifically for Flash-Next, rather than general-purpose AI research, I would be particularly tempted by the **$500 Xeon with an inexpensive used Ampere GPU**, followed by a genuinely PCIe 4.0 Rome platform if I wanted a more serious multi-GPU machine.

The primary limitations of this analysis are that the exact YouTube link was throttled, so I used a closely related October comparison and newer benchmarks; the prices are budgeting assumptions based on our earlier listing research; and no one has yet produced the fully controlled cross-vendor GPU sweep we would ideally want.

Even with those limitations, there's enough measured evidence to conclude that buying a $3–7K unified-memory machine **specifically to run this MoE model** is far from the most economical option.

---

If you want, I can:

- Visualizar dinámica crossover de GPU
- Comparar arquitecturas GPU y costos
- Explicar cálculo de tiempo de inferencia

---
