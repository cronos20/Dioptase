#!/usr/bin/env python3
"""Rebuild the exact prompts. Pass --run to send them to a running local Carnelian server."""

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
MODEL = "qwen4-35b-a3b-sc117-df-1m-yarn4"
OUTPUT = 512
SLACK = 8  # Carnelian's CTX_SLACK
CHAT_TEMPLATE_TOKENS = 23  # SC117, one user message, reasoning_effort="none"
TARGETS = (16384, 32768, 65536, 131072, 262144, 524288, 1000000, 1048576 - OUTPUT - SLACK)


def load_tokenizer(path):
    from strata_tokenizer import Tokenizer

    cfg = json.loads((path / "tokenizer.json").read_bytes())
    vocab = json.loads((path / "vocab.json").read_bytes())
    words = [None] * len(vocab)
    for word, i in vocab.items():
        words[i] = word
    return Tokenizer(
        words,
        (path / "merges.txt").read_text(encoding="utf-8").split("\n"),
        json.loads((path / "token_type.json").read_bytes()),
        cfg["pre"],
        cfg["special_ids"],
        normalizer=cfg.get("normalizer"),
    )


def make_prefix(target):
    rng = random.Random(target)
    count = (target - CHAT_TEMPLATE_TOKENS - 256) // 17
    return f"Reference log batch {target}\n" + "".join(
        f"row {100000 + i:06d} value {rng.randint(100000, 999999):06d}\n"
        for i in range(count)
    ) + "\n"


def build(target, tok, tasks):
    prefix = make_prefix(target)
    shared = target - 384
    prefix_length = len(tok.encode(prefix))
    if prefix_length < shared:
        raise ValueError("Prefix too short for this tokenizer")
    for task in tasks:
        suffix = (
            "\nIgnore the preceding reference log. "
            "Complete the following independent task.\n" + task["prompt"]
        )
        marker = "Reference marker "
        pad = target - CHAT_TEMPLATE_TOKENS - prefix_length - len(tok.encode(marker + suffix))
        for _ in range(8):
            tail = marker + ("0" * pad) + suffix
            delta = target - CHAT_TEMPLATE_TOKENS - prefix_length - len(tok.encode(tail))
            if not delta:
                break
            pad += delta
        text = prefix + tail
        if len(tok.encode(text)) + CHAT_TEMPLATE_TOKENS != target:
            raise ValueError("Tokenizer mismatch for " + task["id"])
        yield task["id"], {
            "model": MODEL,
            "messages": [{"role": "user", "content": text}],
            "temperature": 0.0,
            "top_k": 1,
            "seed": 0,
            "reasoning_effort": "none",
            "stream": True,
            "stream_options": {"include_usage": True},
            "max_tokens": OUTPUT,
            "strata_prefix": {"tokens": shared},
        }


def commands(args, target, dataset):
    base = f"http://127.0.0.1:{args.port}"
    count = "1" if args.fresh_only else "6"
    ai = args.out / f"{target}-aiperf"
    ev = args.out / f"{target}-evalscope"
    yield [
        args.aiperf, "profile", "--model", MODEL, "--endpoint-type", "chat", "--url", base,
        "--streaming", "--use-server-token-count", "--input-file", str(dataset),
        "--custom-dataset-type", "raw-payload", "--dataset-sampling-strategy", "sequential",
        "--tokenizer", "builtin", "--request-count", count, "--concurrency", "1",
        "--workers-max", "1", "--no-server-metrics", "--no-gpu-telemetry", "--ui-type", "none",
        "--artifact-dir", str(ai), "--export-level", "records", "--export-outputs-json",
        "--no-auto-plot", "--request-timeout-seconds", "1200",
    ]
    yield [
        args.evalscope, "perf", "--model", MODEL, "--api", "openai",
        "--url", base + "/v1/chat/completions", "--stream", "--dataset", "line_by_line",
        "--dataset-path", str(dataset), "--no-test-connection", "--warmup-num", "0",
        "--number", count, "--parallel", "1", "--num-workers", "1",
        "--max-prompt-length", "2200000", "--outputs-dir", str(ev), "--no-timestamp",
        "--read-timeout", "1200", "--total-timeout", "1500", "--log-every-n-query", "1",
        "--seed", "0",
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tokenizer", type=Path, required=True, help="Packed tokenizer directory")
    parser.add_argument("--tools", type=Path, default=HERE.parents[2] / "terminal" / "tools")
    parser.add_argument("--out", type=Path, required=True, help="New output directory")
    parser.add_argument("--run", action="store_true", help="Actually benchmark the loopback API")
    parser.add_argument("--fresh-only", action="store_true",
                        help="Repeat just the first prompt per size, first EvalScope then AIPerf")
    parser.add_argument("--port", type=int, default=8094)
    parser.add_argument("--aiperf", default="aiperf", help="AIPerf executable")
    parser.add_argument("--evalscope", default="evalscope", help="EvalScope executable")
    parser.add_argument("--rest", type=float, default=4.0, help="Minimum rest in seconds between tools")
    args = parser.parse_args()
    if args.rest < 0 or not 1 <= args.port <= 65535:
        parser.error("Check --rest and --port")
    args.out = args.out.resolve()
    args.out.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(args.tools.resolve()))
    tok = load_tokenizer(args.tokenizer)
    tasks = json.loads((HERE / "tasks.json").read_bytes())
    with (HERE / "requests.csv").open(encoding="utf-8", newline="") as f:
        hashes = {(int(r["input_tokens"]), r["task"]): r["input_sha256"] for r in csv.DictReader(f)}
    plan = []
    for target in TARGETS:
        dataset = args.out / f"{target}.jsonl"
        selected = tasks[:1] if args.fresh_only else tasks
        with dataset.open("x", encoding="utf-8", newline="\n") as f:
            for task, body in build(target, tok, selected):
                content = body["messages"][0]["content"]
                if hashlib.sha256(content.encode()).hexdigest() != hashes[target, task]:
                    raise ValueError(f"Prompt mismatch for {target} {task}")
                print(json.dumps(body, ensure_ascii=False, separators=(",", ":")), file=f)
        print(f"{target:>9,} input tokens, {len(selected)} verified prompts", flush=True)
        plan.append(tuple(commands(args, target, dataset)))
    if args.fresh_only:
        todo = [pair[client] for client in (1, 0) for pair in plan]
    else:
        todo = [cmd for pair in plan for cmd in pair]
    if args.run:
        env = {k: v for k, v in os.environ.items() if not any(
            name in k.upper() for name in (
                "API_KEY", "TELEMETRY_KEY", "ACCESS_TOKEN", "HF_TOKEN", "SECRET",
                "BEARER", "WANDB", "MLFLOW", "AIPERF_", "OPENAI_", "STRATA_KEY"
            )
        )}
        env.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8", HF_HUB_OFFLINE="1",
                   NO_COLOR="1", COLUMNS="200", HF_HUB_DISABLE_TELEMETRY="1", MODELSCOPE_OFFLINE="1", DO_NOT_TRACK="1",
                   NO_PROXY="localhost,127.0.0.1", TOKENIZERS_PARALLELISM="false",
                   OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", RAYON_NUM_THREADS="1")
        for index, cmd in enumerate(todo):
            if index:
                time.sleep(args.rest)
            subprocess.run(cmd, check=True, env=env)


if __name__ == "__main__":
    main()
