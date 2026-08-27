"""Runtime hook registry for cross-package wiring."""

from __future__ import annotations

from dataclasses import dataclass
from importlib import import_module
from pathlib import Path
from typing import Any, Callable, Optional

HookFactory = Callable[..., Any]


def _load_attr(module_path: str, attr_name: str) -> Any:
    module = import_module(module_path)
    return getattr(module, attr_name)


def _default_history_manager_factory(*, config: Any) -> Any:
    history_cls = _load_attr("ppenguin.context.history", "HistoryManager")
    return history_cls(
        min_retain_rounds=config.min_retain_rounds,
        compression_threshold=config.compression_threshold,
    )


def _default_truncator_factory(*, config: Any) -> Any:
    truncator_cls = _load_attr("ppenguin.context.truncator", "ObservationTruncator")
    return truncator_cls(
        max_lines=config.tool_output_max_lines,
        max_bytes=config.tool_output_max_bytes,
        truncate_direction=config.tool_output_truncate_direction,
        output_dir=config.tool_output_dir,
    )


def _default_token_counter_factory(*, model: str) -> Any:
    counter_cls = _load_attr("ppenguin.context.token_counter", "TokenCounter")
    return counter_cls(model=model)


def _default_trace_logger_factory(*, config: Any) -> Any:
    trace_cls = _load_attr("ppenguin.observability.trace_logger", "TraceLogger")
    return trace_cls(
        output_dir=config.trace_dir,
        sanitize=config.trace_sanitize,
        html_include_raw_response=config.trace_html_include_raw_response,
    )


def _default_skill_loader_factory(*, config: Any) -> Any:
    loader_cls = _load_attr("ppenguin.skills.loader", "SkillLoader")
    return loader_cls(skills_dir=Path(config.skills_dir))


def _default_skill_tool_factory(*, skill_loader: Any) -> Any:
    tool_cls = _load_attr("ppenguin.tools.builtin.skill_tool", "SkillTool")
    return tool_cls(skill_loader=skill_loader)


def _default_task_tool_factory(
    *,
    agent_factory: Callable[[str], Any],
    tool_registry: Any,
    config: Any,
) -> Any:
    task_tool_cls = _load_attr("ppenguin.tools.builtin.task_tool", "TaskTool")
    return task_tool_cls(
        agent_factory=agent_factory,
        tool_registry=tool_registry,
        config=config,
    )


def _default_todowrite_tool_factory(*, project_root: str, persistence_dir: str) -> Any:
    todo_tool_cls = _load_attr("ppenguin.tools.builtin.todowrite_tool", "TodoWriteTool")
    return todo_tool_cls(project_root=project_root, persistence_dir=persistence_dir)


def _default_devlog_tool_factory(
    *,
    session_id: str,
    agent_name: str,
    project_root: str,
    persistence_dir: str,
) -> Any:
    devlog_tool_cls = _load_attr("ppenguin.tools.builtin.devlog_tool", "DevLogTool")
    return devlog_tool_cls(
        session_id=session_id,
        agent_name=agent_name,
        project_root=project_root,
        persistence_dir=persistence_dir,
    )


def _default_subagent_factory(
    *,
    agent_type: str,
    llm: Any,
    tool_registry: Any,
    config: Any,
) -> Any:
    factory = _load_attr("ppenguin.agents.factory", "default_subagent_factory")
    return factory(
        agent_type=agent_type,
        llm=llm,
        tool_registry=tool_registry,
        config=config,
    )


def _default_tool_status_resolver() -> Any:
    return _load_attr("ppenguin.tools.response", "ToolStatus")


@dataclass
class RuntimeHooks:
    history_manager_factory: Optional[HookFactory] = _default_history_manager_factory
    truncator_factory: Optional[HookFactory] = _default_truncator_factory
    token_counter_factory: Optional[HookFactory] = _default_token_counter_factory
    trace_logger_factory: Optional[HookFactory] = _default_trace_logger_factory
    skill_loader_factory: Optional[HookFactory] = _default_skill_loader_factory
    skill_tool_factory: Optional[HookFactory] = _default_skill_tool_factory
    task_tool_factory: Optional[HookFactory] = _default_task_tool_factory
    todowrite_tool_factory: Optional[HookFactory] = _default_todowrite_tool_factory
    devlog_tool_factory: Optional[HookFactory] = _default_devlog_tool_factory
    subagent_factory: Optional[HookFactory] = _default_subagent_factory
    tool_status_resolver: Optional[HookFactory] = _default_tool_status_resolver


_runtime_hooks = RuntimeHooks()


def get_runtime_hooks() -> RuntimeHooks:
    return _runtime_hooks


def configure_runtime_hooks(**hook_overrides: HookFactory) -> RuntimeHooks:
    for key, value in hook_overrides.items():
        if value is None:
            continue
        if hasattr(_runtime_hooks, key):
            setattr(_runtime_hooks, key, value)
    return _runtime_hooks
