# PPenguin

[中文](#中文) | [English](#english)

> A flexible, extensible multi-agent framework for tool calling, context engineering, subagents, and Skills.

## 中文

PPenguin 是一个基于 Python 的多智能体开发框架，提供统一的大模型接口、四种 Agent 范式、工具调用协议，以及面向长任务的上下文、会话和可观测性能力。

### 特性

- 四种 Agent 范式：`SimpleAgent`、`ReActAgent`、`ReflectionAgent` 和 `PlanSolveAgent`。
- 统一 LLM 客户端：支持 OpenAI 及兼容接口，并可根据服务地址适配 Anthropic Claude 和 Google Gemini。
- 原生工具系统：工具注册、结构化 `ToolResponse`、函数调用、文件工具与熔断保护。
- 面向复杂任务的运行能力：上下文压缩、工具输出截断、会话持久化、JSONL/HTML Trace、异步与流式调用。
- 可扩展的任务协作：Skills 按需加载、子代理隔离执行、工具过滤、TodoWrite 与 DevLog。

### 安装

要求：Python 3.10 或更高版本。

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

### 配置 LLM

将以下配置写入项目根目录的 `.env` 文件，或设置为环境变量：

```dotenv
LLM_MODEL_ID=your-model-id
LLM_API_KEY=your-api-key
LLM_BASE_URL=https://your-provider.example/v1
LLM_TIMEOUT=60
```

`PPenguinLLM` 要求提供 `LLM_MODEL_ID`、`LLM_API_KEY` 和 `LLM_BASE_URL`；显式传入同名构造函数参数时，其优先级高于环境变量。

### 快速开始

下面的示例创建一个不使用工具的对话 Agent。为避免在首次运行时启用不需要的本地运行时能力，示例显式关闭了 Trace、会话、Skills 与子代理。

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

print(agent.run("请用一句话介绍多智能体系统。"))
```

如需使用工具，请创建 `ToolRegistry`、注册工具，并将其传入支持工具调用的 Agent：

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

### 核心组件

| 组件 | 作用 |
| --- | --- |
| `PPenguinLLM` | 统一模型调用、流式输出、异步调用与 Function Calling。 |
| `Config` | 集中配置上下文、会话、Trace、Skills、子代理与流式运行。 |
| `ToolRegistry` | 注册与执行工具，并为失败工具提供熔断保护。 |
| `SkillLoader` | 从 `skills/` 目录按需发现和加载 `SKILL.md`。 |
| `TaskTool` | 以隔离上下文启动 `react`、`reflection`、`plan` 或 `simple` 子代理。 |

### 项目结构

```text
ppenguin/
├── agents/          # Agent 范式与工厂
├── context/         # 历史、Token 计数与输出截断
├── core/            # LLM、配置、生命周期、流式与会话
├── observability/   # Trace 记录
├── skills/          # Skills 加载器
└── tools/           # 工具协议、注册表、熔断器与内置工具
skills/              # 可供 Agent 按需加载的技能包
tests/               # 单元、集成与验收测试
```

### 测试

在已激活虚拟环境中运行：

```bash
pytest
```

测试包含离线桩，不需要真实的模型密钥即可验证核心接线与公共导出。

### 许可证

本项目采用 [MIT License](LICENSE)。

### 贡献

欢迎通过 [Issues](https://github.com/PerceptivePenguin/PPenguinAgents/issues) 报告问题或提出建议；提交变更前请运行测试。

## English

PPenguin is a Python framework for building multi-agent applications. It combines a unified LLM interface, four agent patterns, a tool-calling protocol, and runtime capabilities for long-running tasks.

### Features

- Four agent patterns: `SimpleAgent`, `ReActAgent`, `ReflectionAgent`, and `PlanSolveAgent`.
- A unified LLM client for OpenAI and compatible endpoints, with adapters selected from the endpoint for Anthropic Claude and Google Gemini.
- A native tool system with registration, structured `ToolResponse` values, function calling, file tools, and circuit-breaker protection.
- Runtime support for context compression, tool-output truncation, session persistence, JSONL/HTML traces, async execution, and streaming.
- Extensible task collaboration through on-demand Skills, isolated subagents, tool filtering, TodoWrite, and DevLog.

### Installation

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

### Configure an LLM

Place the following values in a `.env` file in the project root, or define them as environment variables:

```dotenv
LLM_MODEL_ID=your-model-id
LLM_API_KEY=your-api-key
LLM_BASE_URL=https://your-provider.example/v1
LLM_TIMEOUT=60
```

`PPenguinLLM` requires `LLM_MODEL_ID`, `LLM_API_KEY`, and `LLM_BASE_URL`. Constructor arguments with the same names take precedence over environment variables.

### Quick start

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

### Core components

| Component | Purpose |
| --- | --- |
| `PPenguinLLM` | Unified model calls, streaming, asynchronous calls, and Function Calling. |
| `Config` | Central configuration for context, sessions, traces, Skills, subagents, and streaming. |
| `ToolRegistry` | Tool registration and execution with circuit-breaker protection. |
| `SkillLoader` | On-demand discovery and loading of `SKILL.md` files from `skills/`. |
| `TaskTool` | Isolated `react`, `reflection`, `plan`, or `simple` subagent execution. |

### Project layout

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

### Tests

With the virtual environment activated, run:

```bash
pytest
```

The suite uses offline stubs for core wiring and public exports, so it does not require a live model key.

### License

PPenguin is released under the [MIT License](LICENSE).

### Contributing

Please use [Issues](https://github.com/PerceptivePenguin/PPenguinAgents/issues) to report bugs or suggest improvements, and run the test suite before submitting changes.
