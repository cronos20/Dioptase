# [Benchmark] RX 7900 XTX (gfx1100, Windows, 64 GB RAM) / Qwen4-35B-A3B SC117 UD-IQ4_XS / Community — DFlash2 window 6 plus an expert-slot cap of 8,700

Qwen4-35B-A3B **UD-IQ4_XS** (the SC117 abliterated community fine-tune, with the stock Unsloth pack as a reference) on one
**RX 7900 XTX 24 GB (gfx1100), Windows, 64 GB system RAM**. The engine is this fork's `windows-7900xtx` branch,
source-built at commit `8efa7e9` (engine 0.1.77). Measured 2026-12-20 as a tuning sweep for a daily-driver server with
a 32K context and `reasoning_effort` high.

Three things worth sharing:

1. **Tuned result**: **275.9 ± 6.3 tok/s** over 3 server starts, **282.6 tok/s** on the final BetterBench run, 8K prompt
   read **6,654 to 6,697 tok/s**, first token **0.18 s**. The same model on the same PC with Strata 0.1.85 measured
   **145.8 tok/s**.
2. **Fast Mode reads prompts much faster with an expert-slot cap.** Fast Mode removes `STRATA_EXPERT_SLOTS_MAX`. On this
   PC the engine then placed about 9,800 experts in VRAM, and both prompt reading and decode steps got slower. Keeping
   the cap at `8700` gave an 8K read of **6,654 tok/s instead of 2,445** (2.7x) and **9% shorter steps** (10.99 ms
   instead of 12.11 ms). Any cap from 8,400 to 9,000 measured the same.
3. **Judge on step time, not on one tok/s median.** The BetterBench median moved by up to 9% between identical server
   starts. Step time moved by 2% at most. Every comparison below uses 3 fresh server starts and a control in the same
   round.

## Hardware and software

- GPU: RX 7900 XTX 24 GB (gfx1100), Adrenalin 26.10.1
- CPU: Ryzen 9 7950X · RAM: 64 GB · model and packs on NVMe
- OS: Windows (build not recorded)
- Engine: this repository, branch `windows-7900xtx`, commit `8efa7e9`, source-built (engine 0.1.77) with the ROCm wheels
  the build script pins (`10.2.0a20260930`)
- Model: Qwen4-35B-A3B SC117 abliterated, UD-IQ4_XS, expert profile 40x256, served as
  `qwen4-35b-a3b-custom-sc117-abliterated-ud-iq4-xs`
- Reference model: stock Unsloth Qwen4-35B-A3B UD-IQ4_XS, same pack layout
- DFlash2 drafter: `RadixArk/Qwen4-35B-A3B-Dflash2` (about 754 MB, SHA-256 checked against the model page), packed to Q8
  with `terminal/tools/dflash2_pack.py`
- MTP sidecar for the MTP arms: an `mtp-rt` folder built from a BF16 source, not from the Unsloth Q8 MTP GGUF
- Baseline engine: Strata 0.1.85 with MTP, `--spec 3 --spec-min-p 0.5`, VRAM reserve 1,280 MiB, 32K context

## Configuration (chosen arm)

Start from `config-template-256k-bf16.json` and the guide's "Using DFlash2 instead of MTP" and "Switching to Fast Mode"
steps (`WINDOWS_GUIDE.md`, section 7). The chosen arm differs from that result in these settings:

| Setting | Chosen value | Note |
|---|---|---|
| Drafter | DFlash2 Q8 pack, window 6, `--draft-conf 0.2` | `STRATA_XTX_FUSE=169225346`, as the guide says for DFlash2 |
| Mode | Fast Mode | Wording can differ between identical runs, by design |
| `STRATA_EXPERT_SLOTS_MAX` | `8700` | Kept in Fast Mode. This is the finding in point 2 |
| `STRATA_PREFILL_CPU_SHARE` | `0` | Kept in Fast Mode. Keeps the CPU out of prompt reading |
| `--vram-reserve-mib` | `1024` | 768 was slower in a single run (230.0 against 237.1 tok/s) |
| `--prefill` | `auto:16384` | The engine logs a warning for chunks of 8,192 or more on this card. 118 such reads and three prompts of about 30K tokens ran clean here. Plain `auto` is the fallback |
| `--max-context` | `32768` | 64K measured about 156 tok/s at about 17 ms per step in 3 of 3 starts with `--kv-resident 32768` |
| Draft vocabulary | Full (`draft_vocab.bin`) | 251.0 against 241.7 tok/s in single runs |
| `reasoning_effort` | high (the default when absent) | Measured thinking tokens on one prompt: none 0, low 38, high 134 |

