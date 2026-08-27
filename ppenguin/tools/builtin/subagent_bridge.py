"""TaskTool 子代理工厂桥接层。"""

from typing import Any, Callable


def get_public_subagent_factory() -> Callable[[str], Any]:
    """返回公开 subagent factory 入口。"""
    from ...agents import default_subagent_factory

    return default_subagent_factory
