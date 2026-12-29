import ollama

from config import OLLAMA_CHAT_MODEL, OLLAMA_HOST


def ask(system, prompt):
    response = ollama.Client(host=OLLAMA_HOST).chat(
        model=OLLAMA_CHAT_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        options={"temperature": 0.2},
    )
    return response["message"]["content"].strip()