The engine also turns on switches by itself for this card that are not in the config file. The startup log of the
chosen arm showed, among others, `STRATA_GDN_SPLIT` on, `STRATA_KV_HOST_DMA=1`, `STRATA_KV_STAGE_FIT=1` and the
256-thread attention kernel. Read the startup log for the effective set.

## Method

- Yardstick: BetterBench 26.12.1.1 against the server on a test port. The fork's README uses BetterBench
  0.6.1 and a 256K maximum context, so its numbers and these are not directly comparable.
- Each arm gets **3 fresh server starts**, rotated between arms. The ± value is the spread across those starts.
- Each start also runs two fixed jobs with `reasoning_effort` high and exactly **1,500 generated tokens**, so that
  seconds compare like for like: a **long job** (summarise a 77,931-character document, about 23,000 prompt tokens, read
  fresh with no prompt cache) and a **short job** (a 60-word email prompt).
- Step time (ms per decode step) and tokens per step come from the engine's own timings.
- A change counts only if it beats the control's spread in the same round. The sweep stopped when the best alternative
  gained less than 2%.
- Output check: a 9-task check, two passes, on the chosen arm.
- Rows marked "single run" come from the earlier screening rounds and sit inside the start-to-start noise unless the gap
  is large.

## Results

### Seven arms, 3 server starts each (SC117, 32K context, thinking high)

| Arm | tok/s | Step ms | Tokens per step | 8K read tok/s | Long job s | Short job s |
|---|---|---|---|---|---|---|
| **DFlash2 window 6, Fast Mode, slot cap 8,700** | **275.9 ± 6.3** | 10.99 | 2.75 | 6,654 | **8.7** (3.09 read + 5.62 write) | **7.1** |
| Exact Mode, MTP, min-p 0.5 | 232.4 ± 2.5 | 10.12 | 2.22 | 6,727 | 9.3 | 7.8 |
| Exact Mode, DFlash2 window 6 | 242.7 ± 4.8 | 12.57 | 2.77 | 6,648 | 9.5 | 7.9 |
| DFlash2 window 6, Fast Mode, no slot cap | 254.6 ± 7.0 | 12.11 | 2.75 | 2,445 | 11.9 | 7.9 |
| Fast Mode with CPU prefill share off, MTP, min-p 0.3 | 243.3 ± 10.8 | 11.78 | 2.64 | 1,761 | 14.4 | 7.7 |
| Fast Mode, MTP, min-p 0.5 | 240.2 ± 6.0 | 11.96 | 2.65 | 1,688 | 14.5 | 7.9 |
| Fast Mode, MTP, min-p 0.3 | 237.2 ± 7.1 | 11.94 | 2.62 | 1,679 | 14.7 | 8.0 |

The chosen arm's slowest start (16.2 s for both jobs) beat the best start of Exact Mode with MTP (17.0 s).

### Last round around the chosen arm, 3 server starts each

| Variant | tok/s | Both jobs s |
|---|---|---|
| Window 6, cap 8,700 (control) | 279.9 ± 7.1 | 15.6 |
| Cap 8,400 | 275.6 | 15.6 |
| Cap 9,000 | 280.5 | 15.7 |
| Window 5 | 269.4 | 16.0 |
| Window 8 | 263.4 | 16.1 |

The best alternative is within 0.2% of the control, so the configuration stayed as it was.

### Acceptance runs on the chosen arm

