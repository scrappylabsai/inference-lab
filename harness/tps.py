#!/usr/bin/env python3
"""(12-03 fix: first token = first content OR reasoning delta; a hidden-reasoning prefix inflated decode.)
Same-prompt decode speed: fixed 512-token completion, temp 0, streaming, decode excl. TTFT.
Usage: tps.py BASE_URL MODEL [runs]   -> 1 warm-up + N timed runs, prints each + median."""
import json, statistics, sys, time, urllib.request

base, model = sys.argv[1].rstrip("/"), sys.argv[2]
runs = int(sys.argv[3]) if len(sys.argv) > 3 else 3
PROMPTS = {
    "lru": "Write a complete, well-commented Python module implementing a thread-safe LRU cache "
           "with TTL expiry, a decorator interface, and unit tests using unittest.",
    "prose": "Explain to a small-business owner, in plain friendly prose, how to plan a week of "
             "staff schedules around a busy holiday weekend. Use several paragraphs.",
}

def one(prompt):
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}],
                       "max_tokens": 512, "min_tokens": 512, "ignore_eos": True,
                       "temperature": 0, "stream": True,
                       "stream_options": {"include_usage": True},
                       "chat_template_kwargs": {"enable_thinking": False}}).encode()
    req = urllib.request.Request(base + "/chat/completions", body, {"Content-Type": "application/json"})
    t0 = time.time(); first = None; toks = None
    with urllib.request.urlopen(req, timeout=600) as r:
        for line in r:
            line = line.decode().strip()
            if not line.startswith("data:") or line == "data: [DONE]":
                continue
            d = json.loads(line[5:])
            delta = d["choices"][0]["delta"] if d.get("choices") else {}
            if (delta.get("content") or delta.get("reasoning_content") or delta.get("reasoning")) and first is None:
                first = time.time()
            if d.get("usage"):
                toks = d["usage"]["completion_tokens"]
    t1 = time.time()
    return toks, first - t0, (toks - 1) / (t1 - first)

for name, p in PROMPTS.items():
    one(p)  # warm-up
    rates = []
    for i in range(runs):
        toks, ttft, tps = one(p)
        rates.append(tps)
        print(f"{model} {name} run{i+1}: {toks} tok, ttft {ttft*1000:.0f} ms, decode {tps:.1f} tok/s")
    print(f"{model} {name} MEDIAN {statistics.median(rates):.1f} tok/s (min {min(rates):.1f}, max {max(rates):.1f})")
