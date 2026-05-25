# Research Agent

A CLI research assistant powered by Claude. Answers questions by searching Wikipedia and the web; decides when to search vs. answer from its own knowledge.

## Requirements

- Python 3.11+
- An [Anthropic API key](https://console.anthropic.com/)

## Setup

```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate       # macOS/Linux
# .venv\Scripts\activate        # Windows

# 2. Install the package and its dependencies
pip install -e ".[dev]"
# -e = "editable" mode: your source files are used directly,
# so changes take effect without reinstalling.

# 3. Set your API key
cp .env.example .env
# Edit .env and paste your ANTHROPIC_API_KEY
```

## Usage

```bash
research "What was the original purpose of the Eiffel Tower?"
research "Who wrote the Linux kernel?"
research "What is recursion?"       # answered from memory — no tool calls

# Suppress the tool-call trace, print only the answer
research --quiet "Who built the Sagrada Família?"
research -q "Who built the Sagrada Família?"

# Override the model for a single query
research --model claude-opus-4-7 "Explain the CAP theorem"
research -m claude-haiku-4-5-20251001 "What is a linked list?"
```

## Project structure

```
src/research_agent/     ← the Python package (src/ layout)
├── cli.py              ← argparse entrypoint
├── config.py           ← environment/settings loading
├── agent.py            ← the agentic loop
└── tools/              ← tool implementations + registry
pyproject.toml          ← project metadata, deps, entry point
.env                    ← your API key (gitignored)
.env.example            ← template for .env (committed)
```
