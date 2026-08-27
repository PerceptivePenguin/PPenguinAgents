# PPenguin

[中文](README.md) | [English](README_EN.md)

> A flexible, extensible multi-agent framework for tool calling, context engineering, subagents, and Skills.

PPenguin is a Python framework for building multi-agent applications. It combines a unified LLM interface, four agent patterns, a tool-calling protocol, and runtime capabilities for long-running tasks.

## Features

- Four agent patterns: `SimpleAgent`, `ReActAgent`, `ReflectionAgent`, and `PlanSolveAgent`.
- A unified LLM client for OpenAI and compatible endpoints, with adapters selected from the endpoint for Anthropic Claude and Google Gemini.
- A native tool system with registration, structured `ToolResponse` values, function calling, file tools, and circuit-breaker protection.
- Runtime support for context compression, tool-output truncation, session persistence, JSONL/HTML traces, async execution, and streaming.
- Extensible task collaboration through on-demand Skills, isolated subagents, tool filtering, TodoWrite, and DevLog.

## Installation

Requirements: Python 3.10 or later.

```bash
git clone https://github.com/PerceptivePenguin/PPenguinAgents.git
cd PPenguinAgents

python -m venv .venv
# Windows PowerShell
.\\.venv\\Scripts\\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

python -m pip install -r requirements.txt
python -m pip install -e .
```

## Configure an LLM

Place the following values in a `.env` file in the project root, or define them as environment variables:

```dotenv
LLM_MODEL_ID=your-model-id
LLM_API_KEY=your-api-key
LLM_BASE_URL=https://your-provider.example/v1
LLM_TIMEOUT=60
```

`PPenguinLLM` requires `LLM_MODEL_ID`, `LLM_API_KEY`, and `LLM_BASE_URL`. Constructor arguments with the same names take precedence over environment variables.

## Quick start

This example creates a conversational agent without tools. It explicitly disables optional local runtime features for a minimal first run.

```python
from dotenv import load_dotenv

from ppenguin import Config, PPenguinLLM, SimpleAgent

load_dotenv()

config = Config(
    trace_enabled=False,
    session_enabled=False,
    skills_enabled=False,
    subagent_enabled=False,
    todowrite_enabled=False,
    devlog_enabled=False,
)
llm = PPenguinLLM()
agent = SimpleAgent(
    name="assistant",
    llm=llm,
    config=config,
    enable_tool_calling=False,
)

print(agent.run("Explain multi-agent systems in one sentence."))
```

To enable tools, create a `ToolRegistry`, register tools, and pass it to an agent that supports tool calling:

```python
from ppenguin import CalculatorTool, ToolRegistry

tools = ToolRegistry()
tools.register_tool(CalculatorTool())

agent = SimpleAgent(
    name="tool-assistant",
    llm=llm,
    config=config,
    tool_registry=tools,
    enable_tool_calling=True,
)
```

## Core components

| Component | Purpose |
| --- | --- |
| `PPenguinLLM` | Unified model calls, streaming, asynchronous calls, and Function Calling. |
| `Config` | Central configuration for context, sessions, traces, Skills, subagents, and streaming. |
| `ToolRegistry` | Tool registration and execution with circuit-breaker protection. |
| `SkillLoader` | On-demand discovery and loading of `SKILL.md` files from `skills/`. |
| `TaskTool` | Isolated `react`, `reflection`, `plan`, or `simple` subagent execution. |

## Project layout

```text
ppenguin/
├── agents/          # Agent patterns and factories
├── context/         # History, token counting, and output truncation
├── core/            # LLM, config, lifecycle, streaming, and sessions
├── observability/   # Trace logging
├── skills/          # Skill loader
└── tools/           # Tool protocol, registry, circuit breaker, and built-ins
skills/              # Skill packages available to agents on demand
tests/               # Unit, integration, and acceptance tests
```

## Tests

With the virtual environment activated, run:

```bash
pytest
```

The suite uses offline stubs for core wiring and public exports, so it does not require a live model key.

## License

PPenguin is released under the [MIT License](LICENSE).

## Contributing

Please use [Issues](https://github.com/PerceptivePenguin/PPenguinAgents/issues) to report bugs or suggest improvements, and run the test suite before submitting changes.
