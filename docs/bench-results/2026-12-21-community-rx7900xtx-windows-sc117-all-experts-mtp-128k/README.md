# [Benchmark] RX 7900 XTX (gfx1100, Windows, 64 GB RAM) / Qwen4-35B-A3B SC117 UD-IQ4_XS / Community — all experts in VRAM, MTP against DFlash2, 64K and 128K context

Follow-up to the [December 20 tuning sweep](../2026-12-20-community-rx7900xtx-windows-sc117-dflash2-tuning/) on the same
PC: Qwen4-35B-A3B **UD-IQ4_XS** (the SC117 abliterated community fine-tune) on one **RX 7900 XTX 24 GB (gfx1100),
Windows 11, 64 GB system RAM**. Measured 2026-12-21, after a restart and with desktop apps closed.

Three things worth sharing:

1. **All 10,240 experts and a drafter fit on 24 GB** once other programs release their video memory. At 32K this makes
   each decode step **6% shorter** with DFlash2 (10.38 against 11.03 ms) and **14% shorter** with MTP (9.54 ms).
   BetterBench rises from 272 to **297 and 303 tok/s**.
2. **A 128K context works on this card.** After a prompt of about 122,200 tokens the server writes **221 to 223 tok/s**
   with the daily setup and **242 to 244 tok/s** with MTP and all experts. It reads that prompt at about 7,000 tok/s
   and recalled 3 of 3 hidden facts.
3. **Do not overfill the card.** When all experts did not fit beside the other programs, steps got **about 40% to 52%
   slower**. A cap below 10,240 is the safe choice on a desktop that is in use.

## Hardware and software

- GPU: RX 7900 XTX 24 GB (24,560 MiB, gfx1100), PCIe 4.0 x16, Resizable BAR on, Adrenalin 26.10.1. **Not stock:** power
  limit +12%, memory clock 2,598 MHz, custom fan curve
- CPU: Ryzen 9 7950X, PBO on · RAM: 64 GB DDR5-6000 CL28 · model and packs on NVMe
- OS: Windows 11 Pro 25H2, native engine process. The Hyper-V and WSL services were running. Their effect was not measured
- The desktop (4K at 120 Hz) runs on the same card and held about 1.0 to 1.1 GB of video memory
- Model, DFlash2 Q8 pack and MTP sidecar: the same files as on December 20

### Engine build

**Every table on this page except "Daily server at 128K" comes from a lab build**: `windows-7900xtx` at commit
`8efa7e9` plus one local commit that adds optional GDN work-group variants and merged expert launches. Both options are
off by default and were off, except in the row that names them. The local commit is not in this repository. All experts
in VRAM has not been measured on the plain `8efa7e9` build.

## Configuration

"Daily setup" is the December 20 choice, [`config.json`](../2026-12-20-community-rx7900xtx-windows-sc117-dflash2-tuning/config.json)
in that folder. The other arms change only this:

| Arm | Change against the daily setup |
|---|---|
| DFlash2, all experts | Remove `STRATA_EXPERT_SLOTS_MAX` |
| MTP, 8,700 experts | Remove `--draft`, `--draft-model`, `--draft-tap`, `--draft-fallback`, `--draft-cap` and `--draft-conf`. Add `--mtp <mtp-rt folder>` and `--mtp-q4 head`. Change `--spec` 6 to 5, `--spec-min-p` 0 to 0.5, `--mtp-draft-vocab` to `draft_vocab_en.bin`, `STRATA_XTX_FUSE` 169225346 to 169225858 |
| MTP, all experts | The MTP changes, and remove `STRATA_EXPERT_SLOTS_MAX` |
| 64K or 128K | `--max-context 65536` or `131072`. `--kv-resident` stays at 32768, so the rest of the KV cache is staged from RAM |
| 64K, KV on the card | Also `--kv-resident 65536` |
| 128K, KV on the card | Also `--kv-resident 131072`, `--vram-reserve-mib 300` and `STRATA_Q8_PACKED=0` |

## Method

- BetterBench 26.12.1.1 with corpus 1.0, `reasoning_effort` high, Fast Mode, on a test port with the daily server stopped.
- 32K ranking: 3 fresh server starts per arm. 64K and 128K: 1 or 2 starts, as noted.
- Writing speeds by prompt size are medians of 3 replies (5 for the short prompt). Replies ran to 1,500 tokens, or 700 to
  1,175 tokens on the short prompt.
- Compare **step time** first. Between identical starts it moved by about 2%, while the BetterBench median moved by up
  to 9%.
- A first token can be a thinking token. RAM figures are readings at the end of a run, not peaks.

## Results

### 32K context, 3 server starts each

| Arm | Step ms | Tokens per step | ms per token | BetterBench tok/s | 1,500 tokens, long / short prompt, s | Engine VRAM MiB |
|---|---:|---:|---:|---:|---:|---:|
| Daily setup: DFlash2, 8,700 experts | 11.03 | 2.76 | 4.00 | 272 | 5.52 / 6.87 | 19,211 |
| DFlash2, all experts | 10.38 | 2.75 | 3.77 | 297 | 5.38 / 6.53 | 21,719 |
| MTP, 8,700 experts | 9.98 | 2.54 | 3.93 | 272 | 5.25 / 6.59 | 19,509 |
| **MTP, all experts** | **9.54** | 2.65 | **3.60** | **303** | **5.01 / 5.94** | 22,017 |

