import httpx
from ..config import settings
async def search(q,rows=50):
    params={"query.bibliographic":q,"rows":min(rows,100)}
    if settings.contact_email:params["mailto"]=settings.contact_email
    async with httpx.AsyncClient(timeout=25) as c:
        r=await c.get("https://api.crossref.org/works",params=params);r.raise_for_status();data=r.json()
    out=[]
    for x in data.get("message",{}).get("items",[]):
        title=(x.get("title") or [""])[0];doi=x.get("DOI","");d=x.get("published-print") or x.get("published-online") or {}
        year=(d.get("date-parts") or [[None]])[0][0];url=f"https://doi.org/{doi}" if doi else x.get("URL","")
        out.append({"source_id":"crossref:"+(doi or title),"title":title,"abstract":x.get("abstract",""),
          "authors":", ".join(f"{a.get('given','')} {a.get('family','')}".strip() for a in x.get("author",[])),
          "year":year,"publication":(x.get("container-title") or [""])[0],"publisher":x.get("publisher",""),
          "doi":doi,"paper_url":url,"pdf_url":"","publisher_url":url,"oa_status":"UNKNOWN",
          "publication_type":x.get("type",""),"citation_count":x.get("is-referenced-by-count",0) or 0,"source":"Crossref"})
    return out