| Check | Result |
|---|---|
| BetterBench, 4 separate starts | 270.6 / 282.9 / 274.1 / 279.1 tok/s |
| Final BetterBench on the live port | 282.6 tok/s, 8K read 6,697 tok/s, first token 0.18 s |
| Stock UD-IQ4_XS, same settings | 271.0 tok/s |
| 9-task output check, two passes | Pass |
| Long job without the 1,500-token cap | 9.2 s fresh, 5.3 s with the prompt cached |

### Where it started

| Setup | tok/s | First token s | 8K read tok/s |
|---|---|---|---|
| Strata 0.1.85, SC117, fresh start | 145.8 | 1.96 | 526 |
| Strata 0.1.85, SC117, after hours of uptime | 120.5 | 2.06 | not measured |
| This fork, SC117, template settings at 32K (Exact Mode, MTP 5) | 210.9 | 0.48 | 4,465 |
| This fork, stock, Exact Mode, MTP 5 | 202.9 | not recorded | not recorded |
| This fork, stock, Exact Mode, no drafter | 137.0 | 0.23 | 6,730 |

### Screening runs that did not help (single runs)

| Change | tok/s | Against |
|---|---|---|
| MTP depth 3 / 4 / 5 / 6, Exact Mode | 197.5 / 210.5 / 210.9 / 216.0 | each other |
| Lookup chain off / 2 / 4, Exact Mode | 204.6 / 208.3 / 216.9 | 210.9 at 3 |
| VRAM reserve 768 MiB | 230.0 | 237.1 |
| Embeddings in VRAM | 240.0 | 251.0 |
| Speculation cost rule off | 233.2 and 226.5 | 251.0 |
| Queue flush at 50 or 200 microseconds | 171 to 180 | 251.0 |
| 8-bit hyper-connection link | 142.9 | 251.0 |
| Exact Mode with MTP min-p 0.3 | about 120, in 3 of 3 starts | 232.4 at min-p 0.5 |
| 64K maximum context | 155.3 and 157.0 | 237.1 at 32K |

### Where a decode step goes

Share of one decode step on a DFlash2 arm, measured with the engine's timers on (12.8 ms per step with timers).

| Part | Share |
|---|---|
| Expert matmuls and combine | 28% |
| Recurrent attention (GDN) | 18% |
| Hyper-connection link | 14% |
| DFlash2 drafting | 11% |
| Sparse attention and KV | 9% |
| Shared expert | 5% |
| Output head | 4% |
| Router | 3% |
| Waits | 3% |
| Rest | 5% |

## Reproduce

1. Build this branch from source as in `WINDOWS_GUIDE.md`.
2. Download and pack the DFlash2 drafter (`docs/AGENT_SETUP.md`, sections 3b and 4).
3. Copy `config-template-256k-bf16.json`, apply the guide's DFlash2 and Fast Mode steps, then apply the table under
   "Configuration". Use a port other than the one your daily server uses.
4. For each arm, start the server fresh 3 times. On each start run BetterBench once, then the long and the short job
   with `max_tokens` 1500 and `reasoning_effort` high. Note ms per step and tokens per step from the engine log.
5. Run a control arm in the same round and compare step time, tokens per step and job seconds before tok/s.

## Limits

- One machine and one card. The slot-cap effect depends on how much VRAM other programs hold. Speed with browsers
  holding VRAM was not measured with the cap on.
- No coding workload was measured. This fork's own finding is that MTP writes 9 to 17% faster than DFlash2 on replayed
  coding sessions. The DFlash2 choice here rests on chat, summary and short-prompt work at 32K.
- Fast Mode wording differs between identical runs. `--deterministic` was not measured.
- Early in the sweep some server starts ran at 14 to 15 ms per step instead of about 11. None appeared in the last 30 or
  more starts, and the cause was not found.
- BetterBench's automatic "repetition" flag fired on two runs of an arithmetic task. Both replies were cut off by a
  300-token limit. The same question passed in the output check without that limit.
- Raw BetterBench outputs and engine logs are not in this folder. The numbers were transcribed from the run reports on
  the test machine.
