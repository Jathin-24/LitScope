import sqlite3,json
from pathlib import Path
from .config import settings
def conn():
    p=Path(settings.database_path); p.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(p); c.row_factory=sqlite3.Row; return c
def init_db():
    c=conn()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS papers(
      id INTEGER PRIMARY KEY AUTOINCREMENT,source_id TEXT UNIQUE,title TEXT NOT NULL,
      abstract TEXT,authors TEXT,year INTEGER,publication TEXT,publisher TEXT,doi TEXT,
      paper_url TEXT,pdf_url TEXT,publisher_url TEXT,oa_status TEXT,publication_type TEXT,
      citation_count INTEGER DEFAULT 0,source TEXT,relevance REAL DEFAULT 0,
      created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS searches(
      id INTEGER PRIMARY KEY AUTOINCREMENT,query TEXT,filters_json TEXT,result_count INTEGER,
      created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS reviews(
      id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,research_question TEXT,
      inclusion_criteria TEXT,exclusion_criteria TEXT,protocol_notes TEXT,
      created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS review_papers(
      review_id INTEGER,paper_id INTEGER,decision TEXT DEFAULT 'UNSCREENED',
      reason TEXT,notes TEXT,quality_score REAL,created_at TEXT DEFAULT CURRENT_TIMESTAMP,
      PRIMARY KEY(review_id,paper_id));
    """);c.commit();c.close()
def upsert(p):
    c=conn(); keys=["source_id","title","abstract","authors","year","publication","publisher","doi",
    "paper_url","pdf_url","publisher_url","oa_status","publication_type","citation_count","source","relevance"]
    c.execute("""INSERT INTO papers(source_id,title,abstract,authors,year,publication,publisher,doi,
      paper_url,pdf_url,publisher_url,oa_status,publication_type,citation_count,source,relevance)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
      ON CONFLICT(source_id) DO UPDATE SET title=excluded.title,abstract=excluded.abstract,
      authors=excluded.authors,year=excluded.year,publication=excluded.publication,
      publisher=excluded.publisher,doi=excluded.doi,paper_url=excluded.paper_url,
      pdf_url=excluded.pdf_url,publisher_url=excluded.publisher_url,oa_status=excluded.oa_status,
      publication_type=excluded.publication_type,citation_count=excluded.citation_count,
      relevance=excluded.relevance""",tuple(p.get(k,"") for k in keys))
    c.commit();r=c.execute("SELECT * FROM papers WHERE source_id=?",(p["source_id"],)).fetchone();c.close()
    return dict(r)
def paper(pid):
    c=conn();r=c.execute("SELECT * FROM papers WHERE id=?",(pid,)).fetchone();c.close()
    return dict(r) if r else None
def save_search(q,f,n):
    c=conn();cur=c.execute("INSERT INTO searches(query,filters_json,result_count) VALUES(?,?,?)",(q,json.dumps(f),n))
    c.commit();i=cur.lastrowid;c.close();return i
def create_review(x):
    c=conn();cur=c.execute("INSERT INTO reviews(title,research_question,inclusion_criteria,exclusion_criteria,protocol_notes) VALUES(?,?,?,?,?)",
    (x.title,x.research_question,x.inclusion_criteria,x.exclusion_criteria,x.protocol_notes));c.commit();i=cur.lastrowid;c.close();return i
def reviews():
    c=conn();r=c.execute("SELECT * FROM reviews ORDER BY id DESC").fetchall();c.close();return [dict(x) for x in r]
def review(rid):
    c=conn();r=c.execute("SELECT * FROM reviews WHERE id=?",(rid,)).fetchone()
    ps=c.execute("SELECT p.*,rp.decision,rp.reason,rp.notes,rp.quality_score FROM review_papers rp JOIN papers p ON p.id=rp.paper_id WHERE rp.review_id=?",(rid,)).fetchall()
    c.close();return {"review":dict(r),"papers":[dict(x) for x in ps]} if r else None
def add_papers(rid,pids):
    c=conn()
    for pid in pids:c.execute("INSERT OR IGNORE INTO review_papers(review_id,paper_id) VALUES(?,?)",(rid,pid))
    c.commit();c.close()
def screen(rid,pid,decision,reason="",notes="",quality=None):
    c=conn();c.execute("UPDATE review_papers SET decision=?,reason=?,notes=?,quality_score=? WHERE review_id=? AND paper_id=?",(decision,reason,notes,quality,rid,pid));c.commit();c.close()
