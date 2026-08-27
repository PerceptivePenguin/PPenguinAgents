"""
PPenguin - 灵活、可扩展的多智能体框架

基于 OpenAI 原生 API 构建，提供简洁高效的智能体开发体验。
"""

import logging

logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("qdrant_client").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("neo4j").setLevel(logging.WARNING)
logging.getLogger("neo4j.notifications").setLevel(logging.WARNING)

from .version import __version__, __author__, __email__, __description__

from .core.llm import PPenguinLLM
from .core.config import Config
from .core.message import Message
from .core.exceptions import PPenguinException
from .core.runtime_hooks import configure_runtime_hooks, get_runtime_hooks

from .agents.simple_agent import SimpleAgent
from .agents.react_agent import ReActAgent
from .agents.reflection_agent import ReflectionAgent
from .agents.plan_solve_agent import PlanSolveAgent
from .agents import PlanAndSolveAgent

from .tools.registry import ToolRegistry, global_registry
from .tools.builtin.calculator import CalculatorTool, calculate

__all__ = [
    "__version__",
    "__author__",
    "__email__",
    "__description__",
    "PPenguinLLM",
    "Config",
    "Message",
    "PPenguinException",
    "SimpleAgent",
    "ReActAgent",
    "ReflectionAgent",
    "PlanSolveAgent",
    "PlanAndSolveAgent",
    "ToolRegistry",
    "global_registry",
    "CalculatorTool",
    "calculate",
    "configure_runtime_hooks",
    "get_runtime_hooks",
]
