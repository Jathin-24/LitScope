# Main Module

`app/main.py` is the API entry point. `/api/search` orchestrates OpenAlex, Crossref, optional Tavily and optional LLM expansion, then deduplicates and ranks results.

`services/openalex.py` and `services/crossref.py` normalize scholarly metadata. `services/tavily.py` is secondary web discovery. `services/ranking.py` uses transparent lexical/fuzzy scoring. `db.py` stores papers, searches, reviews and screening decisions.

Paper links are kept separately for PDF/free copy, publisher and DOI. The SLR workspace stores research questions, criteria, screening decisions, reasons and notes. CSV/BibTeX and PRISMA-style SVG exports are available.

LLM features are optional. Automated ranking/analysis must be verified by a researcher.
