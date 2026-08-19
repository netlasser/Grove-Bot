# GrokBot

A Grok-style AI chatbot for your terminal, powered by a **free local model** via [Ollama](https://ollama.com). No API keys needed. Zero dependencies — pure Python stdlib.

## Setup

```bash
# 1. Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# 2. Pull a model (~2 GB)
ollama pull llama3.2:3b
```

## Usage

Interactive chat:

```bash
./grokbot.py
```

One-shot question:

```bash
./grokbot.py "explain quicksort in one sentence"
```

Options: `-m/--model` to pick another Ollama model, `-s/--system` for a custom system prompt. Env vars: `OLLAMA_URL`, `GROKBOT_MODEL`.

## In-chat commands

| Command | Description |
|---|---|
| `/help` | show help |
| `/new` | reset conversation |
| `/system <text>` | change system prompt |
| `/model <name>` | switch model |
| `/save <file>` / `/load <file>` | persist conversations |
| `/exit` | quit |
