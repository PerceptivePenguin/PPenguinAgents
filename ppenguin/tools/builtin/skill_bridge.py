"""SkillTool 技能桥接层。"""

from typing import Any, Dict, List

from ...skills.loader import SkillLoader


class SkillBridge:
    """统一 SkillTool 与 SkillLoader 的交互边界。"""

    def __init__(self, skill_loader: SkillLoader):
        self._skill_loader = skill_loader

    def get_descriptions(self) -> str:
        """返回技能描述列表。"""
        return self._skill_loader.get_descriptions()

    def list_skills(self) -> List[str]:
        """列出可用技能。"""
        return self._skill_loader.list_skills()

    def load_skill(self, skill_name: str, args: str = "") -> Dict[str, Any]:
        """加载技能并生成注入内容。"""
        skill = self._skill_loader.get_skill(skill_name)
        available_skills = self._skill_loader.list_skills()

        if not skill:
            return {
                "skill": None,
                "available_skills": available_skills,
                "content": "",
                "resources_hint": "",
            }

        content = skill.body.replace("$ARGUMENTS", args)
        resources_hint = self._get_resources_hint(skill)

        return {
            "skill": skill,
            "available_skills": available_skills,
            "content": content,
            "resources_hint": resources_hint,
        }

    def _get_resources_hint(self, skill: Any) -> str:
        """生成资源提示文本。"""
        resources = []

        for folder, label in [
            ("scripts", "脚本"),
            ("references", "参考文档"),
            ("assets", "资源"),
            ("examples", "示例"),
        ]:
            folder_path = skill.dir / folder
            if folder_path.exists():
                files = list(folder_path.glob("*"))
                if files:
                    file_list = ", ".join(f.name for f in files[:5])
                    if len(files) > 5:
                        file_list += f" 等 {len(files)} 个文件"
                    resources.append(f"  - {label}：{file_list}")

        if not resources:
            return ""

        return "\n\n**可用资源**：\n" + "\n".join(resources)
