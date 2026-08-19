#!/usr/bin/env python3
"""grokbot — a Grok-style AI chatbot for your terminal, powered by a free local model via Ollama."""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
DEFAULT_MODEL = os.environ.get("GROKBOT_MODEL", "llama3.2:3b")
DEFAULT_SYSTEM = (
    "You are GrokBot, a witty, direct, and slightly irreverent AI assistant "
    "running locally in the user's terminal. Be helpful, concise, and add a "
    "touch of humor when appropriate."
)

BOLD = "\033[1m"
CYAN = "\033[36m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
DIM = "\033[2m"
RESET = "\033[0m"

HELP = f"""{BOLD}Commands:{RESET}
  /help            show this help
  /new             start a new conversation
  /system <text>   set a new system prompt (resets conversation)
  /model <name>    switch model (e.g. /model llama3.2:3b)
  /save <file>     save conversation to a JSON file
  /load <file>     load conversation from a JSON file
  /exit or /quit   leave
"""


def stream_chat(model, messages):
    """Send messages to Ollama and yield streamed response chunks."""
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat",
        data=json.dumps({"model": model, "messages": messages, "stream": True}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as resp:
        for line in resp:
            if not line.strip():
                continue
            chunk = json.loads(line)
            if "error" in chunk:
                raise RuntimeError(chunk["error"])
            content = chunk.get("message", {}).get("content", "")
            if content:
                yield content
            if chunk.get("done"):
                break


def check_server():
    try:
        urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=3)
        return True
    except (urllib.error.URLError, OSError):
        return False


def main():
    parser = argparse.ArgumentParser(description="GrokBot — local AI chat in your terminal")
    parser.add_argument("-m", "--model", default=DEFAULT_MODEL, help="Ollama model to use")
    parser.add_argument("-s", "--system", default=DEFAULT_SYSTEM, help="system prompt")
    parser.add_argument("prompt", nargs="*", help="one-shot prompt (skips interactive mode)")
    args = parser.parse_args()

    if not check_server():
        print(f"{YELLOW}Cannot reach Ollama at {OLLAMA_URL}.{RESET}", file=sys.stderr)
        print("Start it with: ollama serve   (and pull a model: ollama pull llama3.2:3b)", file=sys.stderr)
        sys.exit(1)

    model = args.model
    system = args.system
    messages = [{"role": "system", "content": system}]

    def ask(user_text):
        messages.append({"role": "user", "content": user_text})
        print(f"{GREEN}{BOLD}grokbot>{RESET} ", end="", flush=True)
        reply = []
        try:
            for chunk in stream_chat(model, messages):
                reply.append(chunk)
                print(chunk, end="", flush=True)
        except (RuntimeError, urllib.error.URLError, OSError) as e:
            print(f"\n{YELLOW}Error: {e}{RESET}", file=sys.stderr)
            messages.pop()
            return False
        print()
        messages.append({"role": "assistant", "content": "".join(reply)})
        return True

    if args.prompt:
        sys.exit(0 if ask(" ".join(args.prompt)) else 1)

    print(f"{BOLD}GrokBot{RESET} {DIM}(model: {model}, local via Ollama){RESET}")
    print(f"{DIM}Type /help for commands, /exit to quit.{RESET}\n")

    while True:
        try:
            user = input(f"{CYAN}{BOLD}you>{RESET} ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break
        if not user:
            continue
        if user.startswith("/"):
            cmd, _, rest = user.partition(" ")
            rest = rest.strip()
            if cmd in ("/exit", "/quit"):
                print("Bye!")
                break
            elif cmd == "/help":
                print(HELP)
            elif cmd == "/new":
                messages = [{"role": "system", "content": system}]
                print(f"{DIM}Started a new conversation.{RESET}")
            elif cmd == "/system":
                if rest:
                    system = rest
                    messages = [{"role": "system", "content": system}]
                    print(f"{DIM}System prompt updated; conversation reset.{RESET}")
                else:
                    print(f"{DIM}Current system prompt: {system}{RESET}")
            elif cmd == "/model":
                if rest:
                    model = rest
                    print(f"{DIM}Switched to model: {model}{RESET}")
                else:
                    print(f"{DIM}Current model: {model}{RESET}")
            elif cmd == "/save":
                if not rest:
                    print(f"{YELLOW}Usage: /save <file>{RESET}")
                else:
                    try:
                        with open(rest, "w") as f:
                            json.dump(messages, f, indent=2)
                        print(f"{DIM}Saved conversation to {rest}{RESET}")
                    except OSError as e:
                        print(f"{YELLOW}Could not save: {e}{RESET}")
            elif cmd == "/load":
                if not rest:
                    print(f"{YELLOW}Usage: /load <file>{RESET}")
                else:
                    try:
                        with open(rest) as f:
                            messages = json.load(f)
                        print(f"{DIM}Loaded conversation from {rest}{RESET}")
                    except (OSError, json.JSONDecodeError) as e:
                        print(f"{YELLOW}Could not load: {e}{RESET}")
            else:
                print(f"{YELLOW}Unknown command. Type /help.{RESET}")
            continue
        ask(user)


if __name__ == "__main__":
    main()
