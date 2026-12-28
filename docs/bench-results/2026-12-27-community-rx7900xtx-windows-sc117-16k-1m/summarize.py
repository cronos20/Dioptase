#!/usr/bin/env python3
"""Verify the published speed rows against Carnelian timings and print the context table."""

import csv
from math import isclose
from pathlib import Path
import re
from statistics import median

HERE = Path(__file__).resolve().parent
SIZES = (16384, 32768, 65536, 131072, 262144, 524288, 1000000, 1048056)
KEYS = ("input_tokens", "reused", "read", "prefill_ms", "prefill_tps", "output_tokens",
        "decode_ms", "engine_tps", "draft_accepted", "draft_proposed")
TIMING = re.compile(
    r"^strata serve: prompt (\d+) tokens = (\d+) reused \+ (\d+) read in (\d+) ms "
    r"\(([\d.]+) tok/s\), (\d+) generated in (\d+) ms \(([\d.]+) tok/s\), "
    r"drafts accepted (\d+) of (\d+)"
)


def load_rows(table, log, expected):
    with (HERE / table).open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    lines = (HERE / log).read_text(encoding="utf-8").splitlines()
    if len(rows) != expected or len(lines) != len(rows):
        raise ValueError(f"Unexpected number of requests in {table}")
    for i, (row, line) in enumerate(zip(rows, lines), 1):
        match = TIMING.match(line)
        if not match or any(float(row[k]) != float(v) for k, v in zip(KEYS, match.groups())):
            raise ValueError(f"Engine timing mismatch in request {i}")
        if int(row["read"]) + int(row["reused"]) != int(row["input_tokens"]):
            raise ValueError(f"Token count mismatch in request {i}")
        if int(row["full_512"]) != int(row["output_tokens"] == "512" and row["finish"] == "length"):
            raise ValueError(f"Output length mismatch in request {i}")
        if not 0 < float(row["first_token_s"]) < float(row["total_s"]):
            raise ValueError(f"Latency mismatch in request {i}")
        span = float(row["total_s"]) - float(row["first_token_s"])
        client_rate = (int(row["output_tokens"]) - 1) / span
        if not isclose(client_rate, float(row["client_tps"]), rel_tol=1e-5, abs_tol=0.001):
            raise ValueError(f"Client rate mismatch in request {i}")
    return rows


def verify():
    rows = load_rows("requests.csv", "timings.txt", 12 * len(SIZES))
    extra = load_rows("fresh.csv", "fresh-timings.txt", 2 * len(SIZES))
    if [(r["tool"], int(r["input_tokens"])) for r in extra] != [
        (tool, n) for tool in ("EvalScope", "AIPerf") for n in SIZES
    ]:
        raise ValueError("Unexpected order in the fresh passes")
    for n in SIZES:
        group = [r for r in rows if int(r["input_tokens"]) == n]
        ai, ev = group[:6], group[6:]
        if len(group) != 12 or {r["tool"] for r in ai} != {"AIPerf"} or {r["tool"] for r in ev} != {"EvalScope"}:
            raise ValueError(f"Unexpected tool mix at {n}")
        if len({r["task"] for r in ai}) != 6 or any(
            (a["task"], a["input_sha256"]) != (b["task"], b["input_sha256"]) for a, b in zip(ai, ev)
        ):
            raise ValueError(f"Prompt mismatch at {n}")
        if [int(r["reused"]) for r in group] != [0] + [n - 384] * 11:
            raise ValueError(f"Unexpected prompt reuse at {n}")
        for r in extra:
            if int(r["input_tokens"]) != n:
                continue
            if int(r["reused"]) or any(r[k] != ai[0][k] for k in ("input_sha256", "task")):
                raise ValueError(f"Fresh prompt mismatch at {n}")
    return rows, extra


def rates(group, key):
    return [float(r[key]) for r in group]


def summarize(rows, extra):
    # Restrict a second calculation to pairs that reached the cap at every size.
    eligible = set.intersection(*(
        {(r["tool"], r["task"]) for r in rows
         if int(r["input_tokens"]) == n and r["full_512"] == "1"}
        for n in SIZES
    ))
    for n in SIZES:
        group = [r for r in rows if int(r["input_tokens"]) == n]
        fresh = [group[0]] + [r for r in extra if int(r["input_tokens"]) == n]
        full = [r for r in group if r["full_512"] == "1"]
        speeds = rates(full, "engine_tps")
        matched = [r for r in full if (r["tool"], r["task"]) in eligible]
        yield {
            "size": n,
            "count": len(full),
            "decode": median(speeds),
            "by_workload": {
                category: median(rates([r for r in full if r["workload"] == category], "engine_tps"))
                for category in ("code", "prose", "data")
            },
            "matched_count": len(matched),
            "matched": median(rates(matched, "engine_tps")),
            "ai": median(rates([r for r in full if r["tool"] == "AIPerf"], "client_tps")),
            "ev": median(rates([r for r in full if r["tool"] == "EvalScope"], "client_tps")),
            "low": min(speeds),
            "high": max(speeds),
            "client": median(rates(full, "client_tps")),
            "prefill": median(rates(fresh, "prefill_tps")),
            "first": median(rates(fresh, "first_token_s")),
            "fresh_low": min(rates(fresh, "first_token_s")),
            "fresh_high": max(rates(fresh, "first_token_s")),
            "fresh_total": median(rates(fresh, "total_s")),
            "cached": median(rates(group[1:], "first_token_s")),
            "elapsed": median(rates([r for r in full if int(r["reused"])], "total_s")),
        }


if __name__ == "__main__":
    data, fresh = verify()
    print("     input  n   engine    low   high  client   prefill   cold_s  warm_s  warm_total_s")
    for v in summarize(data, fresh):
        print(("{size:10,d} {count:2d}  {decode:7.2f} {low:6.1f} {high:6.1f} {client:7.2f} "
               "{prefill:9.1f} {first:8.3f} {cached:7.3f} {elapsed:13.3f}").format(**v))
    print("     input  matched_n  matched_engine   AIPerf_client   EvalScope_client  fresh_total_s")
    for v in summarize(data, fresh):
        print(("{size:10,d} {matched_count:10d}  {matched:14.2f} {ai:15.2f} "
               "{ev:18.2f} {fresh_total:14.3f}").format(**v))
    print("     input     code    prose     data")
    for v in summarize(data, fresh):
        print("{:10,d} {:8.2f} {:8.2f} {:8.2f}".format(v["size"], *v["by_workload"].values()))
    for r in data + fresh:
        if r["full_512"] == "0":
            print("Short output", "repeat" if r in fresh else "main", r["input_tokens"], r["task"], r["tool"], r["output_tokens"])
