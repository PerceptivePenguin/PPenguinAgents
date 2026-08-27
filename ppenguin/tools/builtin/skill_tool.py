"""Skill Tool - 技能工具

允许 Agent 按需加载领域知识。

特性：
- 渐进式披露：仅在需要时加载完整技能
- 缓存友好：作为 tool_result 注入，不修改 system_prompt
- 资源提示：自动列出可用的脚本、文档、示例等
- 参数替换：支持 $ARGUMENTS 占位符

使用示例：
    >>> from ppenguin.skills import SkillLoader
    >>> from ppenguin.tools.builtin.skill_tool import SkillTool
    >>> loader = SkillLoader(skills_dir=Path("skills"))
    >>> tool = SkillTool(skill_loader=loader)
    >>> # Agent 调用
    >>> response = tool.run({"skill": "pdf"})
"""

from typing import Dict, Any, List

from ..base import Tool, ToolParameter
from ...skills.loader import SkillLoader
from ..response import ToolResponse
from ..errors import ToolErrorCode
from .skill_bridge import SkillBridge


class SkillTool(Tool):
    """
    技能工具

    允许模型按需加载领域知识。
    """

    def __init__(self, skill_loader: SkillLoader):
        """初始化技能工具

        Args:
            skill_loader: 技能加载器实例
        """
        self.skill_bridge = SkillBridge(skill_loader)

        # 生成动态描述
        descriptions = self.skill_bridge.get_descriptions()

        super().__init__(
            name="Skill",
            description=f"""加载技能获取专业知识。

可用技能：
{descriptions}

何时使用：
- 任务明确匹配某个技能描述时，立即使用
- 开始领域特定工作之前
- 需要模型不具备的专业知识时

注意：加载技能后，请严格遵循技能说明来完成用户任务。""",
            expandable=False,
        )

    def get_parameters(self) -> List[ToolParameter]:
        return [
            ToolParameter(
                name="skill",
                type="string",
                description="要加载的技能名称",
                required=True,
            ),
            ToolParameter(
                name="args",
                type="string",
                description="可选参数，将替换 SKILL.md 中的 $ARGUMENTS 占位符",
                required=False,
                default="",
            ),
        ]

    def run(self, parameters: Dict[str, Any]) -> ToolResponse:
        """执行技能加载"""
        skill_name = parameters.get("skill", "")
        args = parameters.get("args", "")

        if not skill_name:
            return ToolResponse.error(
                code=ToolErrorCode.INVALID_PARAM,
                message="必须指定技能名称",
                context={"params_input": parameters},
            )

        try:
            # 仅经由 skill bridge 加载
            result = self.skill_bridge.load_skill(skill_name, args)
            skill = result["skill"]

            if not skill:
                available = ", ".join(result["available_skills"])
                return ToolResponse.error(
                    code=ToolErrorCode.NOT_FOUND,
                    message=f"技能 '{skill_name}' 不存在。可用技能：{available}",
                    context={
                        "params_input": parameters,
                        "available_skills": result["available_skills"],
                    },
                )

            content = result["content"]
            resources_hint = result["resources_hint"]

            # 构造完整技能内容（缓存友好的注入方式）
            full_content = f"""<skill-loaded name="{skill_name}">
{content}
{resources_hint}
</skill-loaded>

✅ 技能已加载：{skill.name}
📝 描述：{skill.description}

请严格遵循上述技能说明来完成用户任务。"""

            return ToolResponse.success(
                text=full_content,
                data={
                    "name": skill.name,
                    "description": skill.description,
                    "loaded": True,
                    "token_estimate": len(full_content),
                    "has_resources": bool(resources_hint),
                },
            )

        except Exception as e:
            return ToolResponse.error(
                code=ToolErrorCode.INTERNAL_ERROR,
                message=f"加载技能失败：{str(e)}",
                context={"params_input": parameters, "error": str(e)},
            )
