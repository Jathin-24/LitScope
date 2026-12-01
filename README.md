# LitScope

Free-first Literature Discovery & Systematic Literature Review Assistant.

## Features
OpenAlex + Crossref search; optional Tavily; optional LLM; paper title/authors/publication/publisher/year/DOI; direct DOI/publisher/PDF/free-copy links; access classification; filters; relevance ranking; deduplication; SQLite; SLR workspace; screening; CSV/BibTeX; PRISMA-style SVG; Windows docs and publishing guidance.

## Run
```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python -m app
```
Open http://127.0.0.1:8000

Tavily and LLM keys are optional. No Node.js is required.

See `docs/MAIN_MODULE.md`, `docs/SLR_METHOD.md`, `docs/INSTALL_WINDOWS.md` and `docs/PUBLISHING.md`.
