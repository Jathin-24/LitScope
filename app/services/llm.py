import httpx
from ..config import settings

async def expand(q):
    if not settings.llm_api_key or not settings.llm_model:
        return [q]
    body={"model":settings.llm_model,"messages":[{"role":"system","content":"Generate scholarly search query alternatives, one per line."},{"role":"user","content":q}],"temperature":0.1}
    async with httpx.AsyncClient(timeout=45) as c:
        r=await c.post(settings.llm_base_url.rstrip("/")+"/chat/completions",headers={"Authorization":"Bearer "+settings.llm_api_key},json=body)
        r.raise_for_status()
    return [q]+[x.strip("- • ") for x in r.json()["choices"][0]["message"]["content"].splitlines() if x.strip()][:5]

async def analyze(q,p):
    if not settings.llm_api_key or not settings.llm_model:
        return {"enabled":False,"message":"Configure LLM_API_KEY and LLM_MODEL to enable analysis."}
    prompt=("Query: "+q+"\nTitle: "+p["title"]+"\nAbstract: "+p.get("abstract","")+"\n"
             "Give relevance, problem, method, evidence/dataset, evaluation, limitations and possible research gap. Never invent missing facts.")
    body={"model":settings.llm_model,"messages":[{"role":"system","content":"Analyze research papers conservatively."},{"role":"user","content":prompt}],"temperature":0.1}
    async with httpx.AsyncClient(timeout=60) as c:
        r=await c.post(settings.llm_base_url.rstrip("/")+"/chat/completions",headers={"Authorization":"Bearer "+settings.llm_api_key},json=body)
        r.raise_for_status()
    return {"enabled":True,"analysis":r.json()["choices"][0]["message"]["content"]}
