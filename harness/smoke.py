import os, base64, json, sys, urllib.request
base, model = sys.argv[1], sys.argv[2]
def call(body):
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request(base + "/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=240))
        m = r["choices"][0]["message"]
        return {"content": (m.get("content") or "")[:200], "tool_calls": [(t["function"]["name"], t["function"]["arguments"]) for t in (m.get("tool_calls") or [])], "finish": r["choices"][0]["finish_reason"], "usage": r["usage"]["completion_tokens"]}
    except Exception as e:
        return {"error": str(e), "detail": e.read().decode()[:300] if hasattr(e, "read") else ""}
tools = [{"type": "function", "function": {"name": "get_weather", "description": "Current weather for a city", "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}}]
print("TOOL ", call({"model": model, "messages": [{"role": "user", "content": "What's the weather in Asheville right now?"}], "tools": tools, "max_tokens": 600, "temperature": 0}))
img = base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "eyes", "ocr-table.png"), "rb").read()).decode()
print("IMAGE", call({"model": model, "messages": [{"role": "user", "content": [{"type": "text", "text": "What is free_gb for lynx? Number only."}, {"type": "image_url", "image_url": {"url": "data:image/png;base64," + img}}]}], "max_tokens": 600, "temperature": 0, "chat_template_kwargs": {"enable_thinking": False}}))
