import os
import json
from pathlib import Path
from dotenv import load_dotenv

from app.schemas.resume import ResumeExtraction

# Load .env from the app folder explicitly
APP_DIR = Path(__file__).resolve().parents[1]   # .../app
ENV_PATH = APP_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH)


def extract_resume_structured(text: str) -> dict:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is missing. Add it to app/.env")

    try:
        from openai import OpenAI
    except ImportError as e:
        raise RuntimeError(f"Import error while loading OpenAI: {e}")

    client = OpenAI(api_key=api_key)

    prompt = f"""
You are an information extraction system.

Extract resume information from the text below and return ONLY valid JSON
with this exact schema:

{{
  "name": string|null,
  "email": string|null,
  "phone": string|null,
  "location": string|null,
  "skills": string[],
  "education": string[],
  "experience": string[]
}}

Rules:
- Return JSON only (no markdown, no explanation).
- If a field is missing, use null (or [] for arrays).

Resume text:
{text[:12000]}
""".strip()

    try:
        response = client.responses.create(
            model="gpt-5.2",
            input=prompt,
        )
        output_text = response.output_text.strip()
        data = json.loads(output_text)

        validated = ResumeExtraction(**data)
        return validated.model_dump()

    except json.JSONDecodeError as e:
        raise RuntimeError(f"AI returned invalid JSON: {e}")
    except Exception as e:
        raise RuntimeError(f"AI extraction failed: {e}")