import csv,io
from fastapi import FastAPI,HTTPException,Query
from fastapi.responses import Response,StreamingResponse
from fastapi.staticfiles import StaticFiles
from .config import settings
from .db import *
from .schemas import *
from .services import openalex,crossref,tavily,dedup,ranking
from .services.llm import expand,analyze
app=FastAPI(title=settings.app_name,version="1.0")
@app.on_event("startup")
def startup():init_db()
@app.get("/api/health")
def health():return {"ok":True}
async def do_search(req):
    qs=[req.query]
    if req.expand_query:
        try:qs=await expand(req.query)
        except Exception:pass
    raw=[]
    for q in qs[:4]:
        try:raw+=await openalex.search(q,req.limit,req.year_from,req.year_to)
        except Exception:pass
        try:raw+=await crossref.search(q,req.limit)
        except Exception:pass
    raw=dedup.dedup(raw);web=[]
    if req.use_tavily and settings.tavily_api_key:
        try:web=await tavily.search(req.query)
        except Exception:pass
    final=[]
    for p in raw:
        p["relevance"]=ranking.score(req.query,p["title"],p.get("abstract",""))
        if req.year_from and (p.get("year") or 0)<req.year_from:continue
        if req.year_to and (p.get("year") or 9999)>req.year_to:continue
        if req.open_access_only and p["oa_status"] not in ("OPEN_ACCESS","FREE_COPY"):continue
        if req.publisher and req.publisher.lower() not in p.get("publisher","").lower():continue
        if req.publication_type and req.publication_type.lower() not in p.get("publication_type","").lower():continue
        if p["relevance"]>=req.min_relevance:final.append(p)
    final.sort(key=lambda x:(x["relevance"],x.get("citation_count",0)),reverse=True)
    return {"query":req.query,"count":len(final[:req.limit]),"papers":[upsert(p) for p in final[:req.limit]],"web_results":web}
@app.get("/api/search")
async def search_get(q:str=Query(min_length=2),year_from:int|None=None,year_to:int|None=None,open_access_only:bool=False,publication_type:str|None=None,publisher:str|None=None,min_relevance:float=0,limit:int=40,use_tavily:bool=True):
    return await do_search(SearchRequest(query=q,year_from=year_from,year_to=year_to,open_access_only=open_access_only,publication_type=publication_type,publisher=publisher,min_relevance=min_relevance,limit=limit,use_tavily=use_tavily))
@app.post("/api/search")
async def search_post(x:SearchRequest):return await do_search(x)
@app.get("/api/papers/{pid}")
def get_p(pid:int):
    x=paper(pid)
    if not x:raise HTTPException(404,"Paper not found")
    return x
@app.post("/api/searches/save")
def save(x:SaveSearch):return {"id":save_search(x.query,x.filters,x.result_count)}
@app.post("/api/reviews")
def new_review(x:ReviewCreate):return {"id":create_review(x)}
@app.get("/api/reviews")
def all_reviews():return reviews()
@app.get("/api/reviews/{rid}")
def get_review(rid:int):
    x=review(rid)
    if not x:raise HTTPException(404,"Review not found")
    return x
@app.post("/api/reviews/{rid}/papers")
def attach(rid:int,x:AddPapers):add_papers(rid,x.paper_ids);return {"ok":True}
@app.post("/api/reviews/{rid}/screen")
def do_screen(rid:int,x:Screen):
    if x.decision not in ("INCLUDE","EXCLUDE","MAYBE","UNSCREENED"):raise HTTPException(400,"Invalid decision")
    screen(rid,x.paper_id,x.decision,x.reason,x.notes,x.quality_score);return {"ok":True}
@app.get("/api/reviews/{rid}/export.csv")
def csv_export(rid:int):
    d=review(rid)
    if not d:raise HTTPException(404)
    fields=["id","title","authors","year","publication","publisher","doi","paper_url","pdf_url","publisher_url","oa_status","publication_type","citation_count","relevance","decision","reason","notes","quality_score"]
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=fields);w.writeheader()
    for p in d["papers"]:w.writerow({f:p.get(f,"") for f in fields})
    return StreamingResponse(iter([s.getvalue()]),media_type="text/csv",headers={"Content-Disposition":f'attachment; filename="review-{rid}.csv"'})
@app.get("/api/reviews/{rid}/export.bib")
def bib_export(rid:int):
    d=review(rid)
    if not d:raise HTTPException(404)
    blocks=[]
    for i,p in enumerate(d["papers"],1):
        blocks.append("@article{paper%d,\n title={%s},\n author={%s},\n year={%s},\n journal={%s},\n publisher={%s},\n doi={%s},\n url={%s}\n}" % (i,p["title"],p.get("authors",""),p.get("year",""),p.get("publication",""),p.get("publisher",""),p.get("doi",""),p.get("paper_url","")))
    return Response("\n\n".join(blocks),media_type="application/x-bibtex",headers={"Content-Disposition":f'attachment; filename="review-{rid}.bib"'})
@app.get("/api/reviews/{rid}/prisma.svg")
def prisma(rid:int):
    d=review(rid)
    if not d:raise HTTPException(404)
    ps=d["papers"];n=len(ps);screened=sum(p["decision"]!="UNSCREENED" for p in ps);inc=sum(p["decision"]=="INCLUDE" for p in ps);exc=sum(p["decision"]=="EXCLUDE" for p in ps)
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="560"><style>text{{font-family:Arial}}.b{{fill:white;stroke:#222;stroke-width:2}}</style><text x="450" y="35" text-anchor="middle" font-size="24">LitScope PRISMA-style Flow</text><rect class="b" x="250" y="60" width="400" height="80"/><text x="450" y="105" text-anchor="middle">Records in review: {n}</text><rect class="b" x="250" y="190" width="400" height="80"/><text x="450" y="235" text-anchor="middle">Screened: {screened}</text><rect class="b" x="80" y="330" width="300" height="90"/><text x="230" y="380" text-anchor="middle">Excluded: {exc}</text><rect class="b" x="520" y="330" width="300" height="90"/><text x="670" y="380" text-anchor="middle">Included: {inc}</text></svg>'''
    return Response(svg,media_type="image/svg+xml")
@app.post("/api/papers/{pid}/analyze")
async def ai(pid:int,q:str=""):
    p=paper(pid)
    if not p:raise HTTPException(404,"Paper not found")
    return await analyze(q,p)
app.mount("/",StaticFiles(directory="app/static",html=True),name="static")
