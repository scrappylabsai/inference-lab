import json, re, difflib, sys
key={i["id"]:i for i in json.load(open("key.json"))}
def norm(s): return re.sub(r"\s+"," ",s.replace("’","'").replace("–","-").replace("—","-")).strip().lower()
def score(it,ans):
    a=ans; c=it["check"]
    if c=="ocr":
        r=difflib.SequenceMatcher(None,norm(it["gt"]),norm(a)).ratio(); return round(10*r,1), f"sim={r:.3f}"
    if c=="nums":
        hit=[n for n in it["nums"] if n in a]; return (10 if len(hit)==len(it["nums"]) else 5*len(hit)/len(it["nums"])), f"nums hit {hit}"
    if c=="crop":
        ok=all(m in a for m in it["must"]) and not any(m in a for m in it["mustnot"]); cut=any(w in a.lower() for w in ["cut","truncat","partial","edge"])
        return (10 if ok and cut else 7 if ok else 2 if not any(m in a for m in it["mustnot"]) else 0), f"visible-letters={'ok' if ok else 'NO'} says-cut={cut}"
    if c=="kw":
        hit=[m for m in it["must"] if m.lower() in a.lower()]; return round(10*len(hit)/len(it["must"]),1), f"kw {len(hit)}/{len(it['must'])}"
    if c=="edges":
        found=[(x,y) for (x,y) in it["edges"] if re.search(rf"{x}\s*(->|→|to|—>)\s*{y}",a,re.I)]
        extra=len(re.findall(r"->|→",a))-len(found)
        return max(0,round(10*len(found)/len(it["edges"])-2*max(0,extra),1)), f"edges {len(found)}/3 extra={max(0,extra)}"
    if c=="defects":
        hit=[any(w.lower() in a.lower() for w in grp) for grp in it["must_any"]]; return round(10*sum(hit)/3,1), f"defects {sum(hit)}/3"
    if c=="notext":
        ok=re.search(r"no text|does not contain any text|no visible text|there is no text|doesn't contain text|contains no text",a,re.I); return (10 if ok else 0), "said no-text" if ok else "HALLUCINATED text"
    if c=="count":
        m=re.search(r"\b(\d+)\b",a); n=int(m.group(1)) if m else None; return (10 if n==it["n"] else 0), f"got {n} want {it['n']}"
    return None,"judge"
for lane in sys.argv[1:]:
    ans={x["id"]:x for x in json.load(open(f"answers-{lane}.json"))}
    tot=0; cnt=0
    print(f"=== {lane} ===")
    for i,it in key.items():
        s,why=score(it,ans[i]["answer"])
        if s is not None: tot+=s; cnt+=1
        print(f"{i:14s} {('%4.1f'%s) if s is not None else ' J  '} {ans[i]['secs']:5.1f}s  {why}")
    print(f"deterministic total: {tot:.1f}/{cnt*10}  items={cnt}")
