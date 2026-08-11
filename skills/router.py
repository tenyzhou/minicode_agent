from typing import List, Dict, Any
from interfaces.schemas import SkillMetadata
from utils.shell_runner import ALL_TOOLS_SCHEMA

SKILL_REGISTRY: List[SkillMetadata] = [
    SkillMetadata(
        skill_id="terminal_ops",
        name="Terminal Operations Skill",
        description="用于系统终端命令执行、目录查看、命令行工具调用",
        keywords=["ls", "dir", "shell", "terminal", "运行", "终端", "命令", "文件查看", "生成"],
        tools=["execute_shell"]
    ),
    SkillMetadata(
        skill_id="code_reading",
        name="Code & Document Reading Skill",
        description="用于读取源码文件、配置文件、日志分析",
        keywords=["read", "cat", "查看代码", "读取", "内容", "文件", "requirements.txt", "日志"],
        tools=["read_file"]
    ),
    SkillMetadata(
        skill_id="multi_agent_review",
        name="Multi-Agent Code Review Skill",
        description="用于派发安全、重构与单测子 Agent 团队对代码进行综合评审与重构",
        keywords=["审查", "评审", "多agent", "重构", "安全检查", "代码质量", "测试用例", "review"],
        tools=["delegate_sub_agent_review"]
    )
]

class SkillRouter:
    @staticmethod
    def route_and_get_tools(user_prompt: str) -> List[Dict[str, Any]]:
        recalled_skills = []
        user_prompt_lower = user_prompt.lower()

        for skill in SKILL_REGISTRY:
            if any(kw in user_prompt_lower for kw in skill.keywords):
                recalled_skills.append(skill)

        if not recalled_skills:
            recalled_skills = SKILL_REGISTRY

        active_tools_schema = []
        bound_tool_names = set()
        for skill in recalled_skills:
            for tool_name in skill.tools:
                if tool_name not in bound_tool_names and tool_name in ALL_TOOLS_SCHEMA:
                    active_tools_schema.append(ALL_TOOLS_SCHEMA[tool_name])
                    bound_tool_names.add(tool_name)

        print(f"🎯 [Skill 路由成功]: 召回技能 {[s.name for s in recalled_skills]} | 绑定工具: {list(bound_tool_names)}")
        return active_tools_schema
