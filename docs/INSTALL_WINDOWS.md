# Windows Installation

Requirements: Windows 10/11, Python 3.11+, internet.

```powershell
py --version
cd path\to\LitScope
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python -m app
```

Open http://127.0.0.1:8000

API docs: http://127.0.0.1:8000/docs

Tests: `pytest -q`

No Node.js is required. If PowerShell blocks activation:

`Set-ExecutionPolicy -Scope Process Bypass`

If port 8000 is busy:

`python -m uvicorn app.main:app --host 127.0.0.1 --port 8001`
