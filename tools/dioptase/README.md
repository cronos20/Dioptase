# Dioptase stability tracker for the RX 7900 XTX

Open [index.html](index.html) locally in Edge, Chrome or Firefox. If you only want the tracker, download that one file using GitHub’s **Download raw file** button and double-click it. To run the probes, keep the Python and PowerShell files in this directory together.

The tracker works offline. Your edits stay in the current browser. Use **Local data → Export JSON** for a private backup before moving the file, clearing browser data or changing devices. Restore from the same menu. The dashboard does not upload logs or execute commands.

## What the baseline covers

The [December 21 measurements](https://github.com/cronos20/Dioptase/blob/ee26f6e06aabf022ee5286b73e4d6e86edfe0edb/README.md#32k-256k-and-512k-context) cover two completed 512K text starts. At roughly 492K text tokens they reached 5,745–5,885 tok/s prefill, 79–85 seconds to first token and 196–210 tok/s decode. The chart connects range midpoints. Select **Compare runs** for differences against both ends of each range.

A PC reset interrupted a separate start between those two. GPU tuning also changed. The exact restart time, cause and settings per attempt are unknown. The [vision check](https://github.com/cronos20/Dioptase/blob/ee26f6e06aabf022ee5286b73e4d6e86edfe0edb/README.md#decision-512k-with-vision) covered 32,751 text tokens and a separate picture. No 492K mixed request was reported on December 21. These historical records stay fixed. Add later observations as new runs.

The [December 27 follow-up](../../docs/bench-results/2026-12-27-community-rx7900xtx-windows-sc117-16k-1m/README.md#recall-and-vision) subsequently recorded a 492,164-input-token image-plus-lookups probe in the 512K window (6/6 fields matched). That is a single synthetic correctness probe, not completion of the matched A/B/C stability matrix or soak below; keep the two results separate.

## Run on Windows

1. Use an existing working Windows HIP installation and Python environment. Keep the same daily SC117 Qwen4-35B-A3B UD-IQ4_XS, DFlash2 Q8 and Fast Mode configuration. The original reference build was `8efa7e9`. Record the actual build, driver, power limit, VRAM timing and frequency, voltage, cooling and any other changes. Keep a separate profile for each setup.
2. Open **Test matrix → Profile settings**. Enter the path to this folder, your Windows checkout, and the daily JSON filename under its `terminal` folder. Use absolute paths inside that JSON for the engine, model and CPU vision files. The runner checks the fixed 524,288 context, int8 KV, 32,768 resident, 1,024 MiB reserve, 8,700 slots, draft settings and CPU reader settings. It writes an isolated config copy under `runs` and listens on loopback port 18080.
3. Start with GPU defaults. Follow each row’s **Checklist** in two local PowerShell windows. Save your work and stop the normal server first. Record independent sensor data every second. Close browsers and other GPU apps before loading the model. Copy the checklist to a local text editor first or view it on a separate device.
4. Run A/B/C, B/C/A, then C/A/B from fresh processes. A disables the reader. B loads it and runs the same text. C adds a fresh 512 × 512 grid to each request. A separate image follows B and C. All arms finish with arithmetic and 60 seconds of monitored idle. Review the nine starts before block 4, which repeats C for at least 30 minutes and 10 additional cycles. Each profile and cell gets a unique folder. Start a new profile after any interrupted campaign.
5. Stop on a fault or a **STOP** message. End the test server with Ctrl+C in window 1 and verify the processes exited. A disconnected client cannot guarantee GPU work stopped immediately. After a reset restore the run variables and export Windows events before more load. **Runbook → Check today’s Windows restarts** shows local boot and shutdown evidence independently of the benchmark.
6. Choose **Import logs** and select `events.jsonl` and `memory.jsonl` from a single run folder together. You can also enter results manually. Check the draft against raw logs, review correctness and record incidents before saving. Keep raw data private. The run folder can contain paths, API credentials and Windows event details.

## Read decisions

The runner polls whole-card telemetry, physical memory and commit headroom about once per second. These are proposed operating margins for this experiment.

| Gate | Free VRAM | Available RAM | Commit headroom |
| --- | ---: | ---: | ---: |
| Five post-load readings | ≥ 2,560 MiB | ≥ 14 GiB | ≥ 12 GiB |
| Review | < 2,048 MiB | < 8 GiB | < 8 GiB |
| Stop | < 1,536 MiB | < 6 GiB | < 6 GiB |

**Criteria** lists the correctness, timing, stability and recovery checks. Blank fields are missing evidence. Reset and Fail block qualification. Pending and Review require further evidence. Pass applies to one start. Check all ten starts and review the external logs before qualifying a specific profile. Never combine profiles or count soak cycles as independent starts.

Use `report.py` to compare the three paired blocks for the standard 8,192 → 32,751 → 245,000 → 492,000 ramp. Review speed separately from stability. Edited ramps use the last target for the main result and stay outside the standard paired report. These probes use synthetic inputs. They cannot reproduce unpublished prompts exactly.

## Offline tests

Run `python selftest.py` for simulated telemetry, streaming, correctness, target validation and the full matrix. Run `node dashboard.test.cjs` for the dashboard logic, imports, backups and decision boundaries. Neither test loads a model. Windows event capture and live GPU behavior require validation on the target PC.
