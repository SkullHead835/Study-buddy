# AI Study Companion

This project provides a simple frontend (`index.html`) and a FastAPI backend (`main.py`) that uses OpenAI to generate study flashcards and mock test questions from pasted study material.

Important: Do NOT hardcode your OpenAI API key into source files or commit it. Use environment variables or a `.env` file.

Quickstart (Windows PowerShell):

1. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

2. Create a `.env` file (or set env vars) — you can copy the example:

```powershell
copy .env.example .env
# then edit .env and set OPENAI_API_KEY
```

3. Run the application (single server serves both frontend and API)

```powershell
$Env:OPENAI_API_KEY = "your_real_key_here"  # or set in .env
uvicorn main:app --reload
# Open http://127.0.0.1:8000/
```

Notes:
- If no `OPENAI_API_KEY` is provided, the backend will run in a safe mock mode and return simple example flashcards/tests so you can develop without incurring API usage.
- To use the real OpenAI API, set `OPENAI_API_KEY` and optionally `OPENAI_MODEL` in your environment or `.env`.

If you want, I can:
- Add a small npm-based static server so the frontend and backend run together, or
- Integrate a single command to run both backend and static server concurrently.