Every start:

| Arm | Step ms, starts 1 / 2 / 3 | BetterBench tok/s, starts 1 / 2 / 3 |
|---|---:|---:|
| Daily setup: DFlash2, 8,700 experts | 11.05 / 11.09 / 10.94 | 269.0 / 270.2 / 276.9 |
| DFlash2, all experts | 10.51 / 10.34 / 10.30 | 297.4 / 295.2 / 298.3 |
| MTP, 8,700 experts | 10.09 / 10.00 / 9.84 | 268.8 / 274.9 / 273.3 |
| MTP, all experts | 9.53 / 9.59 / 9.49 | 299.7 / 298.3 / 311.8 |

One more start of the daily setup inside the MTP block, as a drift check, gave 10.95 ms and 281.4 tok/s.

### Experts on the card, MTP at 32K

| Experts in VRAM | Starts | Step ms | ms per token | Engine VRAM MiB |
|---:|---:|---:|---:|---:|
| 8,700 | 3 | 9.98 | 3.93 | 19,509 |
| 9,200 | 1 | 9.83 | 3.92 | 20,323 |
| 9,700 | 1 | 10.06 | 3.78 | 21,137 |
| **10,240 (all)** | 3 | **9.54** | **3.60** | 22,017 |

500 experts cost about 815 MiB. Most of the gain arrives only with all of them on the card.

### Writing speed by prompt size, tok/s

| Setup | Starts | Short (~66 tokens) | ~3.9K | ~31.5K | ~58.9K | ~122.2K |
|---|---:|---:|---:|---:|---:|---:|
| 64K, daily setup | 2 | 205-213 | 244-256 | 248-251 | 233 | - |
| 64K, MTP, all experts | 2 | 235-238 | 281-296 | 286-287 | 242-249 | - |
| 64K, MTP, all experts, KV on the card | 1 | **243** | **309** | **294** | **267** | - |
| 128K, daily setup | 2 | 208-211 | 245-251 | 230-260 | 245-252 | 221-223 |
| 128K, MTP, all experts | 2 | 234-238 | 300-308 | **281-299** | 253-259 | 242-244 |
| 128K, MTP, all experts, KV on the card | 2 | **236-240** | **313-315** | 274-289 | **256-283** | **252-257** |
| 128K, DFlash2, all experts | 1 | 220 | 253 | 262 | 273 | 228 |

A range is the lower and the higher start. At 128K the "KV on the card" arm changes three settings at once, so its lead
is not the cache's alone.

### Reading, first token and memory

| Setup | Read, largest prompt, tok/s | First token, short prompt, ms | First token, largest prompt cold / repeated, s | Card peak MiB | Card free at the peak MiB | Free RAM GiB |
|---|---:|---:|---:|---:|---:|---:|
| 64K, daily setup | 7,336-7,382 | 160-180 | 8.0 / 0.07-0.09 | 20,605 | 3,955 | 13.3-13.7 |
| 64K, MTP, all experts | 7,309 | 150-160 | 8.1 / 0.04-0.05 | 23,388 | 1,172 | 13.1-13.3 |
| 64K, MTP, all experts, KV on the card | 7,408 | 140 | 8.0 / 0.04 | 23,743 | 817 | 13.7 |
| 128K, daily setup | 7,019 | 170-190 | 17.7 / 0.07 | 20,723 | 3,837 | 11.7-12.2 |
| 128K, MTP, all experts | 6,991-7,039 | 150-160 | 17.7-17.9 / 0.06-0.08 | 23,542 | 1,018 | 11.9 |
| 128K, MTP, all experts, KV on the card | 7,063-7,105 | 170 | 17.5-17.6 / 0.06-0.08 | 23,965 | 595 | 12.9 |
| 128K, DFlash2, all experts | 7,068 | 170 | 17.6 / 0.07 | 23,286 | 1,274 | 11.8 |

The largest prompt is about 58,900 tokens at 64K and about 122,200 tokens at 128K.

### Drafter against no draft model, 32K, all experts, 1 start each

| Setup | Writing tok/s: short / ~3.9K / ~28.6K | Step ms | Tokens per step | Gain |
|---|---:|---:|---:|---:|
| No draft model | 160 / 181 / 177 | 6.36 / 7.06 / 7.44 | 1.02 / 1.26 / 1.31 | - |
| DFlash2 Q8 | 217 / 265 / 273 | 9.79 / 10.97 / 11.00 | 2.13 / 2.95 / 2.96 | +36 / +46 / +54% |
| **MTP** | **239 / 298 / 292** | 8.86 / 9.95 / 10.76 | 2.11 / 2.96 / 3.15 | **+49 / +65 / +65%** |

The suffix lookup stayed on in the first row, so it is "no draft model", not "no speculation".

### Daily server at 128K (plain `8efa7e9` build, desktop apps open)

