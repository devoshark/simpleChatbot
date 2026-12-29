from google import genai
from google.genai import types

from config import GEMINI_API_KEY, GEMINI_MODEL


def ask(system, prompt):
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY est absente du fichier .env.")
    client = genai.Client(api_key=GEMINI_API_KEY)
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system, temperature=0.2
        ),
    )
    return (response.text or "").strip()
