# ASTU CodeMentor AI — FastAPI starter

This adds a FastAPI layer around the existing working RAG modules. It does not rebuild ChromaDB or duplicate the generator.

## 1. Copy into your existing project

Copy `backend/` and `api_client.py` into:
`C:\ASTU_CM\astu_codementor_ai`

Your existing `src/`, `.env`, `storage/`, and `app.py` must remain in place.

## 2. Install dependencies

```powershell
python -m pip install fastapi "uvicorn[standard]" requests python-dotenv
```

## 3. Start the API

Run from the project root, with `.venv` activated:

```powershell
python -m uvicorn backend.main:app --reload
```

Open:
- API status: http://127.0.0.1:8000/health
- Interactive API documentation: http://127.0.0.1:8000/docs

## 4. Test Learning endpoint

```powershell
$body = @{
  question = "Explain binary search step by step"
  subject = "dsa"
  top_k = 5
} | ConvertTo-Json

Invoke-RestMethod -Uri http://127.0.0.1:8000/api/learning/ask -Method Post -ContentType "application/json" -Body $body
```

## 5. Frontend connection

`api_client.py` provides request functions for Streamlit. Set the API URL before launching Streamlit:

```powershell
$env:ASTU_API_URL = "http://127.0.0.1:8000"
```

Then import `ask_learning`, `generate_exam_api`, and `grade_exam_api` in `app.py` and replace the direct `learn`, `generate_exam`, and `grade_exam` calls. Do this after verifying the API endpoints first.

## Important

- Keep `.env` private; never commit API keys.
- Keep `storage/chroma/` and the existing indexed collections.
- Do not run ingestion again just to add FastAPI.
- Local API test is not deployment. For deployment, the backend host must have the source code, dependencies, model cache or internet access, ChromaDB persistence, and environment variables.
