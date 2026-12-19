import json, base64, sys, time, urllib.request, os
lane=sys.argv[1]; url=sys.argv[2]
items=json.load(open("key.json")); out=[]
for it in items:
    b64=base64.b64encode(open(it["img"],"rb").read()).decode()
    body={"chat_template_kwargs":{"enable_thinking":False},"model":os.environ.get("EYES_MODEL","m"),"temperature":0,"max_tokens":1500,"messages":[{"role":"user","content":[{"type":"text","text":it["q"]},{"type":"image_url","image_url":{"url":"data:image/png;base64,"+b64}}]}]}
    t=time.time()
    try:
        r=urllib.request.urlopen(urllib.request.Request(url,data=json.dumps(body).encode(),headers={"Content-Type":"application/json"}),timeout=600)
        d=json.load(r); m=d["choices"][0]["message"]; ans=m.get("content") or ""; tk=(d.get("timings") or {})
    except Exception as e: ans=f"ERROR: {e}"; tk={}
    dt=time.time()-t
    out.append(dict(id=it["id"],answer=ans,secs=round(dt,1),n=int(tk.get("predicted_n",0)),gen=round(tk.get("predicted_per_second",0),1)))
    print(f"{it['id']:14s} {dt:5.1f}s n={int(tk.get('predicted_n',0)):4d}  {ans[:110]!r}")
json.dump(out,open(f"answers-{lane}.json","w"),indent=1)
