import httpx
async def search(q,rows=50,year_from=None,year_to=None):
    params={"search":q,"per-page":min(rows,100)}
    if year_from or year_to:params["filter"]=f"from_publication_date:{year_from or 1900}-01-01,to_publication_date:{year_to or 2100}-12-31"
    async with httpx.AsyncClient(timeout=25) as c:
        r=await c.get("https://api.openalex.org/works",params=params);r.raise_for_status();data=r.json()
    out=[]
    for x in data.get("results",[]):
        locs=x.get("locations") or [];best=next((z for z in locs if z.get("is_oa") and z.get("pdf_url")),None) or (locs[0] if locs else {})
        inv=x.get("abstract_inverted_index") or {};a=[]
        for w,pos in inv.items():
            for i in pos:a.append((i,w))
        src=(x.get("primary_location") or {}).get("source") or {};doi=(x.get("doi") or "").replace("https://doi.org/","")
        out.append({"source_id":"openalex:"+str(x.get("id","")).split("/")[-1],"title":x.get("display_name") or "",
          "abstract":" ".join(w for _,w in sorted(a)),"authors":", ".join(a.get("author",{}).get("display_name","") for a in x.get("authorships",[])),
          "year":x.get("publication_year"),"publication":src.get("display_name",""),"publisher":src.get("host_organization_name",""),
          "doi":doi,"paper_url":x.get("id",""),"pdf_url":best.get("pdf_url",""),"publisher_url":best.get("landing_page_url",""),
          "oa_status":"OPEN_ACCESS" if x.get("open_access",{}).get("is_oa") else ("FREE_COPY" if best.get("pdf_url") else "PUBLISHER_ONLY"),
          "publication_type":x.get("type",""),"citation_count":x.get("cited_by_count",0),"source":"OpenAlex"})
    return out
