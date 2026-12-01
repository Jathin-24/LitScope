from rapidfuzz import fuzz
def dedup(items):
    out=[];dois=set()
    for p in items:
        d=(p.get("doi") or "").lower().strip()
        if d:
            if d in dois:continue
            dois.add(d);out.append(p);continue
        dup=any(fuzz.ratio((p.get("title") or "").lower(),(o.get("title") or "").lower())>=94 and abs((p.get("year") or 0)-(o.get("year") or 0))<=1 for o in out)
        if not dup:out.append(p)
    return out
