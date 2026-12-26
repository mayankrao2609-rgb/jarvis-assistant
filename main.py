import requests
import sqlite3
from datetime import datetime

import jarvis_memory


OLLAMA_URL = "http://localhost:11434/api"
MODEL = "qwen3.5:4b"
DB_FILE = "jarvis_memory.db"

SYSTEM_PROMPT = """
You are J.A.R.V.I.S., a private local AI assistant.
Reply in the user's language. Be calm, concise, helpful, and honest.
Never claim an action happened unless the application performed it.
Never request passwords or private credentials.
""".strip()


def initialize_database():
    with sqlite3.connect(DB_FILE) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def ask_ollama(message, history):
    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    SYSTEM_PROMPT
                    + "\n\nSaved memories:\n"
                    + (jarvis_memory.get_context() or "None")
                ),
            },
            *history,
            {"role": "user", "content": message},
        ],
        "stream": False,
    }

    response = requests.post(
        f"{OLLAMA_URL}/chat",
        json=payload,
        timeout=300,
    )
    response.raise_for_status()
    return response.json()["message"]["content"].strip()


def main():
    initialize_database()
    history = []

    print("J.A.R.V.I.S. local assistant")
    print("Commands: remember <fact>, memories, forget <text>, clear, exit")

    while True:
        message = input("\nYOU: ").strip()
        if not message:
            continue

        lower = message.lower()

        if lower in {"exit", "quit", "/exit"}:
            print("J.A.R.V.I.S.: Goodbye.")
            break
        if lower in {"memories", "/memories", "show memories"}:
            print("J.A.R.V.I.S.: " + jarvis_memory.recall())
            continue
        if lower == "clear" or lower == "/clear":
            history.clear()
            print("J.A.R.V.I.S.: Conversation history cleared.")
            continue
        if lower.startswith("remember ") or lower.startswith("/remember "):
            fact = message.split(" ", 1)[1].strip()
            print("J.A.R.V.I.S.: " + jarvis_memory.remember(fact))
            continue
        if lower.startswith("forget "):
            query = message.split(" ", 1)[1].strip()
            print("J.A.R.V.I.S.: " + jarvis_memory.forget_matching(query))
            continue

        try:
            answer = ask_ollama(message, history)
            print("J.A.R.V.I.S.: " + answer)
            history.extend(
                [
                    {"role": "user", "content": message},
                    {"role": "assistant", "content": answer},
                ]
            )
            history = history[-24:]
        except requests.RequestException as error:
            print("J.A.R.V.I.S.: " + f"I could not connect to Ollama: {error}")


if __name__ == "__main__":
    main()
