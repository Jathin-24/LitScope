import re
from rapidfuzz import fuzz
STOP={"the","a","an","and","or","of","to","for","in","on","with","based","system","systems"}
def toks(s): return {x for x in re.findall(r"[a-z0-9]+",(s or "").lower()) if len(x)>2 and x not in STOP}
def score(q,title,abstract=""):
    q=toks(q)
    if not q:return 0
    hit=len(q&toks(title))/len(q); body=len(q&toks(abstract))/len(q)
    fuzzy=fuzz.token_set_ratio(" ".join(q),title or "")/100
    return round(min(100,(.55*hit+.30*body+.15*fuzzy)*100),2)