The daily setup on its own port, before and after raising only `--max-context` from 32768 to 131072. One start each.

| Reading | 32K | 128K |
|---|---:|---:|
| Step ms, 3 readings | 10.39 / 10.16 / 10.18 | 10.29 / 10.18 / 10.40 |
| BetterBench tok/s | 262.4 | 274.7 |
| 8K read tok/s | 6,640 | 6,909 |
| Engine VRAM MiB | 19,215 | 19,362 |
| Lowest free RAM GiB | 9.8 | 8.1 |

These step times come from a short fixed prompt, so do not compare them with the 32K table above. On this server a
76,964-token prompt read at 7,448 tok/s and wrote at 205 tok/s. A 121,163-token prompt read at 7,156 and wrote at
183 tok/s. The hidden fact was found both times.

### 30-minute run at 128K (MTP, all experts, 1 start)

| Item | Result |
|---|---:|
| Requests completed / failed | 598 / 0 |
| Tokens written | 507,035 |
| Writing tok/s, first 5 min / last 5 min | 312 / 339 |
| Tool-call cases correct | 298 of 300 |
| Coding jobs with tests passed | 79 of 100 |
| Card peak MiB | 23,520 of 24,560 |
| Temperature peaks, GPU / hotspot / memory | 51 / 76 / 78 °C |

Three coding tasks repeat in this run. That suits a drafter, so these are not normal writing speeds.

### What happens when the experts do not fit (December 20, 32K, DFlash2)

| Run | Over the card's 24,560 MiB by | Step ms | Control | Slower by |
|---|---:|---:|---:|---:|
| 9,599 of 10,240 experts loaded | about 1,140 MiB | 17.73 | 11.78 | 51% (50 to 52% over 3 variants) |
| All 10,240 loaded, reserve 300 MiB | about 1,200 MiB | 16.44 | 11.76 / 11.81 | about 40% |

### Screening runs that did not help

| Change | Starts | Result | Control |
|---|---:|---|---|
| Merged expert launches, DFlash2, all experts | 1 | 10.34 ms, 296.1 tok/s | 10.30-10.51 ms, 295.2-298.3 tok/s |
| DFlash2 window 5, 8,700 experts | 3 | 10.75-10.87 ms, 265.4-273.6 tok/s | window 6: 11.00-11.05 ms, 273.2-287.4 tok/s |
| DFlash2 window 8, 8,700 experts | 3 | 11.80-11.92 ms, 261.8-265.3 tok/s | the same |
| MTP window 4, all experts | 1 | 3.68 ms per token, 293 tok/s | 3.58-3.62 ms per token, 298-312 tok/s |
| MTP min-p 0.3 / 0.7, all experts | 1 each | 3.72 / 3.67 ms per token | the same |

The two DFlash2 window rows are from December 20 and ran on the plain `8efa7e9` build. MTP window 6 measured 3.53 ms per
token and 318.5 tok/s in one start. Its own control start scored 310.5, so the lead is not confirmed.
`STRATA_Q8_PACKED=0` saves 511 MiB at the same ms per token (one start).

### Output checks

| Setup | Answers flagged, of 22 per run | Tool cases |
|---|---:|---:|
| 32K, DFlash2, all experts, 2 runs | 0 / 0 | none flagged |
| 32K, MTP, 8,700 experts, 2 runs | 1 / 0 | none flagged |
| 32K, MTP, all experts, 2 runs | 2 / 2 | none flagged |
| 64K and 128K, daily setup, 1 run each | 2 / 2 | 6 of 6 each |
| 64K and 128K, MTP, all experts, 1 run each | 2 / 2 | 6 of 6 each |

**The check did not pass cleanly with MTP on all experts, nor for the daily setup at 64K and 128K.** The flagged answers
were read. One kind is a story that never uses the exact word "lighthouse" the check looks for. The other is a correct
maths working cut off by the 300-token limit. No fault was found in the content.

## Reproduce

1. Build and configure as in the [December 20 page](../2026-12-20-community-rx7900xtx-windows-sc117-dflash2-tuning/).
   The two options of the lab build were off, but the plain build is untested with all experts.
2. Restart Windows, close desktop apps and wait about 15 minutes. The desktop held 5.5 GB of video memory before the
   restart and 1.0 GB after it, and the first runs after a restart were slower (14.4 and 12.6 ms per step).
3. Apply one row of the configuration table. Check in the startup log that all 10,240 experts are on the card and that
   the whole card stays below 24,560 MiB.
4. Run 3 fresh starts per arm with a control arm in the same round, and compare step time first.

## Limits

- One PC and one model file. The card runs an overclock profile, so a stock card can be slower.
- 64K and 128K rest on 1 or 2 starts, and most screens on 1.
- MTP with all experts left about 1.0 GB free on a clean desktop at 128K. It was not tested with desktop apps open.
- Quality beyond the output checks was not measured with MTP or at 64K and 128K.
- One of the three hidden-fact checks is loose: it looks only for a number in the answer.
- One 128K start of the daily setup stopped early because of a script mistake. It is not counted.
- Raw outputs and engine logs are not in this folder. The numbers were transcribed from the run reports.
