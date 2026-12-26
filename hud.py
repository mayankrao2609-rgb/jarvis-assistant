import threading
import tkinter as tk
from queue import Empty, Queue

import requests

import jarvis_memory


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3.5:4b"

BG = "#020914"
PANEL = "#061626"
CYAN = "#00E5FF"
WHITE = "#DDFBFF"
GREEN = "#00FF9C"
YELLOW = "#FFD166"
RED = "#FF5263"

response_queue = Queue()
busy = False


def ask_ollama(message):
    system_prompt = (
        "You are J.A.R.V.I.S., a private local AI assistant. "
        "Be calm, concise, helpful, and honest. "
        "Never claim to perform an action unless it was performed."
        "\n\nSaved memories:\n"
        + (jarvis_memory.get_context() or "None")
    )

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message},
                ],
                "stream": False,
            },
            timeout=300,
        )
        response.raise_for_status()
        return response.json()["message"]["content"].strip()
    except requests.RequestException as error:
        return f"I could not connect to Ollama: {error}"


def add_message(chat, sender, message):
    chat.configure(state="normal")
    chat.insert("end", f"{sender}: ", "sender")
    chat.insert("end", message + "\n\n")
    chat.see("end")
    chat.configure(state="disabled")


def send_message(entry, chat, status):
    global busy

    if busy:
        return

    message = entry.get().strip()
    if not message:
        return

    entry.delete(0, "end")
    add_message(chat, "YOU", message)

    lower = message.lower()
    if lower.startswith("remember "):
        add_message(chat, "J.A.R.V.I.S.", jarvis_memory.remember(message[9:].strip()))
        return
    if lower in {"memories", "show memories", "what do you remember"}:
        add_message(chat, "J.A.R.V.I.S.", jarvis_memory.recall())
        return
    if lower.startswith("forget "):
        add_message(chat, "J.A.R.V.I.S.", jarvis_memory.forget_matching(message[7:].strip()))
        return

    busy = True
    status.configure(text="AI CORE PROCESSING...", fg=YELLOW)
    threading.Thread(target=lambda: response_queue.put(ask_ollama(message)), daemon=True).start()


def process_queue(root, chat, status):
    global busy
    try:
        answer = response_queue.get_nowait()
        add_message(chat, "J.A.R.V.I.S.", answer)
        busy = False
        status.configure(text="ALL SYSTEMS NORMAL", fg=GREEN)
    except Empty:
        pass
    root.after(100, lambda: process_queue(root, chat, status))


def startup():
    root = tk.Tk()
    root.title("J.A.R.V.I.S. - Local HUD")
    root.geometry("900x600")
    root.configure(bg=BG)

    title = tk.Label(
        root,
        text="J.A.R.V.I.S.",
        bg=BG,
        fg=CYAN,
        font=("Consolas", 24, "bold"),
    )
    title.pack(pady=18)

    chat = tk.Text(
        root,
        bg=PANEL,
        fg=WHITE,
        insertbackground=CYAN,
        font=("Consolas", 11),
        wrap="word",
        relief="flat",
        padx=16,
        pady=16,
    )
    chat.pack(fill="both", expand=True, padx=24, pady=(0, 12))
    chat.configure(state="disabled")
    chat.tag_config("sender", foreground=CYAN, font=("Consolas", 11, "bold"))

    entry = tk.Entry(
        root,
        bg=PANEL,
        fg=WHITE,
        insertbackground=CYAN,
        font=("Consolas", 12),
        relief="flat",
    )
    entry.pack(fill="x", padx=24, pady=(0, 10), ipady=10)

    status = tk.Label(
        root,
        text="ALL SYSTEMS NORMAL",
        bg=BG,
        fg=GREEN,
        font=("Consolas", 9, "bold"),
    )
    status.pack(pady=(0, 12))

    entry.bind(
        "<Return>",
        lambda event: send_message(entry, chat, status),
    )

    add_message(chat, "J.A.R.V.I.S.", "Good day. J.A.R.V.I.S. is online.")
    process_queue(root, chat, status)
    root.mainloop()


if __name__ == "__main__":
    startup()
