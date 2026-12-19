#!/usr/bin/env python3
"""Aggregate decode speed at N concurrent streams. Same two prompts as tps.py (LRU code, prose), 512 tokens each,
thinking off, temp 0 requested. Each stream gets a unique first line so no two share a prefix.
Aggregate = all completion tokens / wall from first send to last byte (includes prefill, so it is a floor).
Usage: conc.py BASE MODEL N [N ...]"""
import json, sys, threading, time, urllib.request
base, model = sys.argv[1].rstrip("/"), sys.argv[2]
levels = [int(x) for x in sys.argv[3:]] or [4, 16]
PROMPTS = {
    "lru": "Write a complete, well-commented Python module implementing a thread-safe LRU cache "
           "with TTL expiry, a decorator interface, and unit tests using unittest.",
    "prose": "Explain to a small-business owner, in plain friendly prose, how to plan a week of "
             "staff schedules around a busy holiday weekend. Use several paragraphs.",
}
def one(prompt, out, i):
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}],
                       "max_tokens": 512, "min_tokens": 512, "ignore_eos": True, "temperature": 0, "stream": True,
                       "stream_options": {"include_usage": True},
                       "chat_template_kwargs": {"enable_thinking": False}}).encode()
    req = urllib.request.Request(base + "/chat/completions", body, {"Content-Type": "application/json"})
    toks = 0
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            for line in r:
                line = line.decode().strip()
                if line.startswith("data:") and line != "data: [DONE]":
                    d = json.loads(line[5:])
                    if d.get("usage"):
                        toks = d["usage"]["completion_tokens"]
        out[i] = (toks, time.time())
    except Exception as e:
        out[i] = (0, time.time()); print(f"  stream {i} failed: {str(e)[:120]}")
for name, p in PROMPTS.items():
    for n in levels:
        out = [None] * n
        th = [threading.Thread(target=one, args=(f"Request tag {name}-{n}-{i}-{time.time_ns()}.\n{p}", out, i)) for i in range(n)]
        t0 = time.time()
        for t in th: t.start()
        for t in th: t.join()
        wall = max(o[1] for o in out) - t0
        total = sum(o[0] for o in out); ok = sum(1 for o in out if o[0])
        print(f"CONC {model} {name} C{n}: {ok}/{n} streams ok, {total} tok in {wall:.1f} s = {total / wall:.1f} tok/s aggregate ({total / wall / n:.1f} per stream)")
