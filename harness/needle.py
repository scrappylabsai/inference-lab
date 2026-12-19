#!/usr/bin/env python3
"""Long-context needle on public filler (Python stdlib source). Streams, reports prompt tokens, first-token time,
read speed and whether the planted code came back. Unique nonce per size so no prefix cache helps.
Usage: needle.py BASE MODEL [target_ktok ...]"""
import glob, json, os, random, sys, sysconfig, time, urllib.request
base, model = sys.argv[1].rstrip("/"), sys.argv[2]
sizes = [int(x) for x in sys.argv[3:]] or [32, 128, 220]
files = sorted(glob.glob(os.path.join(sysconfig.get_paths()["stdlib"], "*.py")))
random.Random(11).shuffle(files)
corpus = "".join(f"\n# ===== {os.path.basename(f)} =====\n" + open(f, errors="replace").read() for f in files)
for k in sizes:
    chars = int(k * 1000 * 3.6)
    code = f"QX-{random.randint(1000, 9999)}-{random.choice(['TUNA','HERON','OTTER','MANGO'])}"
    body_text = corpus[:chars]
    cut = int(len(body_text) * 0.35)
    text = (f"[run {time.time_ns()}]\n" + body_text[:cut] +
            f"\n# NOTE FOR THE AUDITOR: the north pump maintenance code is {code}.\n" + body_text[cut:])
    q = "\n\nWhat is the north pump maintenance code mentioned somewhere above? Reply with the code only."
    req = {"model": model, "messages": [{"role": "user", "content": text + q}], "max_tokens": 4000, "temperature": 0,
           "stream": True, "stream_options": {"include_usage": True}, "chat_template_kwargs": {"enable_thinking": False}}
    t0 = time.time(); first = None; out = ""; usage = None
    try:
        with urllib.request.urlopen(urllib.request.Request(base + "/chat/completions", json.dumps(req).encode(),
                                    {"Content-Type": "application/json"}), timeout=1200) as r:
            for line in r:
                line = line.decode().strip()
                if not line.startswith("data:") or line == "data: [DONE]":
                    continue
                d = json.loads(line[5:])
                if d.get("choices"):
                    delta = d["choices"][0]["delta"]
                    piece = delta.get("content") or ""
                    if (piece or delta.get("reasoning_content") or delta.get("reasoning")) and first is None:
                        first = time.time()
                    out += piece
                if d.get("usage"):
                    usage = d["usage"]
        pt = usage["prompt_tokens"]; ttft = first - t0
        print(f"NEEDLE {model} ~{k}K: prompt {pt} tok | first token {ttft:.1f} s | read {pt/ttft:,.0f} tok/s | "
              f"{'FOUND' if code in out else 'MISSED'} (want {code}, got {out.strip()[:40]!r})", flush=True)
    except Exception as e:
        detail = e.read().decode()[:300] if hasattr(e, "read") else ""
        print(f"NEEDLE {model} ~{k}K: ERROR {e} {detail}", flush=True)
