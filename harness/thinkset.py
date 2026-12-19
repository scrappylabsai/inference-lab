#!/usr/bin/env python3
"""Thinking-ON reasoning set for the Looped-Qwen3.8-27B A/B (2026-12-03). 16 problems with brute-force-verified keys.
medium effort, official sampling t1.0/p0.95/k20, one fixed seed per item, max_tokens 12000, 4 concurrent.
Reports correct / empty (cap hit inside <think>) / mean completion tokens. Usage: thinkset.py BASE MODEL LABEL"""
import json, re, statistics, sys, time, urllib.request, concurrent.futures as cf
base, model, label = sys.argv[1].rstrip("/"), sys.argv[2], sys.argv[3]
EFFORT = sys.argv[4] if len(sys.argv) > 4 else "medium"
P = [
 ("How many positive integers n <= 1000 are divisible by 3 or 5 but not by 15?", "401"),
 ("What is the remainder when 7^2026 is divided by 100?", "49"),
 ("A bag has 5 red, 4 blue and 3 green marbles. Three are drawn without replacement. The probability that all three have different colors is p/q in lowest terms. What is p+q?", "14"),
 ("What is the sum of all positive divisors of 360?", "1170"),
 ("In how many ways can the letters of MISSISSIPPI be arranged so that no two S's are adjacent?", "7350"),
 ("What is the smallest positive integer n such that n! ends in exactly 24 zeros?", "100"),
 ("Five runners A, B, C, D, E finish a race with no ties. A finished before B but after C. D finished after B. E finished between C and A. Who finished third? Answer with the single letter.", "A"),
 ("A clock shows 3:15. What is the smaller angle between the hour and minute hands, in degrees?", "7.5"),
 ("What does this Python print?\nprint(sum(i*i for i in range(1, 21) if i % 3 != 0))", "2051"),
 ("What does this Python print?\ndef f(n): return n if n < 2 else f(n-1) + f(n-2)\nprint(f(20))", "6765"),
 ("What does this Python print? Give the two numbers separated by a space.\nx = [1,2,3]\ny = x\ny += [4]\nz = x + [5]\nx.append(6)\nprint(len(y), len(z))", "5 5"),
 ("How many integers between 1 and 10000 inclusive have digit sum equal to 9?", "220"),
 ("How many ordered pairs (a, b) of positive integers satisfy a*b = 2^5 * 3^4 * 5^2 and gcd(a, b) = 1?", "8"),
 ("A fair coin is flipped 10 times. The probability of never getting two heads in a row is m/1024. What is m?", "144"),
 ("What is the sum of the decimal digits of 2^100?", "115"),
 ("How many solutions in nonnegative integers does x + y + z = 20 have with x <= 5?", "111"),
]
SUFFIX = "\n\nEnd your reply with a final line of the form: ANSWER: <value>"
def norm(s): return re.sub(r"[\s,°$*`.]+$", "", s.strip().replace("degrees", "").strip()).replace(",", "").strip().upper()
def one(i):
    q, key = P[i]
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": q + SUFFIX}], "max_tokens": 12000,
                       "temperature": 1.0, "top_p": 0.95, "top_k": 20, "seed": 4200 + i,
                       "chat_template_kwargs": {"reasoning_effort": EFFORT}}).encode()
    t0 = time.time()
    r = json.load(urllib.request.urlopen(urllib.request.Request(base + "/chat/completions", body,
                  {"Content-Type": "application/json"}), timeout=3600))
    m = r["choices"][0]["message"]; c = (m.get("content") or "").strip()
    got = re.findall(r"ANSWER:\s*(.+)", c)
    ans = norm(got[-1]) if got else ""
    return {"i": i + 1, "ok": ans == norm(key), "empty": not c, "ans": ans[:20], "key": key,
            "tokens": r["usage"]["completion_tokens"], "finish": r["choices"][0]["finish_reason"], "secs": round(time.time() - t0, 1)}
t0 = time.time()
with cf.ThreadPoolExecutor(4) as ex:
    res = list(ex.map(one, range(len(P))))
for x in res: print(json.dumps(x))
toks = [x["tokens"] for x in res]
print(f"THINKSET {label} effort={EFFORT}: correct {sum(x['ok'] for x in res)}/{len(res)} | empty {sum(x['empty'] for x in res)} | "
      f"tokens mean {statistics.mean(toks):.0f} median {statistics.median(toks):.0f} total {sum(toks)} | wall {time.time()-t0:.0f}s")
