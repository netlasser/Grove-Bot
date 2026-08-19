---
name: testing-grokbot-cli
description: How to run and end-to-end test the GrokBot terminal CLI (grokbot.py) against a local Ollama server, including GUI-terminal recording setup.
---

# Testing GrokBot CLI

## Prerequisites
- Python 3 only, zero pip dependencies.
- Ollama must be running locally: `systemctl is-active ollama` and `curl -s http://localhost:11434/api/tags` should list `llama3.2:3b`. If missing: `ollama pull llama3.2:3b`.
- CPU-only boxes are slow: allow 10–60s per model reply. Prefer prompts that force short answers ("Answer in one word").

## Running
- One-shot: `python3 grokbot.py "your prompt"` (exits after one streamed reply).
- REPL: `python3 grokbot.py`; slash commands `/help /new /system <text> /model [name] /save <file> /load <file> /exit /quit`.
- Overrides: `-m/--model`, `-s/--system`, env `OLLAMA_URL`, `GROKBOT_MODEL`.

## Recording a terminal-app test on this box
- No xterm/gnome-terminal; use **Konsole**: `DISPLAY=:0 nohup konsole --nofork -e bash &`, then
  `DISPLAY=:0 wmctrl -r Konsole -b add,maximized_vert,maximized_horz` and `wmctrl -a Konsole`.
- Konsole zoom shortcuts (`ctrl+shift+plus`) are not reliably received via xdotool typing; the default font is still legible in 1024x768 screenshots. `konsoleprofile Font=Monospace,15` may have no visible effect.
- Drive the REPL by `type`-ing lines with a trailing `\n` and waiting for the model. Remember `clear` is NOT a slash command — typing it inside the REPL sends it to the model.

## Assertions that actually distinguish working vs broken
- Context retention: say "My name is X", then "What is my name?" — reply must contain X.
- `/new` must make the bot forget X; `/save` then `/new` then `/load` must make it recall X again (proves loaded history is really sent, not just parsed).
- Verify saved JSON with `python3 -c "import json;d=json.load(open(f));print([m['role'] for m in d])"` → `['system','user','assistant',...]`.
- Dead server: `OLLAMA_URL=http://localhost:59999 python3 grokbot.py hi; echo $?` → friendly message + exit 1.

## Known issues to re-check
- `/save <unwritable path>` (e.g. `/root/nope.json`) has no try/except around `open()` → uncaught PermissionError traceback that kills the REPL and loses the conversation. If this is fixed, expect a "Could not save: ..." message instead.
- One-shot mode exits 0 even when the request fails (e.g. bad `-m` model → "HTTP Error 404"). Scripts cannot detect failure by exit code.

## Devin Secrets Needed
- None (fully local, no API keys).
