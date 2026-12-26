# J.A.R.V.I.S. Assistant

A Windows-focused local AI assistant with a futuristic Tkinter HUD, Ollama chat, persistent SQLite memory, Whisper voice input, and Piper voice output.

## Features

- Local chat through Ollama
- Persistent conversation and memory data
- Whisper-based microphone transcription
- Piper text-to-speech output
- Tkinter command HUD
- Windows CPU, RAM, and battery telemetry
- Explicit permission before supported computer actions

## Requirements

- Windows 10 or 11
- Python 3.10+
- Ollama
- A downloaded Ollama chat model
- Piper voice model files

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
ollama pull qwen3.5:4b
```

Place the Piper voice model in:

```text
voices/en_US-lessac-medium.onnx
```

Start the terminal assistant:

```powershell
python main.py
```

Start the HUD:

```powershell
python hud.py
```

## Commands

- `remember <fact>` or `/remember <fact>` saves a memory
- `what do you remember` shows saved memories
- `forget <text>` or `/forget <id>` deletes matching memories
- `/clear` clears terminal conversation history
- `/mute` and `/unmute` control terminal voice output

## Privacy and Safety

Conversation and memory records are stored locally in SQLite. Passwords, PINs, API keys, tokens, and private credentials should not be saved. Computer actions in the HUD require explicit authorization.
