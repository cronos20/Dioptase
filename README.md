<p align="center">
  <img src="docs/assets/dioptase-hero.svg" alt="Dioptase — Carnelian on Windows, tuned and measured on one AMD RX 7900 XTX" width="100%" />
</p>

<p align="center">
  <a href="#all-benchmarks">Benchmarks</a> ·
  <a href="#16k-to-1m-input-tokens">16K to 1M</a> ·
  <a href="#32k-256k-and-512k-context">512K Context</a> ·
  <a href="tools/dioptase/README.md">Stability tracker</a> ·
  <a href="#prefill">Prefill</a> ·
  <a href="#vision">Vision</a> ·
  <a href="#where-a-step-goes">Bottlenecks</a> ·
  <a href="#windows-settings">Settings</a> ·
  <a href="#progress">Progress</a> ·
  <a href="#run-it-on-windows">Run It</a> ·
  <a href="https://github.com/cronos20/Dioptase/blob/windows-7900xtx/WINDOWS_GUIDE.md">Windows Guide</a> ·
  <a href="#carnelian">Carnelian README</a>
</p>

> **Dioptase** is a fork of [Carnelian](https://github.com/android-imdad/Carnelian), which is itself a fork of [Strata](https://github.com/Niko1221/Strata). It records how far one **AMD Radeon RX 7900 XTX** (`gfx1100`, 24 GB) on **Windows 11** can be pushed with **Qwen4-35B-A3B**: every number below was measured on one PC, with its settings and limits next to it. The engine work is Carnelian's and Strata's. This page adds the Windows tuning and the measurements.

<details>
<summary><b>What's New</b> — 27 December 2026 · 16K to one million input tokens</summary>

- **27 Dec 2026** — At exactly one million input tokens, SC117 generated **183.5 tok/s**. A separate image and recall test passed at 1,041,518 tokens. [Speed tests](#16k-to-1m-input-tokens) · [Recall and vision](docs/bench-results/2026-12-27-community-rx7900xtx-windows-sc117-16k-1m/README.md#recall-and-vision)

- **21 Dec 2026, daily server on 512K with vision:**
  - The daily server now runs at 512K context and reads pictures: **8 of 8** test questions right, text speed unchanged. ([Vision](#vision), [decision](#decision-512k-with-vision))
- **21 Dec 2026, 256K and 512K context:**
  - The daily setup writes at the same speed from 32K to 512K context. A prompt of about 492,000 tokens is read at **5,745 to 5,885 tok/s** and answered at 196 to 210 tok/s. ([Tables](#32k-256k-and-512k-context))
- **21 Dec 2026, all experts in VRAM and 128K context:**
  - All 10,240 experts plus a drafter fit on 24 GB on a clean desktop. Decode steps get **6% shorter** with DFlash2 and **14% shorter** with MTP.
  - The daily server moved from 32K to **128K context** at the same speed.
  - A 30-minute run at 128K finished **598 of 598** requests. ([Details](https://github.com/cronos20/Dioptase/blob/de11d4a92027f47bb770b26847064d2f2c0dbd89/docs/bench-results/2026-12-21-community-rx7900xtx-windows-sc117-all-experts-mtp-128k/README.md))
- **20 Dec 2026, tuning sweep:**
  - DFlash2 window 6 with Fast Mode and a cap of 8,700 experts: **275.9 ± 6.3 tok/s** against 145.8 with Strata 0.1.85 on the same PC.
  - Keeping `STRATA_EXPERT_SLOTS_MAX=8700` in Fast Mode made the 8K prompt read **2.7× faster** (6,654 instead of 2,445 tok/s). ([Details](https://github.com/cronos20/Dioptase/blob/de11d4a92027f47bb770b26847064d2f2c0dbd89/docs/bench-results/2026-12-20-community-rx7900xtx-windows-sc117-dflash2-tuning/README.md))

</details>

---

## All Benchmarks

### 16K to 1M input tokens

At **1,000,000 input tokens**, SC117 generated a median **183.5 tok/s**. Individual 512-token replies ranged from **139.7 to 208.8 tok/s**. The first token arrived after **244.41 seconds** for a new prompt and **1.30 seconds** when the server could reuse 999,616 tokens. At the largest input of **1,048,056 tokens**, median generation was **170.7 tok/s**.

<p align="center">
  <img src="docs/bench-results/2026-12-27-community-rx7900xtx-windows-sc117-16k-1m/speed.svg" alt="Generation speed and time to first token from 16,384 to 1,048,056 input tokens. The linked report includes the data table." width="100%" />
</p>

NVIDIA AIPerf and EvalScope Perf sent **112 requests** to one RX 7900 XTX on Windows. Each size used the same experimental 1,048,576-token window with YaRN at 4×. The daily server remains at 512K with vision. A separate check returned all 13 requested fields across three million-token prompts, including an image code.

[Full tables and method](docs/bench-results/2026-12-27-community-rx7900xtx-windows-sc117-16k-1m/README.md) · [96 main requests](docs/bench-results/2026-12-27-community-rx7900xtx-windows-sc117-16k-1m/requests.csv) · [16 fresh reads](docs/bench-results/2026-12-27-community-rx7900xtx-windows-sc117-16k-1m/fresh.csv) · [Reproduction steps](docs/bench-results/2026-12-27-community-rx7900xtx-windows-sc117-16k-1m/README.md#verify-and-repeat)

### Earlier runs at 32K to 512K

The December 20–21 tests below varied the configured context window. The new tests above vary the amount of text actually sent. The workloads and GPU settings also differ.

<p align="center">
  <img src="docs/assets/dioptase-tables/all-benchmarks.svg" alt="Poster with every benchmark: writing speed, step time, prefill, first token, video memory and free RAM for 32 runs from 32K to 512K context. The same numbers follow as text." width="100%" />
</p>

<details>
<summary>All benchmarks as text, with the ranges</summary>

| Context | Setup | Run | Writing, tok/s | Step, ms | 8K prefill, tok/s | Longest prompt, prefill, tok/s | First token for it, s | Writing after it, tok/s | Engine VRAM, MiB | Free RAM, GiB |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 32K | Strata 0.1.85, MTP | 20 Dec | 145.8 | — | 526 | — | — | — | — | — |
| 32K | Windows branch, template settings | 20 Dec, 9,000 experts | 210.9 | — | 4,465 | — | — | — | — | — |
| 32K | **Daily setup** | plain build, 2 starts | 275.7–282.9 | 10.75–10.83 | 🟢&nbsp;**6,829–6,883** | 7,560 | 3.7 | 244–267 | 19,211–19,215 | 🟢&nbsp;**19.4** |
| 32K | Daily server | plain build, desktop apps open, 1 start | 262.4 | — | 6,640 | — | — | — | 19,215 | 9.8 |
| 32K | Daily setup, lab control | lab build, 3 starts | 272 | 11.03 | — | — | — | — | 🟢&nbsp;**19,211** | — |
| 32K | DFlash2, all experts | lab build, 3 starts | 297 | 10.38 | — | — | — | 273 | 21,719 | — |
| 32K | MTP, 8,700 experts | lab build, 3 starts | 272 | 9.98 | — | — | — | — | 19,509 | — |
| 32K | MTP, 9,200 experts | lab build, 1 start | — | 9.83 | — | — | — | — | 20,323 | — |
| 32K | MTP, 9,700 experts | lab build, 1 start | — | 10.06 | — | — | — | — | 21,137 | — |
| 32K | **MTP, all experts** | lab build, 3 starts | 🟢&nbsp;**303** | 🟢&nbsp;**9.54** | — | — | — | 🟢&nbsp;**292** | 22,017 | — |
| 32K | No draft model, all experts | lab build, 1 start | — | — | — | — | — | 177 | — | — |
| 64K | Daily setup | lab build, 2 starts | — | — | — | 7,336–7,382 | 🟢&nbsp;**8.0** | 233 | 🟢&nbsp;**19,267** | 13.3–13.7 |
| 64K | MTP, all experts | lab build, 2 starts | — | — | — | 7,309 | 8.1 | 242–249 | 22,064 | 13.1–13.3 |
| 64K | **MTP, all experts, KV on card** | lab build, 1 start | — | — | — | 🟢&nbsp;**7,408** | 🟢&nbsp;**8.0** | 🟢&nbsp;**267** | 22,392 | 🟢&nbsp;**13.7** |
| 128K | Daily setup | lab build, 2 starts | — | — | — | 7,019 | 17.7 | 221–223 | 19,366 | 11.7–12.2 |
| 128K | Daily server | plain build, desktop apps open, 1 start | 🟢&nbsp;**274.7** | — | 🟢&nbsp;**6,909** | — | — | — | 🟢&nbsp;**19,362** | 8.1 |
| 128K | Daily server with vision | plain build, 1 start | 272.0 | — | 6,830 | — | — | — | — | — |
| 128K | DFlash2, all experts | lab build, 1 start | — | — | — | 7,068 | 🟢&nbsp;**17.6** | 228 | 21,873 | 11.8 |
| 128K | MTP, all experts | lab build, 2 starts | — | — | — | 6,991–7,039 | 17.7–17.9 | 242–244 | 22,163 | 11.9 |
| 128K | **MTP, all experts, KV on card** | lab build, 2 starts | — | — | — | 🟢&nbsp;**7,063–7,105** | 🟢&nbsp;**17.5–17.6** | 🟢&nbsp;**252–257** | 22,640 | 🟢&nbsp;**12.9** |
| 256K | **Daily setup** | plain build, 2 starts | 276.4–280.7 | 10.88–10.95 | 6,716–6,881 | 6,591–6,598 | 33–37 | 197–218 | 19,559–19,563 | 12.7 |
| 512K | **Daily setup**, live since 21 Dec | plain build, 2 starts | 271.7–277.4 | 10.87–10.88 | 6,716–6,779 | 5,745–5,885 | 79–85 | 196–210 | 19,954–19,958 | 10.1 |
| 32K, sweep | Exact, MTP, min-p 0.5 | plain build, 3 starts | 232.4 | 🟢&nbsp;**10.12** | 🟢&nbsp;**6,727** | — | — | — | — | — |
| 32K, sweep | Fast, MTP, min-p 0.3 | plain build, 3 starts | 237.2 | 11.94 | 1,679 | — | — | — | — | — |
| 32K, sweep | Fast, MTP, min-p 0.5 | plain build, 3 starts | 240.2 | 11.96 | 1,688 | — | — | — | — | — |
| 32K, sweep | Exact, DFlash2 | plain build, 3 starts | 242.7 | 12.57 | 6,648 | — | — | — | — | — |
| 32K, sweep | Fast, MTP, no CPU share | min-p 0.3, plain build, 3 starts | 243.3 | 11.78 | 1,761 | — | — | — | — | — |
| 32K, sweep | Fast, DFlash2, no cap | plain build, 3 starts | 254.6 | 12.11 | 2,445 | — | — | — | — | — |
| 32K, sweep | **Fast, DFlash2, cap 8,700** | 3 starts, became the daily setup | 🟢&nbsp;**275.9** | 10.99 | 6,654 | — | — | — | — | — |
| 32K, too big | Control, everything fits | DFlash2, 20 Dec | — | 🟢&nbsp;**11.76–11.81** | — | — | — | — | — | — |
| 32K, too big | All 10,240 loaded | about 1,200 MiB too much | — | 16.44 | — | — | — | — | — | — |
| 32K, too big | 9,599 of 10,240 loaded | about 1,140 MiB too much | — | 17.73 | — | — | — | — | — | — |

</details>

*RX 7900 XTX 24 GB (power limit +12%, memory 2,598 MHz, not stock) · Ryzen 9 7950X · 64 GB DDR5-6000 · Windows 11 · Adrenalin 26.10.1 · Qwen4-35B-A3B SC117 (abliterated community fine-tune) `UD-IQ4_XS` · BetterBench 26.12.1.1, thinking high, Fast Mode, desktop apps closed.*

> **How to read it.** A **green box** marks the best score of its block (🟢 in the text versions): the fastest, the lowest memory use or the most correct. A range counts by its middle value and ties are all marked. Rows with close scores can swap places in another run. "All experts" means all 10,240 experts stay in VRAM, the daily setup keeps 8,700 there. The lab build is explained under [32K context](#32k-context), and in the tables below it is marked †.

*The blocks come from different days and builds, so compare inside a block first. The longest prompt differs by context: about 30K tokens at 32K (28.6K for the three "all experts" rows), 58.9K at 64K, 122K at 128K, 245K at 256K and 492K at 512K. Writing is the BetterBench median, "after it" is the speed of the answer that follows the longest prompt. The daily server's own step readings come from another, shorter check and stand in [its table](#the-daily-server-32k-against-128k). Free RAM is the lowest reading of a run on a PC with 63.7 GiB. In the two curves the daily setup runs at 256K context, its last point at 512K, MTP at 128K and the run without a draft model at 32K.*

The same results in detail, one fold per topic:

### 32K, 256K and 512K context

The daily setup (DFlash2, window 6, 8,700 experts in VRAM) on the plain `8efa7e9` build, fresh boot, browsers closed. Only `--max-context` changed. The context size alone hardly changes the speed: steps are about 1% longer at 512K than at 32K. The model found **30 of 30** hidden facts, including all three in a prompt of about 492,000 tokens, both times.

<details>
<summary><b>Show the 4 tables</b></summary>
<br/>

<p align="center">
  <img src="docs/assets/dioptase-tables/context-speed.svg" alt="Speed at 32K, 256K and 512K. BetterBench, daily setup, plain build. The same table follows as text." width="100%" />
</p>

<details>
<summary>Speed at 32K, 256K and 512K as text</summary>

| Context | Starts | Step, ms | Tokens per step | Writing, tok/s | First token, ms | Load, s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 32K | 2 | 🟢&nbsp;**10.75–10.83** | 🟢&nbsp;**2.79–2.84** | 🟢&nbsp;**275.7–282.9** | 🟢&nbsp;**160–170** | 🟢&nbsp;**19–21** |
| 256K | 2 | 10.88–10.95 | 2.77–2.83 | 276.4–280.7 | 162–175 | 21–22 |
| 512K ◇ | 2 | 10.87–10.88 | 2.74–2.79 | 271.7–277.4 | 170–180 | 21 |

</details>

<p align="center">
  <img src="docs/assets/dioptase-tables/context-prefill.svg" alt="Prefill at 32K, 256K and 512K. tok/s by prompt size, daily setup, plain build. The same table follows as text." width="100%" />
</p>

<details>
<summary>Prefill at 32K, 256K and 512K as text</summary>

| Prefill, tok/s | 32K | 256K | 512K ◇ |
| --- | ---: | ---: | ---: |
| ~66 tokens | 🟢&nbsp;**367–388** | 361–367 | 🟢&nbsp;**367–388** |
| ~2K | 🟢&nbsp;**4,967–5,151** | 4,828–5,000 | 4,774–4,996 |
| ~4K | 🟢&nbsp;**6,356–6,457** | 6,060–6,156 | 6,155–6,353 |
| ~8K | 🟢&nbsp;**6,829–6,883** | 6,716–6,881 | 6,716–6,779 |
| ~16K | 🟢&nbsp;**7,207–7,225** | 7,177–7,203 | 7,144–7,184 |
| ~30K | 🟢&nbsp;**7,560** | 7,436–7,454 | 7,436–7,453 |
| ~122K | — | 7,103–7,111 | — |
| ~245K | — | 🟢&nbsp;**6,591–6,598** | 6,586–6,590 |
| ~492K | — | — | 5,745–5,885 |

</details>

<p align="center">
  <img src="docs/assets/dioptase-tables/context-prompts.svg" alt="First token and writing by prompt size. Daily setup at 32K, 256K and 512K. The same table follows as text." width="100%" />
</p>

<details>
<summary>First token and writing by prompt size as text</summary>

| Prompt | First token, 32K, s | First token, 256K, s | First token, 512K, s ◇ | Writing, 32K, tok/s | Writing, 256K, tok/s | Writing, 512K, tok/s ◇ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ~66 tokens | 🟢&nbsp;**0.17** | 0.18 | 0.16–0.21 | 209–212 | 🟢&nbsp;**210–213** | 208–211 |
| ~4K | 🟢&nbsp;**0.6** | 0.65 | 0.62–0.69 | 🟢&nbsp;**259–264** | 242–249 | 239–244 |
| ~30K | 🟢&nbsp;**3.7** | 4.2 | 4.1–4.3 | 🟢&nbsp;**244–267** | 240–253 | 248–255 |
| ~122K | — | 17.2–18.3 | — | — | 233–236 | — |
| ~245K | — | 🟢&nbsp;**33–37** | 36–37 | — | 197–218 | 🟢&nbsp;**215–219** |
| ~492K | — | — | 79–85 | — | — | 196–210 |

</details>

<p align="center">
  <img src="docs/assets/dioptase-tables/context-memory.svg" alt="Memory at 32K, 256K and 512K. After the longest prompts, on a PC with 63.7 GiB of RAM. The same table follows as text." width="100%" />
</p>

<details>
<summary>Memory at 32K, 256K and 512K as text</summary>

| Context | Engine VRAM, MiB | Card peak, MiB | Card free, MiB | Pinned RAM, MiB | Engine RAM, GiB | Free RAM, GiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 32K | 🟢&nbsp;**19,211–19,215** | 20,799 | 3,761 | 🟢&nbsp;**18,442** | 🟢&nbsp;**36.0** | 🟢&nbsp;**19.4** |
| 256K | 19,559–19,563 | 🟢&nbsp;**20,769** | 🟢&nbsp;**3,791** | 21,082 | 43.2–46.4 | 12.7 |
| 512K ◇ | 19,954–19,958 | 21,678 | 2,882 | 23,722 | 45.5–51.4 | 10.1 |

</details>

*A range is the lower and the higher of 2 starts, or of every run of that size for the first token. ◇ The two 512K starts are four hours apart, and the card's tuning was changed in between. A start between them was cut off by a PC reset and is not counted. The ~30K prompt was slightly shorter at 32K, so its first token is not a like-for-like win. Free RAM is the lowest reading at the end of a run. It went down to 8.7 GiB during the 512K runs.*

</details>

### Prefill

Prefill is how fast the prompt is read before the first token appears. The daily server reads an 8K prompt at **6,909 tok/s**, 13 times as fast as Strata 0.1.85 on the same PC.

<details>
<summary><b>Show the 3 tables</b></summary>
<br/>

<p align="center">
  <img src="docs/assets/dioptase-tables/prefill-8k.svg" alt="Prefill, 8K prompt. 32K context unless named. The same table follows as text." width="100%" />
</p>

<details>
<summary>Prefill, 8K prompt as text</summary>

| Setup, 8K prompt | Run | Prefill, tok/s | Against Strata |
| --- | --- | ---: | ---: |
| Strata 0.1.85, MTP | 20 Dec | 526 | 1.0× |
| Windows branch, template settings | 20 Dec | 4,465 | 8.5× |
| Fast, MTP, min-p 0.3 | 20 Dec | 1,679 | 3.2× |
| Fast, MTP, min-p 0.5 | 20 Dec | 1,688 | 3.2× |
| Fast, MTP, min-p 0.3, no CPU share | 20 Dec | 1,761 | 3.3× |
| Fast, DFlash2, no cap | 20 Dec | 2,445 | 4.6× |
| Exact, DFlash2 | 20 Dec | 6,648 | 12.6× |
| Exact, MTP, min-p 0.5 | 20 Dec | 6,727 | 12.8× |
| **Daily setup:** Fast, DFlash2, cap 8,700 | 20 Dec | 6,654 | 12.7× |
| Daily server, DFlash2, 32K context | 21 Dec | 6,640 | 12.6× |
| **Daily server, DFlash2, 128K context** | 21 Dec | 🟢&nbsp;**6,909** | 🟢&nbsp;**13.1×** |

</details>

*Fast Mode without a cap on the experts loses most of the prefill speed on this card. The cap of 8,700 experts brings it back. The arms with all experts in VRAM have no 8K reading.*

<p align="center">
  <img src="docs/assets/dioptase-tables/prefill-size.svg" alt="Prefill by prompt size. The daily setup, 8,700 experts. The same table follows as text." width="100%" />
</p>

<details>
<summary>Prefill by prompt size as text</summary>

| Prompt, tokens | Context | Prefill, tok/s | First token, s |
| --- | --- | ---: | ---: |
| ~66 | 64K † | 367–406 | 0.16–0.18 |
| ~4K | 32K | ~6,300 | 0.6 |
| ~8K | 128K | 6,909 | — |
| ~16K | 32K | ~7,200 | 2.2 |
| ~30K | 32K | ~7,400 | 4.0 |
| ~58.9K | 64K † | 7,336–7,382 | 8.0 |
| ~77.0K | 128K | 🟢&nbsp;**7,448** | — |
| ~121.2K | 128K | 7,156 | — |
| ~122.2K | 128K † | 7,019 | 17.7 |

</details>

*Rows without † ran on the plain build and come from different runs, so small differences between rows mean little. A very short prompt shows a low rate, but its first token still arrives in under 0.2 s.*

<p align="center">
  <img src="docs/assets/dioptase-tables/prefill-long.svg" alt="Prefill and first token at 64K and 128K. Short prompt: about 66 tokens. Largest prompt: about 58,900 tokens at 64K, about 122,200 at 128K. The same table follows as text." width="100%" />
</p>

<details>
<summary>Prefill and first token at 64K and 128K as text</summary>

| Setup † | Prefill, short, tok/s | Prefill, largest, tok/s | First token, short, ms | First token, largest, s | Same prompt again, s | Follow-up, s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 64K, daily setup | 367–406 | 7,336–7,382 | 160–180 | 🟢&nbsp;**8.0** | 0.07–0.09 | 0.26–0.28 |
| 64K, MTP, all experts | 412–433 | 7,309 | 150–160 | 8.1 | 0.04–0.05 | 0.24–0.26 |
| **64K, MTP, all experts, KV on the card** ◇ | 🟢&nbsp;**464** | 🟢&nbsp;**7,408** | 🟢&nbsp;**140** | 🟢&nbsp;**8.0** | 🟢&nbsp;**0.04** | 🟢&nbsp;**0.21** |
| 128K, daily setup | 347–388 | 7,019 | 170–190 | 17.7 | 🟢&nbsp;**0.07** | 0.31–0.32 |
| 128K, DFlash2, all experts ◇ | 388 | 7,068 | 170 | 17.6 | 🟢&nbsp;**0.07** | 0.32 |
| 128K, MTP, all experts | 🟢&nbsp;**412–433** | 6,991–7,039 | 🟢&nbsp;**150–160** | 17.7–17.9 | 🟢&nbsp;**0.06–0.08** | 0.29–0.32 |
| **128K, MTP, all experts, KV on the card** | 388 | 🟢&nbsp;**7,063–7,105** | 170 | 🟢&nbsp;**17.5–17.6** | 🟢&nbsp;**0.06–0.08** | 🟢&nbsp;**0.24–0.25** |

</details>

*A range is the lower and the higher of 2 starts, ◇ marks 1 start. "Same prompt again" and the follow-up are fast because the engine keeps the conversation in its cache.*

</details>

### Long context, 64K and 128K

The daily setup against all experts on the card, with prompts up to the full window. The largest prompt at 128K is read in under 18 seconds by every setup.

<details>
<summary><b>Show the 4 tables</b></summary>
<br/>

Writing speed by prompt size, tok/s. A range is the lower and the higher of 2 starts. ◇ marks 1 start.

<p align="center">
  <img src="docs/assets/dioptase-tables/long-writing.svg" alt="Writing speed by prompt size. tok/s, 64K and 128K ranked separately. The same table follows as text." width="100%" />
</p>

<details>
<summary>Writing speed by prompt size as text</summary>

| Setup † | ~66 tokens | ~3.9K | ~31.5K | ~58.9K | ~122.2K |
| --- | ---: | ---: | ---: | ---: | ---: |
| 64K, daily setup | 205–213 | 244–256 | 248–251 | 233 | — |
| 64K, MTP, all experts | 235–238 | 281–296 | 286–287 | 242–249 | — |
| **64K, MTP, all experts, KV on the card** ◇ | 🟢&nbsp;**243** | 🟢&nbsp;**309** | 🟢&nbsp;**294** | 🟢&nbsp;**267** | — |
| 128K, daily setup | 208–211 | 245–251 | 230–260 | 245–252 | 221–223 |
| 128K, DFlash2, all experts ◇ | 220 | 253 | 262 | 🟢&nbsp;**273** | 228 |
| 128K, MTP, all experts | 234–238 | 300–308 | 🟢&nbsp;**281–299** | 253–259 | 242–244 |
| **128K, MTP, all experts, KV on the card** | 🟢&nbsp;**236–240** | 🟢&nbsp;**313–315** | 274–289 | 256–283 | 🟢&nbsp;**252–257** |

</details>

Card memory and recall with the largest prompt. The recall test hides three facts in it. Reading speed and first token are under [Prefill](#prefill).

<p align="center">
  <img src="docs/assets/dioptase-tables/long-reading.svg" alt="Card memory and recall. Largest prompt: about 58,900 tokens at 64K, about 122,200 at 128K. The same table follows as text." width="100%" />
</p>

<details>
<summary>Card memory and recall as text</summary>

| Setup † | Card peak, MiB | Card free, MiB | Facts found |
| --- | ---: | ---: | :---: |
| 64K, daily setup | 🟢&nbsp;**20,605** | 🟢&nbsp;**3,955** | 🟢&nbsp;**3 / 3** |
| 64K, MTP, all experts | 23,388 | 1,172 | 🟢&nbsp;**3 / 3** |
| 64K, MTP, all experts, KV on the card ◇ | 23,743 | 817 | 🟢&nbsp;**3 / 3** |
| 128K, daily setup | 🟢&nbsp;**20,723** | 🟢&nbsp;**3,837** | 🟢&nbsp;**3 / 3** |
| 128K, DFlash2, all experts ◇ | 23,286 | 1,274 | 🟢&nbsp;**3 / 3** |
| 128K, MTP, all experts | 23,542 | 1,018 | 🟢&nbsp;**3 / 3** |
| 128K, MTP, all experts, KV on the card | 23,965 | 595 | 🟢&nbsp;**3 / 3** |

</details>

<p align="center">
  <img src="docs/assets/dioptase-tables/memory.svg" alt="Memory. 64K and 128K ranked separately. The same table follows as text." width="100%" />
</p>

<details>
<summary>Memory as text</summary>

| Setup † | Engine VRAM, MiB | Engine RAM, GiB | Free RAM of 63.7 GiB |
| --- | ---: | ---: | ---: |
| 64K, daily setup | 🟢&nbsp;**19,267** | 🟢&nbsp;**38.2** | 13.3–13.7 |
| 64K, MTP, all experts | 22,064 | 40.9 | 13.1–13.3 |
| 64K, MTP, all experts, KV on the card | 22,392 | 40.3 | 🟢&nbsp;**13.7** |
| 128K, daily setup | 🟢&nbsp;**19,366** | 🟢&nbsp;**39.7–39.8** | 11.7–12.2 |
| 128K, DFlash2, all experts | 21,873 | 42.2 | 11.8 |
| 128K, MTP, all experts | 22,163 | 42.5 | 11.9 |
| 128K, MTP, all experts, KV on the card | 22,640 | 41.3 | 🟢&nbsp;**12.9** |

</details>

<p align="center">
  <img src="docs/assets/dioptase-tables/prompt-size.svg" alt="Step time against prompt size. 128K, MTP, all experts, 1 start. The same table follows as text." width="100%" />
</p>

<details>
<summary>Step time against prompt size as text</summary>

| Prompt | ~66 tokens | ~3.9K | ~31.5K | ~58.9K | ~122.2K |
| --- | ---: | ---: | ---: | ---: | ---: |
| Step, ms | 🟢&nbsp;**9.23** | 10.26 | 11.28 | 11.17 | 11.62 |
| Tokens per step | 2.17 | 3.06 | 🟢&nbsp;**3.28** | 2.79 | 2.79 |

</details>

</details>

### The daily server, 32K against 128K

The plain `8efa7e9` build with normal desktop apps open. Only `--max-context` changed. One start each.

<details>
<summary><b>Show the table</b></summary>
<br/>

<p align="center">
  <img src="docs/assets/dioptase-tables/daily-server.svg" alt="The daily server, 32K against 128K. Plain 8efa7e9 build, desktop apps open, one start each. The same table follows as text." width="100%" />
</p>

<details>
<summary>The daily server, 32K against 128K as text</summary>

| Reading | 32K | 128K |
| --- | ---: | ---: |
| Decode step, 3 readings | 🟢&nbsp;**10.39 / 10.16 / 10.18 ms** | 10.29 / 10.18 / 10.40 ms |
| Writing (BetterBench) | 262.4 tok/s | 🟢&nbsp;**274.7 tok/s** |
| 8K prefill | 6,640 tok/s | 🟢&nbsp;**6,909 tok/s** |
| Engine VRAM | 🟢&nbsp;**19,215 MiB** | 19,362 MiB |
| Lowest free RAM | 🟢&nbsp;**9.8 GiB** | 8.1 GiB |

</details>

*These steps come from a short fixed prompt, so do not compare them with the [32K context](#32k-context) table. The differences in step time, writing and reading are within what one start can move. On this server a 121,163-token prompt was read at 7,156 tok/s and answered at 183 tok/s.*

</details>

### Decision: 512K with vision

The daily server has run at **512K context with vision** since 21 December 2026. It writes about as fast as at 128K, and the price is about 4 GiB more pinned RAM. That leaves enough RAM on this 64 GB PC. All other settings stay the same.

<details>
<summary><b>Show the table</b></summary>
<br/>

<p align="center">
  <img src="docs/assets/dioptase-tables/daily-512k.svg" alt="The daily server, 128K against 512K. Both with vision, plain 8efa7e9 build, one start each. The same table follows as text." width="100%" />
</p>

<details>
<summary>The daily server, 128K against 512K as text</summary>

| Reading | 128K, vision | 512K, vision |
| --- | ---: | ---: |
| Decode step at start | 🟢&nbsp;**9.96 ms** | 10.03 ms |
| Experts in VRAM | 🟢&nbsp;**8,700** | 🟢&nbsp;**8,700** |
| Free VRAM after load | 🟢&nbsp;**3,949 MiB** | 3,415 MiB |
| KV cache in pinned RAM | 🟢&nbsp;**1.29 GiB** | 5.16 GiB |
| Free RAM, idle | 🟢&nbsp;**19.2 GiB** | 16.7 GiB |

</details>

*After the switch, a 32,751-token prompt was read at 7,758 tok/s and its hidden fact was found. A picture question was also answered correctly. Some experts in RAM are an accepted cost: this setup always keeps 1,540 of 10,240 there. If the card overfills, steps get 40 to 52% longer, [measured at 32K](#experts-on-the-card). The December 21 run ended before a 492K vision test. [A later test](docs/bench-results/2026-12-27-community-rx7900xtx-windows-sc117-16k-1m/README.md#recall-and-vision) returned five row values and an image code correctly at 492,164 input tokens.*

</details>

### 30 minutes at 128K

MTP with all experts, 1 start. Three coding tasks repeat, which suits a drafter, so these are not normal writing speeds.

<details>
<summary><b>Show the table</b></summary>
<br/>

<p align="center">
  <img src="docs/assets/dioptase-tables/soak.svg" alt="30 minutes at 128K. MTP, all experts, 1 start, three repeating coding tasks. The same table follows as text." width="100%" />
</p>

<details>
<summary>30 minutes at 128K as text</summary>

| Item | Result |
| --- | ---: |
| Requests completed / failed | 🟢&nbsp;**598 / 0** |
| Tokens written | 507,035 |
| Writing, first 5 min / last 5 min | 312 / 🟢&nbsp;**339** tok/s |
| Tool-call cases correct | 298 of 300 |
| Coding jobs with tests passed | 79 of 100 |
| Card peak | 23,520 of 24,560 MiB |
| Temperature peaks, GPU / hotspot / memory | 51 / 76 / 78 °C |

</details>

---

</details>

### 32K context

Four setups, three fresh server starts each: MTP with all experts on the card has the shortest step, **9.54 ms**, and writes at **303 tok/s**.

<details>
<summary><b>Show the dashboard and 3 tables</b></summary>
<br/>

<p align="center">
  <img src="docs/assets/dioptase-windows-benchmarks.svg" alt="Dioptase benchmark dashboard: writing speed, step time, speed by prompt size and video memory on one RX 7900 XTX" width="100%" />
</p>

<p align="center">
  <img src="docs/assets/dioptase-tables/32k.svg" alt="32K context. BetterBench median and decode step. The same table follows as text." width="100%" />
</p>

<details>
<summary>32K context as text</summary>

| Setup | Experts in VRAM | Step, ms | Writing, tok/s | Against Strata | 8K prefill, tok/s | Engine VRAM, MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Strata 0.1.85, MTP *(20 Dec)* | — | — | 145.8 | — | 526 | — |
| Windows branch, template settings *(20 Dec)* | 9,000 | — | 210.9 | +45% | 4,465 | — |
| **Daily setup:** DFlash2, window 6 † | 8,700 | 11.03 | 272 | +87% | 🟢&nbsp;**6,654** ‡ | 🟢&nbsp;**19,211** |
| MTP, window 5 † | 8,700 | 9.98 | 272 | +87% | — | 19,509 |
| DFlash2, window 6 † | 10,240 (all) | 10.38 | 297 | +104% | — | 21,719 |
| **MTP, window 5** † | 10,240 (all) | 🟢&nbsp;**9.54** | 🟢&nbsp;**303** | 🟢&nbsp;**+108%** | — | 22,017 |

</details>

*† Average of 3 fresh server starts, on a lab build: the `windows-7900xtx` code at `8efa7e9` plus optional kernel variants that were switched off. All experts in VRAM is not yet measured on the plain build. Between identical starts the step time moves by about 2% and the BetterBench median by up to 9%, so compare step time first. A dash means not measured in that round. Writing is the BetterBench median. ‡ Measured 20 Dec on the plain build.*

<p align="center">
  <img src="docs/assets/dioptase-tables/every-start.svg" alt="Every start. 32K context, three fresh server starts per setup. The same table follows as text." width="100%" />
</p>

<details>
<summary>Every start as text</summary>

| Setup † | Step ms, start 1 | Start 2 | Start 3 | tok/s, start 1 | Start 2 | Start 3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Daily setup: DFlash2, 8,700 experts | 11.05 | 11.09 | 10.94 | 269.0 | 270.2 | 276.9 |
| MTP, 8,700 experts | 10.09 | 10.00 | 9.84 | 268.8 | 274.9 | 273.3 |
| DFlash2, all experts | 10.51 | 10.34 | 10.30 | 297.4 | 295.2 | 298.3 |
| **MTP, all experts** | 🟢&nbsp;**9.53** | 🟢&nbsp;**9.59** | 🟢&nbsp;**9.49** | 🟢&nbsp;**299.7** | 🟢&nbsp;**298.3** | 🟢&nbsp;**311.8** |

</details>

<p align="center">
  <img src="docs/assets/dioptase-tables/tokens.svg" alt="Tokens per step and a 1,500-token answer. 32K context, average of 3 starts. The same table follows as text." width="100%" />
</p>

<details>
<summary>Tokens per step and a 1,500-token answer as text</summary>

| Setup † | Tokens per step | ms per token | After a long prompt | After a short prompt |
| --- | ---: | ---: | ---: | ---: |
| Daily setup: DFlash2, 8,700 experts | 🟢&nbsp;**2.76** | 4.00 | 5.52 s | 6.87 s |
| MTP, 8,700 experts | 2.54 | 3.93 | 5.25 s | 6.59 s |
| DFlash2, all experts | 2.75 | 3.77 | 5.38 s | 6.53 s |
| **MTP, all experts** | 2.65 | 🟢&nbsp;**3.60** | 🟢&nbsp;**5.01 s** | 🟢&nbsp;**5.94 s** |

</details>

</details>

### Experts on the card

MTP at 32K. 500 experts cost about 815 MiB, and most of the gain arrives only with all of them on the card.

<details>
<summary><b>Show the 2 tables</b></summary>
<br/>

<p align="center">
  <img src="docs/assets/dioptase-tables/expert-cap.svg" alt="Experts on the card. MTP at 32K. The same table follows as text." width="100%" />
</p>

<details>
<summary>Experts on the card as text</summary>

| Experts in VRAM | Starts | Step, ms | ms per token | Long / short answer, s | Engine VRAM, MiB |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 8,700 | 3 | 9.98 | 3.93 | 5.25 / 6.59 | 🟢&nbsp;**19,509** |
| 9,200 | 1 | 9.83 | 3.92 | 5.11 / 6.78 | 20,323 |
| 9,700 | 1 | 10.06 | 3.78 | 5.13 / 6.36 | 21,137 |
| **10,240 (all)** | 3 | 🟢&nbsp;**9.54** | 🟢&nbsp;**3.60** | 🟢&nbsp;**5.01 / 5.94** | 22,017 |

</details>

<p align="center">
  <img src="docs/assets/dioptase-tables/overflow.svg" alt="What happens when they do not fit. 20 December, DFlash2, 32K. The same table follows as text." width="100%" />
</p>

<details>
<summary>What happens when they do not fit as text</summary>

| Run | Over the card's 24,560 MiB | Step, ms | Control, ms | Slower by |
| --- | ---: | ---: | ---: | ---: |
| 9,599 of 10,240 experts loaded | about 1,140 MiB | 17.73 | 🟢&nbsp;**11.78** | 51% |
| All 10,240 loaded | about 1,200 MiB | 16.44 | 🟢&nbsp;**11.76 / 11.81** | about 40% |

</details>

</details>

### What a drafter adds

All experts on the card, 32K, 1 start each. The engine's own suffix lookup stayed on in the first row.

<details>
<summary><b>Show the table</b></summary>
<br/>

<p align="center">
  <img src="docs/assets/dioptase-tables/drafter.svg" alt="What a drafter adds. All experts on the card, 32K, 1 start each, writing in tok/s. The same table follows as text." width="100%" />
</p>

<details>
<summary>What a drafter adds as text</summary>

| Setup † | Short prompt, tok/s | ~3.9K | ~28.6K | Tokens per step | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| No draft model | 160 | 181 | 177 | 1.02 / 1.26 / 1.31 | — |
| DFlash2 Q8 | 217 | 265 | 273 | 🟢&nbsp;**2.13** / 2.95 / 2.96 | +36 / +46 / +54% |
| **MTP** | 🟢&nbsp;**239** | 🟢&nbsp;**298** | 🟢&nbsp;**292** | 2.11 / 🟢&nbsp;**2.96** / 🟢&nbsp;**3.15** | 🟢&nbsp;**+49 / +65 / +65%** |

</details>

</details>

### Vision

The daily server also reads pictures. The picture reader runs on the CPU, so all the video memory stays with the model. It answered **8 of 8** test questions correctly, and text speed did not change beyond normal variation. Measured on 21 December 2026 on the daily setup with 128K context, one start, thinking high.

<details>
<summary><b>Show the 2 tables</b></summary>
<br/>

<p align="center">
  <img src="docs/assets/dioptase-tables/vision-pictures.svg" alt="Picture tests. Daily setup with vision, 128K, one start. The same table follows as text." width="100%" />
</p>

<details>
<summary>Picture tests as text</summary>

| Picture test | Expected | Result | Image tokens | First token, s | Writing, tok/s |
| --- | --- | :---: | ---: | ---: | ---: |
| Four coloured squares | 4 colours in the right places | ✅ | 256 | 1.57 | 252 |
| Screenshot with small text and numbers | 6 lines, word for word | ✅ | 140 | 0.87 | 301 |
| Bar chart | 5 labels and values | ✅ | 247 | 1.55 | 300 |
| Count two kinds of shapes | 7 circles, 4 squares | ✅ | 247 | 1.53 | 367 |
| Small photo collage, 280 × 175 pixels | 3 scenes described | ✅ | 45 | 0.43 | 237 |
| Two pictures, find the difference | The one changed colour | ✅ | 512 | 1.61 | 308 |
| Follow-up question on the chart | Highest, lowest, difference | ✅ | cached | 0.18 | 294 |
| Plain sum right after, 47 × 86 | 4,042 | ✅ | — | 0.14 | 400 |

</details>

*The expected answers were written before the test. First token includes reading the picture. The follow-up reused the picture from the cache.*

<p align="center">
  <img src="docs/assets/dioptase-tables/vision-speed.svg" alt="Text speed with and without vision. Daily setup, 128K, one start each. The same table follows as text." width="100%" />
</p>

<details>
<summary>Text speed with and without vision as text</summary>

| Reading | Without vision | With vision |
| --- | ---: | ---: |
| Decode step | 9.83–9.94 ms | 🟢&nbsp;**9.82–9.93 ms** |
| Writing (BetterBench) | 🟢&nbsp;**275.6 tok/s** | 272.0 tok/s |
| First token, short prompt | 165 ms | 🟢&nbsp;**164 ms** |
| 2K prefill | 5,003 tok/s | 🟢&nbsp;**5,063 tok/s** |
| 8K prefill | 6,815 tok/s | 🟢&nbsp;**6,830 tok/s** |
| 16K prefill | 7,246 tok/s | 🟢&nbsp;**7,253 tok/s** |
| Free VRAM after load | 🟢&nbsp;**3,973 MiB** | 3,949 MiB |
| Free RAM | 🟢&nbsp;**20.0 GiB** | 19.2 GiB |

</details>

*The reader takes about 0.9 GB of RAM. It is `strata-vision`, built for the CPU from `terminal/tools/vision` of the same code, with the `mmproj-F16.gguf` file of the base model. In the server's config it is one `vision` section: `gpu` false, `max_tokens` 1024, `threads` 16.*

</details>

### Output checks

0 to 2 of 22 fixed questions were flagged per run at 32K, 64K and 128K, and every tool call at 64K and 128K was right.

<details>
<summary><b>Show the table</b></summary>
<br/>

<p align="center">
  <img src="docs/assets/dioptase-tables/checks.svg" alt="Output checks. Fixed questions and tool calls. The same table follows as text." width="100%" />
</p>

<details>
<summary>Output checks as text</summary>

| Setup † | Runs | Answers flagged, of 22 per run | Tool cases |
| --- | ---: | ---: | ---: |
| 32K, DFlash2, all experts | 2 | 🟢&nbsp;**0 / 0** | 🟢&nbsp;**none flagged** |
| 32K, MTP, 8,700 experts | 2 | 1 / 0 | 🟢&nbsp;**none flagged** |
| 32K, MTP, all experts | 2 | 2 / 2 | 🟢&nbsp;**none flagged** |
| 64K and 128K, daily setup | 1 each | 2 / 2 | 🟢&nbsp;**6 of 6** each |
| 64K and 128K, MTP, all experts | 1 each | 2 / 2 | 🟢&nbsp;**6 of 6** each |

</details>

*The flagged answers were read. One kind is a story without the exact word the check looks for, the other is correct maths cut off by the 300-token limit.*

</details>

### How the daily setup was chosen

20 December, 32K, 3 starts per row, plain build, desktop apps open. These rows are not comparable with the 21 December tables.

<details>
<summary><b>Show the table</b></summary>
<br/>

<p align="center">
  <img src="docs/assets/dioptase-tables/chosen.svg" alt="How the daily setup was chosen. 20 December, 32K, 3 starts per row, plain build. The same table follows as text." width="100%" />
</p>

<details>
<summary>How the daily setup was chosen as text</summary>

| Setup | Writing, tok/s | Step, ms | Tokens per step | 8K prefill, tok/s | Long job, s | Short job, s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Fast, DFlash2, cap 8,700** | 🟢&nbsp;**275.9 ± 6.3** | 10.99 | 2.75 | 6,654 | 🟢&nbsp;**8.7** | 🟢&nbsp;**7.1** |
| Fast, DFlash2, no cap | 254.6 ± 7.0 | 12.11 | 2.75 | 2,445 | 11.9 | 7.9 |
| Fast, MTP, min-p 0.3, no CPU share | 243.3 ± 10.8 | 11.78 | 2.64 | 1,761 | 14.4 | 7.7 |
| Exact, DFlash2 | 242.7 ± 4.8 | 12.57 | 🟢&nbsp;**2.77** | 6,648 | 9.5 | 7.9 |
| Fast, MTP, min-p 0.5 | 240.2 ± 6.0 | 11.96 | 2.65 | 1,688 | 14.5 | 7.9 |
| Fast, MTP, min-p 0.3 | 237.2 ± 7.1 | 11.94 | 2.62 | 1,679 | 14.7 | 8.0 |
| Exact, MTP, min-p 0.5 | 232.4 ± 2.5 | 🟢&nbsp;**10.12** | 2.22 | 🟢&nbsp;**6,727** | 9.3 | 7.8 |

</details>

*Exact and Fast are the Windows branch's two modes. Exact Mode gives the same words on every run, Fast Mode can word two identical requests differently. The Fast rows with MTP ran without the cap.*

</details>

### Tried without a gain

Eleven changes, each measured against its own control run. None of them stayed.

<details>
<summary><b>Show the table</b></summary>
<br/>

<p align="center">
  <img src="docs/assets/dioptase-tables/no-gain.svg" alt="Tried without a gain. Each change against its control run. The same table follows as text." width="100%" />
</p>

<details>
<summary>Tried without a gain as text</summary>

| Change | Starts | Result | Control |
| --- | ---: | ---: | ---: |
| DFlash2 window 5 | 3 | 265.4–273.6 tok/s | 🟢&nbsp;**273.2–287.4** |
| DFlash2 window 8 | 3 | 261.8–265.3 tok/s | 🟢&nbsp;**273.2–287.4** |
| Merged expert launches † | 1 | 296.1 tok/s | 🟢&nbsp;**295.2–298.3** |
| MTP window 4 † | 1 | 3.68 ms per token | 🟢&nbsp;**3.58–3.62** |
| MTP min-p 0.3 † | 1 | 3.72 ms per token | 🟢&nbsp;**3.58–3.62** |
| MTP min-p 0.7 † | 1 | 3.67 ms per token | 🟢&nbsp;**3.58–3.62** |
| VRAM reserve 768 MiB | 1 | 230.0 tok/s | 🟢&nbsp;**237.1** |
| Embeddings in VRAM | 1 | 240.0 tok/s | 🟢&nbsp;**251.0** |
| Speculation cost rule off | 2 | 233.2 / 226.5 tok/s | 🟢&nbsp;**251.0** |
| Queue flush at 50 or 200 µs | 1 each | 171–180 tok/s | 🟢&nbsp;**251.0** |
| 8-bit hyper-connection link | 1 | 142.9 tok/s | 🟢&nbsp;**251.0** |

</details>

*MTP window 6 is the one open lead: 3.53 ms per token in one start, not confirmed.*

---

</details>

## Where a Step Goes

<p align="center">
  <img src="docs/assets/dioptase-inside-the-numbers.svg" alt="Where a decode step goes, what a drafter adds, experts on the card and how the daily setup was chosen" width="100%" />
</p>

One decode step with DFlash2, measured with the engine's timers on (12.8 ms with timers, 20 December).

<details>
<summary>Step shares as text</summary>

| Part | Share | |
| --- | ---: | --- |
| **Expert matmuls and combine** | 28% | ████████████████████████████ |
| Recurrent attention (GDN) | 18% | ██████████████████ |
| Hyper-connection link | 14% | ██████████████ |
| DFlash2 drafting | 11% | ███████████ |
| Sparse attention and KV | 9% | █████████ |
| Shared expert | 5% | █████ |
| Output head | 4% | ████ |
| Router | 3% | ███ |
| Waits | 3% | ███ |
| Rest | 5% | █████ |

</details>

---

## Windows Settings

The table describes the December 20–21 runs. The [December 27 settings](docs/bench-results/2026-12-27-community-rx7900xtx-windows-sc117-16k-1m/README.md#hardware-and-model) include the experimental 1M window and a different GPU tuning profile.

<p align="center">
  <img src="docs/assets/dioptase-tables/settings.svg" alt="Windows settings. What the daily server runs, and what the fastest arm changes. The same table follows as text." width="100%" />
</p>

<details>
<summary>Windows settings as text</summary>

| Setting | Daily setup | MTP, all experts | Why |
| --- | --- | --- | --- |
| Drafter | `--draft dflash2`, Q8 pack | `--mtp`, `--mtp-q4 head` | MTP has shorter steps, DFlash2 takes slightly more tokens per step |
| Draft window | `--spec 6` | `--spec 5` | Best confirmed window for each |
| Draft filter | `--draft-conf 0.2`, `--spec-min-p 0` | `--spec-min-p 0.5` | MTP at 0.3 and 0.7 was slower |
| `STRATA_EXPERT_SLOTS_MAX` | `8700` | not set | The cap protects a desktop in use. All experts need a clean one |
| `STRATA_XTX_FUSE` | `169225346` | `169225858` | The Windows guide's value for each drafter |
| `STRATA_PREFILL_CPU_SHARE` | `0` | `0` | Keeps the CPU out of prompt reading |
| `--max-context` | `524288` | `131072` | 512K writes at the speed of 32K. MTP is not measured above 128K |
| `vision` section | on, CPU | off | Reads pictures and uses no video memory for the reader |
| `--kv-resident` | `32768` | `32768` | The rest of the KV cache is staged from RAM |
| `--vram-reserve-mib` | `1024` | `1024` | 768 was slower in one run |
| `--prefill` | `auto:16384` | `auto:16384` | Plain `auto` is the fallback |

</details>

*Full files and flags: [20 December](https://github.com/cronos20/Dioptase/blob/de11d4a92027f47bb770b26847064d2f2c0dbd89/docs/bench-results/2026-12-20-community-rx7900xtx-windows-sc117-dflash2-tuning/README.md) and [21 December](https://github.com/cronos20/Dioptase/blob/de11d4a92027f47bb770b26847064d2f2c0dbd89/docs/bench-results/2026-12-21-community-rx7900xtx-windows-sc117-all-experts-mtp-128k/README.md#configuration).*

---

## Progress

<p align="center">
  <img src="docs/assets/dioptase-tables/progress.svg" alt="Progress. 21 December 2026. The same table follows as text." width="100%" />
</p>

<details>
<summary>Progress as text</summary>

| Step | State | Result |
| --- | :---: | --- |
| Baseline on this PC with Strata 0.1.85 | ✅ | 145.8 tok/s, 8K prefill 526 tok/s |
| Tune the daily setup (DFlash2, window 6, 8,700 experts) | ✅ | 272 to 276 tok/s, 8K prefill 6,654 tok/s |
| All experts in VRAM | ✅ | 6% shorter steps, needs a clean desktop |
| MTP against DFlash2 | ✅ | MTP is faster per step: 9.54 against 10.38 ms |
| 64K and 128K context | ✅ | 221 to 257 tok/s after a prompt of about 122K tokens |
| Daily server on 128K | ✅ | Same speed as at 32K |
| Tried without a gain | ✅ | Merged expert launches, DFlash2 windows 5 and 8, MTP window 4, MTP min-p 0.3 and 0.7 |
| 256K and 512K context, daily setup | ✅ | 272 to 283 tok/s at every size. 492K tokens read at 5,745 to 5,885 tok/s |
| Second 512K start | ✅ | Repeated after a PC reset. The cause of the reset is not known |
| Vision on the daily server | ✅ | 8 of 8 test questions right, text speed unchanged |
| Daily server on 512K with vision | ✅ | 10.03 ms per step against 9.96 at 128K |
| All experts on the plain build with desktop apps open | ⏳ | Not measured |

</details>

---

## Run It on Windows

| Step | Where |
| --- | --- |
| 1. Use the Windows code | Branch [`windows-7900xtx`](https://github.com/cronos20/Dioptase/tree/windows-7900xtx). The branch you are reading follows Carnelian's Linux line |
| 2. Build and set up | [`WINDOWS_GUIDE.md`](https://github.com/cronos20/Dioptase/blob/windows-7900xtx/WINDOWS_GUIDE.md) |
| 3. Apply the daily setup | [`config.json`](https://github.com/cronos20/Dioptase/blob/de11d4a92027f47bb770b26847064d2f2c0dbd89/docs/bench-results/2026-12-20-community-rx7900xtx-windows-sc117-dflash2-tuning/config.json), with `--max-context 524288` for 512K, or `131072` to save about 4 GiB of RAM. For pictures, add the [vision section](#vision) |
| 4. Try the faster arms | [Configuration table](https://github.com/cronos20/Dioptase/blob/de11d4a92027f47bb770b26847064d2f2c0dbd89/docs/bench-results/2026-12-21-community-rx7900xtx-windows-sc117-all-experts-mtp-128k/README.md#configuration) on the results page |

> [!TIP]
> Keep `STRATA_EXPERT_SLOTS_MAX=8700` on a desktop that is in use. Remove it only when the startup log shows all 10,240 experts loaded and the whole card stays below 24,560 MiB.

**Limits:** one PC, one model file and an overclocked card. The 64K and 128K rows rest on 1 or 2 starts. Settings and per-start numbers are on the [results pages](https://github.com/cronos20/Dioptase/pull/1).

---

## Carnelian

The rest of this page is Carnelian's own README, unchanged. Its numbers are from Carnelian's Linux test machine.

<p align="center">
  <img src="docs/assets/carnelian-hero-v0.2.32.svg" alt="Carnelian — AMD RX 7900 XTX (gfx1100) fork of Strata synced to v0.2.33" width="100%" />
</p>

<p align="center">
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#where-the-time-goes">Bottlenecks</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#recommended-settings">Settings</a> ·
  <a href="docs/RX7900XTX.md">Deep Dive</a> ·
  <a href="docs/AGENT_SETUP.md">Agent Guide</a> ·
  <a href="docs/VERSIONING.md">Versioning</a>
</p>

> **Carnelian** (`2026.12.5`) tunes [Strata](https://github.com/Niko1221/Strata) (`v0.2.33` / engine `0.1.83`) specifically for a single **AMD Radeon RX 7900 XTX** (`gfx1100`, 24 GB) on Linux + ROCm — adding fused `IQ2/IQ3/IQ4_XS` WMMA prefill (`STRATA_NH_IQD`), smart Wave32 DPP `Q6_K` output-head dispatch (`STRATA_Q6_RDNA_WIDE`), Wave32 `IQ2/IQ3` DPP + non-temporal MoE decode (`STRATA_HIP_WAVE32_GFX1100` + `STRATA_IQ_NT`), **DFlash2** speculative decoding, **stackable PEFT & GGUF LoRA adapters** (including 3D routed-expert `down_proj`), **opt-in Loop Transformer** (`T=2`), and **EXL3 2.68 bpw** expert packs.

<details>
<summary><b>What's New in Carnelian 2026.12.5</b> — Upstream Strata v0.2.33 sync, Issue #16 fixes &amp; adversarial hardening</summary>

- **`2026.12.5` (17 Dec 2026) — Sync to upstream Strata `v0.2.33` (engine `0.1.83`), Issue #16 fixes & adversarial hardening:**
  - **Upstream `v0.2.33` merge (`3496df802`):** synced `4f07a6b18` (engine `0.1.83`), bringing upstream AMD one-engine main route (`QWEN4_HIP_MAIN_CLASSES`), per-class AMD DFlash2 support (`--spec 5` managed default on `gfx11`; custom `--spec 6` preserved via `user_args`), `--kv-grow`, and server/control improvements.
  - **Issue #16 static-audit fixes & discrete `KFD_QUIET` (`5b98708e0`):** fixed `moe_fused_iq.cu` `nw_capped` host/device `nh_wpe` guard, `qsa_prompt_attn.cu` `S.alpha` / `prow` / `!GATE` UB, `verify_kernels.cu` blob fetch `cap` & null-guard clamping, `rdna_gr.cu` null-guarded `w4` loads, `prefill.cpp` `p1a_input` cleanup + `cudaStreamSynchronize` + `fz_staged` `rows_local`, `expert_source.cpp` `xstage_dev_` reset, `kv_stream.cu` miss-buffer bounds checks, opt-in Linux discrete `gfx11` `STRATA_KFD_QUIET=1`, and an RX 7900 XTX `OD_SCLK` / `sq_intr` troubleshooting note in `docs/RX7900XTX.md`.
  - **Challenger hardening (`e1f097235`) & Issue #12 closure:** hardened `kv_stream.cu` (`atomicExch`), `generate.cpp` (CLI `q4s_wmma_share_auto_off` & multi-GPU `kfdq_exit` drain), `verify.cpp` (`WAIT_FUSE` `device_plan_` deadlock guard), `qsa_prompt_attn.cu` (`halo_kv`), `prefill.cpp` (RAII `FusedTlsGuard` & `lm_prepare` Loop guard), `moe_fused_iq.cu` (`STRATA_NH_Q4K=0` bisect switch), `rdna_mmvq.cu` (`aligned(2)` `ld32u`), and Qwen4 Control/Serve (`archs` / saved `strata_tier` propagation & CLI `--lora-scale` vs `user_args`). Live `UD-IQ4_XS` frozen-routing verification confirmed zero kernel error (`L39 rel_rms = 8.90e-3`). ([Details](docs/RX7900XTX.md#carnelian-2026125--sync-to-upstream-v0233-issue-16-fixes--hardening-17-december-2026))

- **`2026.12.4` (16 Dec 2026) — Issue #12 `UD-IQ4_XS` NaN fix, upstream parity & adversarial hardening:**
  - **Issue #12 fixes (`56484b7ac`):** fixed `rdna_gr.cu` `q8_il` interleave write corruption causing `NaN` logits on `UD-IQ4_XS` / K-quants under `STRATA_HC_Q8=0` with `-DSTRATA_HIP_MMVQ_IL` (`0` differing words across `54.8M` verify entries, **0% speed impact**), made `STRATA_GFX11_DEFAULTS=0` & `STRATA_GFX11_WMMA_DEFAULTS=0` strictly match upstream `0.1.82` (**`max|Δ|=0.0000000`**), fixed `STRATA_PF_PIECE=8192` `kFF2`/`kFF` strides on `q4_lite`, and kept discrete RDNA3 `Q4_K` `down` out of lossy INT8 `native_expert_i8`.
  - **Two-round kernel & LoRA hardening (`2a8d30fef`):** scoped the Wave32 IQ default to device-only `STRATA_HIP_WAVE32_GFX1100` (keeping multi-arch fat binaries clean), fixed Flash-Next `row_dot2_80_sub16` `HIP_NT` LDS offsets (`STRATA_IQ_W32=0`), R9700 `q8_il` & WMMA router gating, coherent host-mapped `rdna_gr` stall latch + barrier poison, `gu_exact` `q4_lite` VRAM gating (`~204–816 MiB` saved), Hadamard `had_d` / NVFP4 MMQ / peer / remote / CPU-share 3D MoE LoRA correctness, and strict loader / fingerprint / `server.py` CLI validation.
  - **Community RX 7900 XTX benchmarks:** merged PR #13 (`@domgom`) and PR #15 (`@abernicht`, 194 indexed result folders). ([Details](docs/RX7900XTX.md#carnelian-2026124--issue-12-fixes-upstream-parity--hardening-16-december-2026))
- **`2026.12.3` (16 Dec 2026) — Stackable PEFT & GGUF LoRAs (`--lora`):**
  - First-class single-pass (`T=1`) LoRA support for **Hugging Face PEFT** (`.safetensors` + `adapter_config.json`) and **llama.cpp `.gguf`** adapters across all 13 dense projections, **3D routed-expert `down_proj`**, and `lm_head` — with rank-axis stacking (`--lora A --lora B:0.8`), automatic GDN splitting & V-head permutation, exact-zero pruning, DFlash2/MTP compatibility, CPU partial-residency fallback, and session-cache fingerprinting (**zero overhead & bit-identical when unloaded**).
  - **Custom `gfx1100` LoRA runtime (zero `hipBLAS` / FP16 staging):** transposed `[rank, out_dim]` / `[E, rank, n_embd]` coalesced layouts, `STRATA_SIDE_MIXER=2` + `STRATA_SH_STREAM=1` kept active for all static LoRAs via 3 per-stream scratch slots (~96 KiB), single-launch `lora_gdn_ab_add_epilogue` & paired `lora_add_pair`, wave-portable BF16/FP16 prefill kernels restoring all 7 cat/BF16 GEMM fusions + FP16 `dm` (`want_dm_f16`), and a `kGdnQkv` prefill stride fix.
  - **Measured RX 7900 XTX impact:** cuts 310-hook decode verify overhead **4.7×** (`+29.7% → +6.4%`) and 16K cold prefill overhead **4.4–5.1×** while freeing `14–58 MiB` VRAM — Pi-Agent v5 **`264.0 tok/s` / `5,912 pf16k`**, Pi-Agent + rockerBOO **`279.3 tok/s` / `5,887 pf16k`**, Pi-Agent + nchapman 3D MoE **`269.6 tok/s` / `5,821 pf16k`**, rockerBOO Heretic **`281.1 tok/s` / `6,223 pf16k`**. ([Details & full table](docs/RX7900XTX.md#carnelian-2026123--stackable-peft--gguf-lora-adapters-16-december-2026))
- **`2026.12.2` (16 Dec 2026) — Sync to upstream Strata `v0.2.32` & Wave32 DPP default:**
  - Merged 577 upstream commits (engine `0.1.82`), PR #8's 62-row Qwen4 `gfx1100` hipBLASLt tuning table (`5.71K` steady 4K cold prefill), and promoted `-DSTRATA_HIP_WAVE32_KERNELS=ON` to default on `gfx1100` (`+0.8–1.3%` bit-exact: Qwen4 MTP `<think>` **`311.7 tok/s`**, DFlash2 **`301.9 tok/s`** peak `351.4`, Flash-Next EXL3 **`149.1 tok/s`**). ([Details](docs/RX7900XTX.md#carnelian-2026122--sync-to-upstream-v0232-gsq-rco-iq3_s--exl3-268-16-december-2026))
- **`2026.12.1` (8–9 Dec 2026) — `GSQ-RCO IQ3_S`, `STRATA_IQ_NT=2`, `STRATA_NH_IQD=1` & `STRATA_Q6_RDNA_WIDE=1`:**
  - Initial CalVer Carnelian release synced to `v0.2.29` with fused `IQ2/IQ3/IQ4_XS` WMMA prefill (`6.4×` faster 4K MoE), Wave32 DPP `Q6_K` output head (`758 GB/s`, `−398 MiB` VRAM), non-temporal `IQ2/IQ3` + DFlash2 loads (`+2.0–2.3%` bit-exact), DFlash2, Loop `T=2`, and EXL3 2.68 experts. ([Details](docs/RX7900XTX.md#sync-to-upstream-v0229--gsq-rco-iq3_s-8-december-2026))

</details>

---

## Benchmarks

<p align="center">
  <img src="docs/assets/rx7900xtx-v0.2.32-benchmarks.svg" alt="Carnelian RX 7900 XTX v0.2.32 Benchmark Dashboard" width="100%" />
</p>

*Idle host · RX 7900 XTX (stock 327 W TDP, `940.3 GB/s` RO VRAM BW `nt` / `919 GB/s` cached) · Ryzen 7 9800X3D · 62.4 GiB DDR5 · ROCm 10.2 · `N=6` fixed greedy panel (256 tok), cold prefill (`--prompt-cache 0`).*

| Model (`GSQ-RCO IQ3_S` / `EXL3`) | Mode | Direct Decode | `<think>` Decode | Cold Prefill (4K / 16K) | VRAM Experts / Free | Long-Context Needle |
| --- | --- | ---: | ---: | ---: | ---: | :---: |
| **Qwen4-35B-A3B** + `Q8_0` n-gram | Baseline (`v0.2.29`, `--spec 3`) | 248.2 tok/s | 263.8 tok/s | 2.67K / 4.76K tok/s | 10,240/10,240 · 4.5 GiB | — |
| **Qwen4-35B-A3B** + `Q8_0` n-gram | **MTP** (`blk.40`, `--spec 5`) | 292.5 tok/s *(pk 346.7)* | **311.7 tok/s** *(pk 334.8)* | **5.00K** *(5.71K‡)* / 6.21K tok/s | 10,240/10,240 · 5.1 GiB | — |
| **Qwen4-35B-A3B** + `Q8_0` n-gram | **DFlash2 Q8** (`--spec 6`) | **301.9 tok/s** *(pk **351.4**)* | **302.3 tok/s** *(pk 349.4)* | 4.90K *(5.71K‡)* / **6.24K** tok/s* | 10,240/10,240 · **5.3 GiB** | **64K & 250K PASS** |
| **Flash-Next 125B** (`IQ3_S`) | Baseline (`v0.2.29`, `--spec 6`) | 122.4 tok/s | — | 2.18K / 3.52K tok/s | 8,600/24,576 · 0.67 GiB | — |
| **Flash-Next 125B** (`IQ3_S`) | **MTP** (`--spec 5`) | 134.4 tok/s *(pk 147.3)* | 128.0 tok/s *(pk 149.9)* | **2.10K / 3.40K** tok/s* | 8,925/24,576 · 0.81 GiB | — |
| **Flash-Next 125B** (`IQ3_S`) | **DFlash2 Q4** (`--spec 6`) | **143.5 tok/s** *(pk 155.4)* | **133.3 tok/s** *(pk **166.3**)* | 1.95K / 3.10K tok/s | **9,194**/24,576 · 0.65 GiB | **64K PASS** |
| **Flash-Next 125B** (`EXL3 2.68`) | **DFlash2 Q4** (`--spec 6`) | **149.1 tok/s** *(pk **166.9**)* | — | **2.32K** / 2.87K tok/s | **11,641**/24,576 · 0.76 GiB | — |

*\*Opt-in `STRATA_GDN_CHUNKED=1` lifts Qwen4-35B prefill to **5.31K / 6.74K tok/s** (**99.0%** of the 6.81K practical ceiling) and Flash-Next MTP to **2.17K / 3.57K tok/s** (kept opt-in to hold default 4K KLD low). ‡Qwen4 4K first prompt pays a one-time ~70 ms lazy Tensile code-object load for PR #8's 62-row hipBLASLt table; every subsequent unique cold 4K prompt (`--prompt-cache 0`) hits **5.71K tok/s**.*

**Quality gates** (vs untouched `v0.2.29` baseline):
- **Qwen4-35B:** bit-identical first-token logits on all 12 Phase C prompts vs pre-sync `v0.2.29` · PPL `3.780 → 3.764` (`-0.42%`, 97.1% top-1) · 64K needle `6,286 pf / 387.7 dec` & 250K `int8` KV needle `5,592 pf / 322.0 dec` (both 2/2 PASS).
- **Flash-Next 125B:** `12/12` (100%) full-vocab top-1 match · short mean KLD `0.00010` · PPL `3.825 → 3.837` (`+0.31%`, 95% CI `[-1.22%, +1.87%]`) · **48/48 bit-exact** `STRATA_CPU_PARITY=1` placement parity (`8000` vs `2000` slots) on both `IQ3_S` and `EXL3 2.68` · 64K KV-streaming needle `3,587 pf / 116.8 dec` (2/2 PASS).

---

## Where the Time Goes

<p align="center">
  <img src="docs/assets/rx7900xtx-bottleneck-anatomy.svg" alt="Carnelian Per-Stage VRAM Bandwidth and Flash-Next Window Anatomy" width="100%" />
</p>

| What Carnelian enables by default on `gfx1100` | Scope | Effect |
| --- | --- | --- |
| `STRATA_NH_IQD=1` | `q4_lite` | Fuses `IQ2/IQ3/IQ4_XS` 256-superblock `down` in `native_h11p_kernel` (**39/40 layers**, 4K MoE **6.4×** faster) |
| `STRATA_Q6_RDNA_WIDE=1` | Both | Routes ≥100K `Q6_K` heads to Wave32 DPP `rdna_q6k_mmvq` (`0.81 → 0.55 ms` = `758 GB/s`, **80.6% BW**, **−398 MiB** VRAM); keeps small MTP heads packed |
| `STRATA_HIP_WAVE32_KERNELS=ON` *(build default on `gfx1100`)* | Both | RDNA3 DPP butterflies (`permlanex16` + `update_dpp`), 1-cycle `v_perm_b32`/`v_mul_i32_i24` sign & scale math, and LDS-only staging barriers (`+0.8–1.3%` bit-exact across Qwen4 & Flash-Next, `48/48` CPU/GPU parity) |
| `STRATA_IQ_NT=2` + `STRATA_DF2_NT=1` | `q4_lite` | Wide unaligned non-temporal loads + SWAR sign negation (`iq2_swar_neg`, halves `IQ3_S`/`IQ3_XXS` LDS grids) for `IQ2/IQ3` MoE decode + non-temporal DFlash2 Q8 weight loads (**+2.0–2.3%**, 24/24 bit-exact) |
| `STRATA_SH_STREAM=1` + `STRATA_SIDE_MIXER=2` | `q4_lite` | Overlaps shared expert & mixer side branches across all 96 CUs (`+8.3%` bit-exact; kept off on partial-residency Flash-Next) |
| `STRATA_ATTN_PRE75=1` + `STRATA_DF_PLE=1` + `STRATA_PF_LEAN_ISSUE=1` + `STRATA_ONE_TOKEN_COMMIT=1` | `q4_lite` | Bit-exact decode & `Q8_0` n-gram PLE overlap (`+1.5%` stacked) |
| `STRATA_QFUSE_HC_LOCAL=0` + `STRATA_ATTN_LANECELL=0` + `STRATA_PF_HCDOWN=1` | `flash_next` | 160-block wide HC kernel across 96 CUs (`+2.3%` bit-exact decode, `+1.8%` 16K prefill) |

*Disable all matrix-core/fast defaults with `STRATA_GFX11_WMMA_DEFAULTS=0` or every RDNA3 switch with `STRATA_GFX11_DEFAULTS=0`.*

---

## Quick Start

### Requirements

| Component | Recommended |
| --- | --- |
| **GPU** | AMD Radeon **RX 7900 XTX** (`gfx1100`, 24 GB) — other GPUs should use [upstream Strata](https://github.com/Niko1221/Strata) |
| **RAM** | 64 GB DDR5 for `IQ3_S` (~11 GB less with EXL3 experts; Qwen4-35B fits 100% in VRAM + 21 GB RAM for `Q8_0` n-gram) |
| **CPU** | x86-64 with AVX2 (**AVX-512** on Zen 4/5 for CPU parity build & EXL3) |
| **OS / Stack** | Linux · ROCm 10.2 · ~80 GB free SSD space |

### Option A — Automated setup with an AI coding agent

Paste into Claude Code, Codex, Antigravity, Cursor, or OpenCode (full runbook: **[docs/AGENT_SETUP.md](docs/AGENT_SETUP.md)**):

```text
Clone https://github.com/android-imdad/Carnelian.git and follow docs/AGENT_SETUP.md to build Carnelian for my RX 7900 XTX, download and prepare Qwen4-35B-A3B with DFlash2 Q8, and start + verify the server on port 8080.
```

### Option B — Build from source

```bash
git clone https://github.com/android-imdad/Carnelian.git && cd Carnelian
./setup.sh   # downloads model & base config

# Qwen4-35B-A3B (q4_lite — includes DFlash2 & optional Loop support)
cmake -S engine -B build-q4-hip -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DSTRATA_GEOMETRY=q4_lite -DSTRATA_ENABLE_HIP=ON -DCMAKE_HIP_ARCHITECTURES=gfx1100 \
  "-DCMAKE_HIP_FLAGS=-DSTRATA_HIP_EXP_LAYOUTS -DSTRATA_HIP_MMVQ_IL"
cmake --build build-q4-hip --target strata -j$(nproc)

# Qwen3.8-Flash-Next 125B (add -DSTRATA_SWIGLU_SEXP to CMAKE_HIP_FLAGS for CPU/GPU parity)
cmake -S engine -B build-hip -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DSTRATA_ENABLE_HIP=ON -DCMAKE_HIP_ARCHITECTURES=gfx1100 \
  "-DCMAKE_HIP_FLAGS=-DSTRATA_HIP_EXP_LAYOUTS -DSTRATA_HIP_MMVQ_IL"
cmake --build build-hip --target strata -j$(nproc)
```

Serve via `./setup.sh` (OpenAI API at `/v1`, Anthropic API at `/v1/messages` on `127.0.0.1:8080`), or run `./bench.sh` to measure your card.

---

## Recommended Settings

All core `gfx1100` kernel flags are **on by default**. Point `"exe"` in your `strata-*.json` config at your built binary and add the drafting args below:

| Model / Profile | Key `args` | Key extra `env` |
| --- | --- | --- |
| **Qwen4-35B** · DFlash2 *(best direct)* | `--kv int8 --max-context 262144 --draft dflash2 --draft-model dflash2-qwen4-q8.pack --draft-tap block-input --draft-fallback none --spec 6 --draft-cap 6 --spec-min-p 0 --draft-conf 0.40 --lookup-chain 3 --mtp-draft-vocab draft_vocab_en.bin` | `STRATA_HIPBLASLT_TUNING` |
| **Qwen4-35B** · MTP *(best `<think>`)* | `--kv int8 --max-context 262144 --mtp mtp-rt-native --mtp-draft-vocab draft_vocab_en.bin --spec 5 --spec-min-p 0.5` | `STRATA_HIPBLASLT_TUNING` |
| **Flash-Next 125B** · DFlash2 *(best decode)* | `--kv int8 --kv-resident 32768 --vram-reserve-mib 768 --draft dflash2 --draft-model flash-next-dflash2-q4-q4sel.pack --draft-tap output --draft-fallback none --spec 6 --draft-cap 6 --spec-min-p 0 --draft-conf 0.50 --lookup-chain 3 --mtp-draft-vocab draft_vocab_en_agent.bin` | `STRATA_CPU_PARITY=1` *(parity build)*, `STRATA_PCIE_USAGE=1`, `STRATA_PCIE_KEEP=96` |
| **Flash-Next 125B** · MTP *(best prefill)* | `--kv int8 --kv-resident 32768 --mtp rt --mtp-draft-vocab draft_vocab_en_agent.bin --spec 5 --spec-min-p 0.5 --lookup-chain 3` | Same + `STRATA_SPEC_CUM=0.5` |

> **Guardrails:** Never set `STRATA_COPY_HIP_PRIO=1` or `STRATA_FUSE_HEAD_GR=1` (breaks perplexity). Keep `STRATA_SH_STREAM` and `STRATA_SIDE_MIXER` **off** on partial-residency Flash-Next (deadlocks doorbell spin graphs `#267`). Avoid `--kv q4_0` on Qwen4-35B `IQ3_S` (`-12.9%` decode; full 262K `int8` KV already fits with `5.2 GiB` free). Upstream `v0.2.33` caps managed `gfx11` DFlash2 configs to `--spec 5` automatically; keep explicit `--spec 6 --draft-cap 6` in `"user_args"` if you prefer the wider manual window. For intermittent RX 7900 XTX `sq_intr` / KFD resets under heavy load, see the `OD_SCLK` & opt-in `STRATA_KFD_QUIET=1` note in [docs/RX7900XTX.md](docs/RX7900XTX.md).

<details>
<summary><b>Full Flash-Next env block, strict non-WMMA exact mode &amp; opt-in prefill</b></summary>

```json
"STRATA_WAIT_FUSE": "1", "STRATA_MMVQ_IL_PLAIN": "1", "STRATA_COMBINE_HITS": "1",
"STRATA_ROUTE_PUB": "1", "STRATA_WAIT_COMBINE": "1", "STRATA_PF_LEAN_ISSUE": "1",
"STRATA_PF_COPY2": "1", "STRATA_IO_THREADS": "64", "STRATA_IQ_MT_MIN": "1",
"STRATA_PCIE_USAGE": "1", "STRATA_PCIE_KEEP": "96", "STRATA_GFX11_CHUNK": "1",
"STRATA_DF_PLE": "1", "STRATA_ATTN_PRE75": "1"
```

- **Faster opt-in prefill:** add `"STRATA_GDN_CHUNKED": "1"` (`+6–8%` 16K prefill; bit-exact decode; occasional higher short/4K KLD).
- **Upstream bit-exact parity mode:** set `STRATA_GFX11_DEFAULTS=0` (disables all discrete RDNA3 and `q4_opt` defaults in one switch, matching upstream Strata bit-for-bit).
- **Strict bit-exact non-WMMA mode (matches rocBLAS):** set `STRATA_GFX11_WMMA_DEFAULTS=0 STRATA_HC_Q8=0 STRATA_PREFILL_CPU_SHARE=0` (on Flash-Next 125B you can also add `STRATA_PF_GU_EXACT=1 STRATA_PF_PIECE=8192 STRATA_PF_DOWN_STREAMS=4`).
- **Full flag reference:** [docs/RX7900XTX.md](docs/RX7900XTX.md).

</details>

<details>
<summary><b>Optional add-ons: Stackable LoRA Adapters (PEFT &amp; GGUF), Loop Transformer (T=2) &amp; EXL3 2.68 bpw experts</b></summary>

#### Stackable LoRA Adapters (`--lora`, zero overhead when unloaded)
Carnelian supports single-pass (`T=1`) LoRA adapters in both **Hugging Face PEFT** (directory or `.safetensors` + `adapter_config.json`) and **llama.cpp `.gguf`** formats — covering all 13 dense per-layer projections (GDN `qkv/z/a/b/out`, QSA `q/k/v/o`, MoE router `gate`, shared expert `gate/up/down`), **3D routed-expert `down_proj`** (`mlp.experts` / `ffn_down_exps`), and `lm_head`. Multiple adapters can be **stacked along the rank axis** (e.g. Pi-Agent + Uncensored/Heretic) in one fused kernel pass, with automatic fused GDN splitting, GDN V-head permutation, exact-zero pruning, HIP-graph-safe decode kernels, DFlash2/MTP compatibility, and session cache fingerprinting:

```bash
# CLI (repeatable --lora PATH[:SCALE] + optional global --lora-scale)
strata ... --lora /path/to/Qwen4-35B-A3B-Pi-Agent-LoRA --lora /path/to/Qwen4-35B-A3B-heretic-ara-lora:0.8

# Or in strata-*.json (server config):
"loras": [
  "/path/to/Qwen4-35B-A3B-Pi-Agent-LoRA",
  {"path": "/path/to/Qwen4-35B-A3B-heretic-ara-lora", "scale": 0.8}
]
```

Measured on RX 7900 XTX (`Qwen4-35B-A3B GSQ-RCO IQ3_S`, DFlash2 Q8 `--spec 6`, 6-prompt 256-tok greedy panel, `--prompt-cache 0`):

| Adapter(s) | Decode Med (Peak) | Verify / Window | Cold Prefill (4K / 16K) | Free VRAM |
| --- | ---: | ---: | ---: | ---: |
| **Baseline (no LoRA)** | **300.9 tok/s** *(350.4)* | `7.86 / 9.00 ms` | **4,941 / 6,244 tok/s** | 5,358 MiB |
| **rockerBOO Heretic v2-t38** *(r=50, dense, 69 zero-pruned)* | **281.1 tok/s** *(326.6)* | **`7.74 / 8.84 ms`** | **4,923 / 6,223 tok/s** | 5,348 MiB |
| **nchapman Heretic** *(r=2, dense + 31 3D MoE layers)* | **276.2 tok/s** *(**365.9**)* | `8.37 / 9.50 ms` | 4,863 / 6,090 tok/s | 5,278 MiB |
| **OpenUncensored** *(r=2, dense + 26 3D MoE layers)* | **259.3 tok/s** *(310.2)* | `8.23 / 9.36 ms` | 4,844 / 6,109 tok/s | 5,314 MiB |
| **Pi-Agent v5** *(r=8, 310 dense hooks)* | **264.0 tok/s** *(350.4)* | `8.36 / 9.49 ms` | 4,753 / 5,912 tok/s | 5,340 MiB |
| **Stacked: Pi-Agent v5 + rockerBOO Heretic** | **279.3 tok/s** *(341.4)* | `8.44 / 9.57 ms` | 4,727 / 5,887 tok/s | 5,330 MiB |
| **Stacked: Pi-Agent v5 + nchapman Heretic** *(dense + 3D MoE)* | **269.6 tok/s** *(357.6)* | `8.71 / 9.85 ms` | 4,669 / 5,821 tok/s | 5,260 MiB |

Details & parity checks: [docs/RX7900XTX.md](docs/RX7900XTX.md#carnelian-2026123--stackable-peft--gguf-lora-adapters-16-december-2026).

#### Loop Transformer (`Qwen4-35B-A3B`, off by default)
Carnelian enables Loop on AMD HIP GGUF (`("gguf", "hip"): True`), retains `STRATA_SIDE_MIXER=2` (`+6.9%` bit-exact), and pairs `T=2` (56 effective layers) with MTP (**156.3 tok/s**) or DFlash2 (**163.8** direct / **214.4** `<think>` / **267.5** peak tok/s on `UD-IQ4_XS`). Add `--loop on` or:
```json
"--loop-adapter", "/path/to/Qwen4-35B-A3B-Loop.safetensors", "--loop-passes", "2", "--loop-coda", "universal", "--vram-reserve-mib", "512"
```
Set `"loop_direct_t1": true` to bypass to bit-exact single-pass (`T=1`) automatically when thinking is off. See [Loop quality evaluation](docs/RX7900XTX.md#loop-transformer-quality--thinking-efficiency-evaluation).

#### EXL3 2.68 bpw Experts (`Flash-Next 125B`, `-22%` size)
Swaps the 24,576 routed experts (`50.3 → 39.5 GB`, `8,796 → 11,150` VRAM slots, **−5.2%** better code/doc PPL):
```bash
hf download turboderp/Qwen3.8-Flash-Next-exl3 --revision 2.68bpw_h6_ng8 \
  --exclude ngram_embedding.safetensors --local-dir models/Qwen3.8-Flash-Next-exl3/2.68bpw_h6_ng8
python tools/exl3_pack.py --exl3 models/Qwen3.8-Flash-Next-exl3/2.68bpw_h6_ng8 \
  --base <iq3_s_pack> --out <exl3_pack> --check
```
Use the parity build (`build-sexp`) with `STRATA_CPU_PARITY=1` and `STRATA_PREFILL_RING=512`.

</details>

<details>
<summary><b>Historical benchmarks (v0.2.29 · v0.2.28 UD-IQ4_XS + Loop · v0.2.27 · v0.2.4.1)</b></summary>

<p align="center">
  <img src="docs/assets/rx7900xtx-v0.2.29-benchmarks.svg" alt="Historical v0.2.29 GSQ-RCO IQ3_S Benchmark Dashboard" width="100%" />
</p>

- **v0.2.29 (`GSQ-RCO IQ3_S`, 8–9 Dec 2026):** Qwen4-35B DFlash2 Q8 `301.7` direct (`pk 347.0`) / `299.7` `<think>`, MTP `290.2` / `308.1` `<think>`, 4K/16K prefill `5.51K / 6.27K` (`6.68K` opt-in `GDN_CHUNKED`); Flash-Next 125B DFlash2 Q4 `144.3` direct / `130.3` `<think>`, MTP `134.3` / `125.1` `<think>`. Details: [docs/RX7900XTX.md](docs/RX7900XTX.md#sync-to-upstream-v0229--gsq-rco-iq3_s-8-december-2026).

- **v0.2.28 (`Qwen4-35B UD-IQ4_XS`, 5 Dec 2026):** Upstream `--spec 2` `127.4 tok/s` → Fork MTP `214.8 tok/s` sampled (`241.8` greedy) → DFlash2 Q8 `270.7` greedy (`310.9` `<think>`, peak `435.0`); Loop `T=2` + DFlash2 `163.8` (`214.4` `<think>`, `296.1` `loop_passes=1` bypass); 4K/16K/32K prefill `2.77K/4.00K/4.29K → 5.93K/6.39K/6.35K`. Details: [docs/RX7900XTX.md](docs/RX7900XTX.md#qwen4-35b-a3b-q4_lite-ud-iq4_xs-on-rx-7900-xtx-5-december-2026).
- **v0.2.27 (`Flash-Next 125B`, 3 alternating rounds, 5 Dec 2026):** Short chat `89.6 → 111.3 tok/s` (`+24.2%`, EXL3 **114.5** `+27.8%`), TTFT `0.40 → 0.29 s`, 4K `1,845 → 2,175 tok/s` (`+17.9%`), 16K `3,422 → 3,573 tok/s`, agent `100.2 → 112.2 tok/s` (EXL3 **113.7**). Report: [2026-12-05-0.2.27](docs/bench-results/2026-12-05-community-rx-7900-xtx-gfx1100-0.2.27/).
- **v0.2.4.1 (strict non-WMMA baseline, Oct 2026):** Short chat `82.6 → 97.5 tok/s` (`+18%`), 4K/16K/32K `+34% / +39% / +42%`. Report: [2026-10-24-0.2.4](docs/bench-results/2026-10-24-community-rx-7900-xtx-gfx1100-0.2.4/).

</details>

<details>
<summary><b>Why a separate fork?</b></summary>

1. **Card-specific tuning:** Includes a Tensile-tuned `gfx1100` kernel and Linux ROCm defaults validated on one RX 7900 XTX (`docs/RX7900XTX.md`).
2. **Opt-in CPU/GPU parity (`-DSTRATA_SWIGLU_SEXP`):** Keeps CPU expert rows bit-identical to GPU kernels across placements (`AVX-512` required; shifts baseline PPL once `4.425 → 4.469`).
3. **Fast release cadence:** Tracks upstream Strata (`v0.2.33`) cleanly; everything is MIT licensed for upstream reuse.

</details>

---

## Credits & License

Built on **[Strata](https://github.com/Niko1221/Strata)** by [Niko](https://github.com/Niko1221) and contributors · Models by the [Qwen team](https://huggingface.co/Qwen) · Quants by [ISTA-DASLab](https://huggingface.co/ISTA-DASLab), Unsloth, and [turboderp (`exllamav3`)](https://github.com/turboderp-org/exllamav3) · DFlash2 drafters by [RadixArk](https://huggingface.co/RadixArk) and [incoai](https://huggingface.co/incoai) · Parts from [llama.cpp / ggml](https://github.com/ggml-org/llama.cpp).
Open source under the **[MIT License](LICENSE)** ([full credits & model licenses](docs/HOW_IT_WORKS.md#credits)) · [Contributing](.github/CONTRIBUTING.md) · [Security](.github/SECURITY.md) · [Versioning](docs/VERSIONING.md) · Issues with Carnelian changes: [open an issue here](https://github.com/android-imdad/Carnelian/issues).
