"""Task 工具 - 子代理调用工具

允许主 Agent 启动子代理处理子任务，实现上下文隔离。
"""

from typing import Dict, Any, List, Optional, Callable, TYPE_CHECKING

from ..base import Tool, ToolParameter
from ..response import ToolResponse
from ..errors import ToolErrorCode
from ..tool_filter import ToolFilter, ReadOnlyFilter, FullAccessFilter
from .subagent_bridge import get_public_subagent_factory

if TYPE_CHECKING:
    from ...tools.registry import ToolRegistry


class TaskTool(Tool):
    """子代理工具

    允许主 Agent 启动隔离的子代理来处理子任务。

    特性：
    - 支持任意 Agent 类型（react/reflection/plan/simple）
    - 上下文隔离（子代理有独立历史）
    - 工具过滤（控制子代理可用工具）
    - 摘要返回（避免污染主上下文）
    - 可选轻量模型（节省成本）
    """

    def __init__(
        self,
        agent_factory: Optional[Callable[[str], Any]] = None,
        tool_registry: Optional['ToolRegistry'] = None,
        config: Optional[Any] = None,
    ):
        """初始化 TaskTool

        Args:
            agent_factory: 兼容参数，TaskTool 将固定走公开 subagent factory
            tool_registry: 工具注册表（传递给子代理）
            config: 配置对象
        """
        super().__init__(
            name="Task",
            description="启动子代理处理特定的子任务，使用隔离的上下文。适用于：探索代码库、规划任务、实现功能等需要独立上下文的场景。",
            expandable=False,
        )
        if agent_factory is not None:
            raise ValueError("TaskTool only supports the public subagent factory.")

        self.agent_factory = get_public_subagent_factory()
        self.tool_registry = tool_registry
        self.config = config

    def get_parameters(self) -> List[ToolParameter]:
        return [
            ToolParameter(
                name="task",
                type="string",
                description="子任务的详细描述，告诉子代理具体要做什么",
                required=True,
            ),
            ToolParameter(
                name="agent_type",
                type="string",
                description="子代理类型：react（推理行动）、reflection（反思）、plan（规划）、simple（简单对话）",
                required=False,
                default="react",
            ),
            ToolParameter(
                name="tool_filter",
                type="string",
                description="工具过滤策略：readonly（只读工具）、full（完全访问）、none（无过滤）",
                required=False,
                default="none",
            ),
            ToolParameter(
                name="max_steps",
                type="integer",
                description="最大步数限制（覆盖默认配置）",
                required=False,
            ),
        ]

    def run(self, parameters: Dict[str, Any]) -> ToolResponse:
        """执行子代理任务"""
        import time

        start_time = time.time()

        # 1. 解析参数
        task = parameters.get("task", "")
        agent_type = parameters.get("agent_type", "react").lower()
        tool_filter_type = parameters.get("tool_filter", "none").lower()
        max_steps = parameters.get("max_steps")

        if not task:
            return ToolResponse.error(
                code=ToolErrorCode.INVALID_PARAM,
                message="参数 'task' 不能为空",
            )

        try:
            # 2. 创建子代理实例（固定经由公开 factory）
            subagent = self.agent_factory(agent_type)

            # 3. 创建工具过滤器
            tool_filter = self._create_tool_filter(tool_filter_type)

            # 4. 运行子代理（隔离模式）
            print(f"\n[SubAgent-{agent_type}] Start: {task[:50]}...")

            result = subagent.run_as_subagent(
                task=task,
                tool_filter=tool_filter,
                return_summary=True,
                max_steps_override=max_steps,
            )

            # 5. 计算执行时间
            elapsed_ms = int((time.time() - start_time) * 1000)

            # 6. 返回标准 ToolResponse
            if result["success"]:
                print(
                    f"[SubAgent-{agent_type}] Done ({result['metadata']['steps']} steps, {result['metadata']['duration_seconds']}s)"
                )

                return ToolResponse.success(
                    text=f"[SubAgent-{agent_type}] 任务完成\n\n{result['summary']}",
                    data={
                        "agent_type": agent_type,
                        "task": task,
                        **result["metadata"],
                    },
                    stats={"time_ms": elapsed_ms},
                )

            print(
                f"[SubAgent-{agent_type}] Incomplete: {result['metadata'].get('error', 'unknown error')}"
            )

            return ToolResponse.partial(
                text=f"[SubAgent-{agent_type}] 任务未完全完成\n\n{result['summary']}",
                data={
                    "agent_type": agent_type,
                    "task": task,
                    **result["metadata"],
                },
                stats={"time_ms": elapsed_ms},
            )

        except ValueError as e:
            # Agent 类型不支持
            return ToolResponse.error(
                code=ToolErrorCode.INVALID_PARAM,
                message=f"不支持的 agent_type: {agent_type}。{str(e)}",
            )

        except Exception as e:
            # 其他错误
            return ToolResponse.error(
                code=ToolErrorCode.EXECUTION_ERROR,
                message=f"子代理执行失败: {str(e)}",
            )

    def _create_tool_filter(self, filter_type: str) -> Optional[ToolFilter]:
        """创建工具过滤器"""
        if filter_type == "readonly":
            return ReadOnlyFilter()
        if filter_type == "full":
            return FullAccessFilter()
        if filter_type == "none":
            return None

        # 默认无过滤
        return None
