import httpx
from ..config import settings
async def search(q):
    if not settings.tavily_api_key:return []
    body={"api_key":settings.tavily_api_key,"query":q+" research paper DOI PDF","search_depth":"advanced","max_results":10}
    async with httpx.AsyncClient(timeout=30) as c:
        r=await c.post("https://api.tavily.com/search",json=body);r.raise_for_status();return r.json().get("results",[])
