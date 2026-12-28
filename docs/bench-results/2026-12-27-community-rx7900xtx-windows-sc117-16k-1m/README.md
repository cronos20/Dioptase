# RX 7900 XTX on Windows · SC117 from 16K to one million input tokens

At **1,000,000 input tokens**, this PC generated **183.5 tok/s**. A 512-token reply took a median **2.79 seconds** to generate. Reading a new million-token prompt took much longer. The first token arrived after **244.41 seconds** on a fresh read, or **1.30 seconds** with 999,616 tokens already cached.

On 27 December 2026, [NVIDIA AIPerf](https://docs.nvidia.com/aiperf/reference/benchmark-datasets) 0.15.0 and [EvalScope Perf](https://evalscope.readthedocs.io/en/latest/user_guides/stress_test/examples.html) 1.16.0 sent 112 streaming requests to one Carnelian server. All eight input lengths used the same experimental 1,048,576-token window. The regular server stayed configured for 524,288 tokens.

![Generation rate and time to first token by prompt length. The table below gives the values.](speed.svg)

## Speed at each input length

All central values are medians. **Decode** measures how fast the engine generated output. **Client** measures output speed over the stream after the first token. **Read** measures how fast the engine processed an uncached prompt. **TTFT** is the time from the client request to its first output token.

| Input tokens | Full replies | Decode tok/s | Range | Client tok/s | Read tok/s | Fresh TTFT (s) | Reused TTFT (s) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16,384 | 11/12 | 260.4 | 200.9–340.3 | 261.0 | 6,621.7 | 2.50 | 0.28 |
| 32,768 | 12/12 | 251.7 | 202.6–345.3 | 252.2 | 7,177.3 | 4.59 | 0.29 |
| 65,536 | 11/12 | 274.6 | 205.3–344.7 | 275.2 | 7,231.8 | 9.11 | 0.33 |
| 131,072 | 12/12 | 234.5 | 184.7–306.4 | 235.0 | 6,942.0 | 18.95 | 0.40 |
| 262,144 | 12/12 | 223.2 | 184.9–281.8 | 223.6 | 6,379.9 | 41.22 | 0.53 |
| 524,288 | 12/12 | 197.9 | 167.6–242.4 | 198.2 | 5,343.8 | 98.38 | 0.79 |
| 1,000,000 | 12/12 | 183.5 | 139.7–208.8 | 183.9 | 4,099.6 | 244.41 | 1.30 |
| 1,048,056 | 12/12 | 170.7 | 137.7–201.3 | 171.1 | 3,995.2 | 262.82 | 1.33 |

Each reply contributes one engine rate, regardless of how long it took to generate. At 1,000,000 input tokens, the sixth and seventh rates after sorting the [12 readings](timings.txt) were **183.2** and **183.7**. Their midpoint was **183.45 tok/s**, displayed as **183.5**. The arithmetic mean of all 12 was 176.875 tok/s. At 16K and 64K the median is the sixth of 11 full replies.

- **Low and peak** are the slowest and fastest complete 512-token reply averages. At one million tokens they were **139.7 and 208.8 tok/s**. Over the full sweep the peak was **345.3 tok/s** at 32,768 input tokens and the low was **137.7 tok/s** at 1,048,056. At every size the fastest reply produced structured data and the slowest wrote prose.
- From 16,384 to 1,000,000 input tokens, median generation speed fell **29.6%**. Input length also changed how long the user waited before generation started.
- The doubling series ends at a 1,048,576-token window. Its largest prompt held **1,048,056** tokens after reserving 512 for the reply and eight for Carnelian's `CTX_SLACK`. The separate decimal million row used exactly **1,000,000** input tokens.
- The engine and both clients counted the actual prompt tokens, including chat formatting. Each size has three full reads of the same first prompt and 11 requests sharing a prefix. Reuse left exactly 384 input tokens to read. Editing earlier text can invalidate that prefix.

### How much the task mattered

All columns below are in output tok/s. Code, prose and structured data are separate engine medians. The last two columns are the client measurements from their own sets of full replies. AIPerf ran first, so these columns cannot rank the two tools.

| Input tokens | Code | Prose | Data | Matched pairs | AIPerf client | EvalScope client |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16,384 | 260.4 | 214.8 | 319.4 | 261.1 | 252.0 | 262.3 |
| 32,768 | 251.7 | 218.2 | 323.8 | 252.0 | 254.7 | 250.0 |
| 65,536 | 274.6 | 207.0 | 315.4 | 268.1 | 262.3 | 276.3 |
| 131,072 | 234.5 | 195.1 | 296.7 | 248.6 | 235.0 | 240.4 |
| 262,144 | 223.2 | 187.9 | 270.7 | 223.2 | 233.4 | 214.8 |
| 524,288 | 197.9 | 174.1 | 236.8 | 200.8 | 201.5 | 197.9 |
| 1,000,000 | 183.5 | 143.7 | 205.0 | 178.1 | 186.3 | 176.0 |
| 1,048,056 | 170.7 | 141.4 | 198.5 | 164.4 | 171.1 | 173.5 |

The main run sent six tasks twice at every size. **94 of 96** replies reached 512 tokens. The matched column keeps just the **10 client and task combinations** that reached 512 at every size. It checks how much early endings change the comparison. Each task had two chances per size, so small differences between neighboring sizes should be read with care.

### Waiting for a response

| Input tokens | Fresh read range (tok/s) | Fresh TTFT range (s) | Fresh total (s) | Reused TTFT range (s) | Reused total (s) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 16,384 | 6,555.7–6,960.5 | 2.38–2.52 | 4.51 | 0.27–0.30 | 2.24 |
| 32,768 | 7,096.1–7,211.6 | 4.57–4.65 | 6.46 | 0.29–0.30 | 2.29 |
| 65,536 | 7,229.5–7,256.6 | 9.07–9.11 | 10.90 | 0.32–0.36 | 2.18 |
| 131,072 | 6,929.6–6,944.8 | 18.95–18.98 | 21.06 | 0.39–0.41 | 2.51 |
| 262,144 | 6,367.3–6,381.8 | 41.21–41.30 | 43.46 | 0.52–0.54 | 2.89 |
| 524,288 | 5,339.3–5,346.6 | 98.31–98.43 | 101.07 | 0.78–0.81 | 3.32 |
| 1,000,000 | 3,997.9–4,105.8 | 244.03–250.66 | 247.18 | 1.29–1.31 | 4.08 |
| 1,048,056 | 3,900.9–4,001.9 | 262.38–269.20 | 265.71 | 1.31–1.35 | 4.44 |

Fresh totals include all three first-prompt requests at a size, including any early endings. Reused totals use the full replies with a cached prefix. Both measure elapsed client time. First-token ranges include every reply in the corresponding set. Time spent loading the model, starting a client or cooling down between tests is outside these timings.

At exactly 1,000,000 tokens the same coding prompt ran three times with zero prefix reuse. Generation reached 183.7, 180.9 and 153.2 tok/s, a median of **180.9 tok/s**. That measures repeatability on one prompt. The **183.45 tok/s** median above covers all six tasks in the main pass.

### Short replies

All 112 requests completed. The rows below ended with `stop` before the 512-token limit. They count toward first-token timing. Only full replies in the main run contribute to the generation medians. The 16 extra fresh requests only improve the estimates of prompt reading and latency.

| Pass | Input tokens | Client | Task | Output tokens | Decode tok/s |
| --- | ---: | --- | --- | ---: | ---: |
| Main | 16,384 | EvalScope | speed-coding-01 | 20 | 151.3 |
| Main | 65,536 | AIPerf | speed-coding-01 | 337 | 279.2 |

## What the clients sent

1. **Main pass.** One local server, one request in flight, ascending input lengths, no client warm-up. At each length AIPerf sent six requests, then EvalScope sent the same six in the same order. The first AIPerf request read the whole prompt. The other 11 requests reused the pinned prefix. The expert cache stayed active throughout.
2. **Fresh repeats.** A separate server start with the same profile. EvalScope sent only the first prompt at each size in ascending order, followed by AIPerf doing the same. The engine recorded zero reused tokens on every repeat. The first prompt was identical across all three reads at each length.
3. **Workload.** Seeded numeric log rows filled the context. Each task explicitly asked the model to ignore those rows and write code, prose or structured data. [Six instructions](tasks.json) and [the generator](replay.py) reproduce the inputs. The test measures speed with a filled context. It does not score the generated code or writing. Reaching the token cap can cut an answer off mid-sentence.
4. **Sampling.** One user message, streaming, temperature 0, top-k 1, seed 0, `reasoning_effort=none` for these speed requests, 512 output tokens maximum. Vision was available on the CPU. All speed prompts were text only.
5. **Timing.** The engine reports prompt and decode rates directly. AIPerf reports per-user output throughput. EvalScope reports seconds per output token, which we inverted. For each request the client rate agrees with `(output_tokens - 1) / (total_s - first_token_s)`. The two timers have slightly different boundaries.

## Hardware and model

[Selected startup log lines](startup.txt) show the context extension, cache allocation, expert limit, draft window and prompt chunk size. The log omits local paths.

| Component | Test configuration |
| --- | --- |
| GPU | One AMD Radeon RX 7900 XTX, gfx1100, 24 GB, Smart Access Memory enabled |
| PC | Ryzen 9 7950X, 16 cores and 32 threads, 2 × 32 GB DDR5 at 6,000 MT/s, NVMe storage |
| Software | Windows 11 Pro build 26300, AMD Software Adrenalin Edition 26.10.1, driver 32.0.32015.7029 |
| GPU tuning | 2,880–2,998 MHz set range, 1,078 mV setting, 2,630 MHz VRAM with Fast Timing, +11% power limit. Global gaming preset Default. |
| Source | [Windows checkout `8efa7e9`](https://github.com/cronos20/Dioptase/tree/8efa7e9e0539e0b4e95bce212facf9d5f9b48573). The prebuilt Windows x64 HIP engine's BUILD.json lists 0.1.77 and ROCm 10.2.0a20260930. The engine binary has its own [SHA-256](components.sha256). |
| Model | Qwen4-35B-A3B SC117 abliterated UD-IQ4_XS, locally packed. Both source GGUF file hashes match [SC117 revision `f0341d1`](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF/tree/f0341d188c5a9b7b1189705216afc071a94646c7/UD-IQ4_XS). [File names and SHA-256 hashes](components.sha256) also identify the prepared trunk, draft model, expert profile, tokenizer and separate CPU vision reader. |
| Context | YaRN factor 4, 1,048,576 positions. The engine reports 262,144 trained positions. Int8 KV cache with 32,768 cells per QSA layer in VRAM and 10.31 GiB of pinned system RAM. |
| Drafting | DFlash2 Q8, window 6, confidence 0.2, no MTP fallback |
| Expert cache | 8,700 of 10,240 slots in 13.81 GiB of VRAM, warmed from the expert profile. Windows used 4 KiB pages after the large-page request failed. |
| Prompt reading | `--prefill auto` selected 6,144-token chunks. 1,024 MiB VRAM reserve. CPU vision reader with 16 threads and the F16 projector. |

The desktop, monitoring and client programs remained active. Across **828 samples** during the 32 client runs, whole-system VRAM reached **22,731 MiB** and system RAM reached **56.8 GiB**. Available RAM fell to **6.85 GiB**. The highest sampled GPU temperature was **48 °C**. [Per-run readings](resources.csv) come from server and OS counters sampled about every three seconds. Brief spikes can fall between samples.

## Separate checks

### Shorter requests with the same window

The repository's [quick benchmark](../../../terminal/tools/strata_bench.py) ran on a fresh start of the same 1M profile. All 36 measured requests succeeded. Nine short chats with 54–62 input tokens and 100 output tokens ranged from **173.4 to 395.1 tok/s**, with a median of **202.0 tok/s**. The median time to the first token was **0.144 s**. The tool also ran three six-turn agent sessions and three uncached requests per size below, capped at 24 output tokens.

| Suite label | Actual input tokens | Fresh read (tok/s) | First token (s) |
| --- | ---: | ---: | ---: |
| 4K | 4,020 | 6,854.2 | 0.603 |
| 16K | 16,058 | 7,690.2 | 2.122 |
| 32K | 32,049 | 7,651.8 | 4.219 |

[Quick benchmark JSON](results.json) preserves all request data. The local vision paths were reduced to file names and the storage device list was omitted. Its automatic quantization label `UD-IQ4` abbreviates the full `UD-IQ4_XS` file name. This is the repository's quick suite, separate from the main measurements and the [draft standard protocol](../../BENCHMARK_PROTOCOL.md). Run it from the Windows checkout's `terminal` directory on a freshly loaded server.

```powershell
python tools/strata_bench.py --url http://127.0.0.1:8094 --config C:/bench/local.json --runs 3 --long --out C:/bench/quick
```

### Recall and vision

In a separate set of synthetic checks on the same PC, the model returned all **13 requested fields across three prompts above one million tokens**. Each ran once with high reasoning effort, no prefix reuse and up to 4,096 output tokens including reasoning. The earlier 524,288-window check and the short control are shown separately in the [record of expected and observed answers](recall.json).

| Task | Window | Input tokens | Correct fields | Output tokens | Total (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Five rows and an image | 524,288 | 492,164 | 6/6 | 390 | 92.29 |
| Five rows, short check | 1,048,576 | 32,410 | 5/5 | 161 | 4.97 |
| Five rows | 1,048,576 | 1,000,220 | 5/5 | 354 | 246.70 |
| Two linked lookups | 1,048,576 | 1,011,641 | 2/2 | 852 | 253.57 |
| Five rows and an image | 1,048,576 | 1,041,518 | 6/6 | 300 | 269.59 |

The 1,041,518-token prompt put a 480 × 300 image at the end of 61,250 rows. The answer included the code `RK-7642`, which appeared only in the image, plus five values from different parts of the table. These are limited lookup tests. They cannot establish general reasoning quality across a million tokens.

## Verify and repeat

- [96 main requests](requests.csv) and [16 fresh repeats](fresh.csv) give one row per request in run order. `input_sha256` covers the UTF-8 user message. `read` and `reused` count input tokens. `full_512` is 1 for a 512-token reply ending at the limit. `expert_hit_pct` is the decode expert cache hit rate. Times use the suffix `_ms` or `_s`, and `_tps` means tokens per second.
- [Main engine lines](timings.txt) and [repeat engine lines](fresh-timings.txt) follow the same order. [summarize.py](summarize.py) checks each timing line, token count, reuse pattern and client rate, then prints the medians. Use Python 3.10 or newer from this report directory.

```powershell
python -B summarize.py
```

For a new run, start with a working Windows Carnelian installation and these model files. Replace the path placeholders in [config.example.json](config.example.json), including the separate draft pack, vision binary and log location. Save it as `local.json` outside the repo. The example uses port 8094 on loopback. It needs the GPU to itself. Start it from the Windows checkout's `terminal` folder.

```powershell
python -u serve/server.py --engine strata --config C:/bench/local.json --host 127.0.0.1 --port 8094
```

The clients used separate Python 3.12.11 environments. The prompt generator used Python 3.14.7 and `regex` 2026.4.4. With `uv` installed, these commands set up isolated environments in a scratch directory. Keep the output folders outside the report and use a new folder for each run.

```powershell
uv venv --python 3.12 C:/bench/ai
uv pip install --python C:/bench/ai/Scripts/python.exe aiperf==0.15.0
uv venv --python 3.12 C:/bench/ev
uv pip install --python C:/bench/ev/Scripts/python.exe "evalscope[perf]==1.16.0"
uv venv --python 3.14 C:/bench/inputs
uv pip install --python C:/bench/inputs/Scripts/python.exe regex==2026.4.4
```

From the report folder, set the first two paths to the packed tokenizer and the Windows checkout's tools directory. The [replay script](replay.py) verifies the message hashes before sending anything. Omit `--run` for offline input generation. Restart the same server between the main and fresh commands. The server must report zero prefix hits for every fresh repeat.

```powershell
$opts = @('--tokenizer', 'C:/bench/pack/tokenizer', '--tools', 'C:/bench/Carnelian/terminal/tools',
          '--aiperf', 'C:/bench/ai/Scripts/aiperf.exe', '--evalscope', 'C:/bench/ev/Scripts/evalscope.exe')
C:/bench/inputs/Scripts/python.exe -B replay.py @opts --out C:/bench/main --run
# Restart the server before running the fresh passes.
C:/bench/inputs/Scripts/python.exe -B replay.py @opts --out C:/bench/fresh --fresh-only --run
```

The original harness waited at least four seconds between clients. After more than 60 seconds of sampled GPU power above 340 W, or a sampled GPU temperature of at least 85 °C, it delayed the next client until five minutes after the latest trigger. The replay script offers a fixed `--rest` interval. It does not monitor the card or reproduce those adaptive pauses. Machine load, draft acceptance and the mix of tasks can change the results.
