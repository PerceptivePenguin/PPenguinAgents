"""Tool bridge protocol for ppenguin skills.

This module defines a minimal interface that decouples skill execution
from any concrete tool runtime implementation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping, Protocol, runtime_checkable


@dataclass(frozen=True)
class ToolCall:
    """Normalized tool invocation payload."""

    name: str
    arguments: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ToolResult:
    """Normalized tool execution result payload."""

    ok: bool
    content: str = ""
    data: Any = None
    error: str | None = None


@runtime_checkable
class ToolBridge(Protocol):
    """Abstract bridge protocol between skills and tool runtimes."""

    def has_tool(self, name: str) -> bool:
        """Return True when the tool is available."""

    def list_tools(self) -> list[str]:
        """List available tool names."""

    def call_tool(self, call: ToolCall) -> ToolResult:
        """Execute a tool call and return a normalized result."""


__all__ = ["ToolBridge", "ToolCall", "ToolResult"]
