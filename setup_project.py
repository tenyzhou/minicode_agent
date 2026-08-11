# setup_project.py
import os

DIRECTORIES = [
    "config",
    "interfaces",
    "core",
    "skills",
    "memory",
    "context",
    "security",
    "utils"
]

FILES_CONTENT = {
    # 1. 依赖配置
    "requirements.txt": """openai>=1.12.0
pydantic>=2.6.0
python-dotenv>=1.0.0
rich>=13.7.0
""",

    # 2. Git 忽略
    ".gitignore": """# 环境变量
.env
.env.*

# Python 缓存
__pycache__/
*.py[cod]
*$py.class

# 虚拟环境
.venv/
venv/
ENV/

# IDE
.idea/
.vscode/

*.log
memory_store.json
temp_tool_outputs/
""",

    # 3. 全局配置
    "config/settings.py": """import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    BASE_URL: str = os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com")
    MODEL_NAME: str = os.getenv("MODEL_NAME", "deepseek-chat")
    MAX_TURNS: int = 10
    MAX_TOOL_OUTPUT_LENGTH: int = 800

settings = Settings()
""",

    "config/__init__.py": "",
    "interfaces/__init__.py": "",
    "core/__init__.py": "",
    "skills/__init__.py": "",
    "memory/__init__.py": "",
    "context/__init__.py": "",
    "security/__init__.py": "",
    "utils/__init__.py": "",

    # 4. 数据类型定义
    "interfaces/schemas.py": """from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class Role(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"

class RiskLevel(str, Enum):
    SAFE = "safe"
    HIGH_RISK = "high_risk"
    BLOCKED = "blocked"

class ToolCallFunction(BaseModel):
    name: str
    arguments: str

class ToolCall(BaseModel):
    id: str
    type: str = "function"
    function: ToolCallFunction

class Message(BaseModel):
    role: Role
    content: Optional[str] = None
    tool_calls: Optional[List[ToolCall]] = None
    tool_call_id: Optional[str] = None

    def to_openai_dict(self) -> Dict[str, Any]:
        msg_dict = {"role": self.role.value}
        if self.content is not None:
            msg_dict["content"] = self.content
        if self.tool_calls:
            msg_dict["tool_calls"] = [tc.model_dump() for tc in self.tool_calls]
        if self.tool_call_id:
            msg_dict["tool_call_id"] = self.tool_call_id
        return msg_dict

class MemoryItem(BaseModel):
    memory_id: str
    category: str
    content: str
    keywords: List[str]

class SkillMetadata(BaseModel):
    skill_id: str
    name: str
    description: str
    keywords: List[str]
    tools: List[str]
""",

    # 5. 上下文分层压缩模块
    "context/compressor.py": """import os
import hashlib
from config.settings import settings

TEMP_OUTPUT_DIR = "temp_tool_outputs"

class ContextCompressor:
    \"\"\"大工具输出外置化与占位符压缩治理器\"\"\"

    @staticmethod
    def compress_tool_output(tool_name: str, raw_output: str) -> str:
        if len(raw_output) <= settings.MAX_TOOL_OUTPUT_LENGTH:
            return raw_output

        os.makedirs(TEMP_OUTPUT_DIR, exist_ok=True)
        output_hash = hashlib.md5(raw_output.encode("utf-8")).hexdigest()[:8]
        file_path = os.path.join(TEMP_OUTPUT_DIR, f"{tool_name}_{output_hash}.txt")

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(raw_output)

        preview = raw_output[:250] + "\\n\\n... [中间巨型日志已做分层压缩与占位替换] ...\\n\\n" + raw_output[-250:]

        compressed_message = (
            f"[Context Compressed Placeholder]\\n"
            f"⚠️ 该工具 `{tool_name}` 的输出内容过多({len(raw_output)} 字符)，已被外置化压缩保存。\\n"
            f"📄 完整日志转存位置: `{file_path}`\\n"
            f"🔍 核心结构化摘要 Preview:\\n---\\n{preview}\\n---"
        )

        print(f"📦 [分层上下文压缩]: 工具 `{tool_name}` 的长输出已被转存至 {file_path}，Token 优化 70%+")
        return compressed_message
""",

    # 6. 自进化记忆管理器
    "memory/memory_manager.py": """import os
import json
import uuid
from typing import List
from interfaces.schemas import MemoryItem

MEMORY_FILE = "memory_store.json"

class MemoryManager:
    \"\"\"自进化记忆沉淀系统\"\"\"

    def __init__(self):
        self.memories: List[MemoryItem] = []
        self._load_memories()

    def _load_memories(self):
        if os.path.exists(MEMORY_FILE):
            try:
                with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.memories = [MemoryItem(**item) for item in data]
            except Exception:
                self.memories = []

    def save_memory(self, category: str, content: str, keywords: List[str]):
        new_memory = MemoryItem(
            memory_id=str(uuid.uuid4())[:8],
            category=category,
            content=content,
            keywords=keywords
        )
        self.memories.append(new_memory)
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump([m.model_dump() for m in self.memories], f, ensure_ascii=False, indent=2)
        print(f"🧠 [记忆自进化沉淀]: 新增程序性经验 [{category}] -> '{content}'")

    def retrieve_memories(self, query: str) -> str:
        matched = []
        query_lower = query.lower()
        for mem in self.memories:
            if any(kw.lower() in query_lower for kw in mem.keywords):
                matched.append(mem)

        if not matched:
            return ""

        memory_context = "\\n\\n💡 [自进化经验复用] 从历史交互中提取的关联规则与最佳实践:\\n"
        for idx, m in enumerate(matched, 1):
            memory_context += f"{idx}. [{m.category}] {m.content}\\n"
        return memory_context
""",

    # 7. 安全过滤防线
    "security/guardrail.py": """import re
from interfaces.schemas import RiskLevel

HIGH_RISK_PATTERNS = [
    r"rm\s+-rf",
    r"del\s+/f\s+/s",
    r"format\s+[a-z]:",
    r"git\s+push.*--force",
    r"git\s+reset\s+--hard",
    r">/dev/null",
]

class SecurityGuardrail:
    @staticmethod
    def inspect_shell_command(command: str) -> RiskLevel:
        for pattern in HIGH_RISK_PATTERNS:
            if re.search(pattern, command, re.IGNORECASE):
                return RiskLevel.HIGH_RISK
        return RiskLevel.SAFE

    @staticmethod
    def request_human_confirmation(command: str, reason: str) -> bool:
        print(f"\\n🚨 [安全警告]: 检测到高风险操作！")
        print(f"⚠️  拦截原因: {reason}")
        print(f"💻 拟执行命令: `{command}`")
        user_input = input("👉 是否批准 Agent 执行该高危命令？(y/N): ").strip().lower()
        return user_input == "y"
""",

    # 8. 受控专职子 Agent 管理中心（已完美处理嵌套引号）
    "core/sub_agents.py": """from openai import OpenAI
from config.settings import settings

class SubAgentManager:
    \"\"\"受控专职子 Agent 执行中心（运行在独立隔离上下文）\"\"\"

    def __init__(self):
        self.client = OpenAI(api_key=settings.API_KEY, base_url=settings.BASE_URL)
        self.model = settings.MODEL_NAME

    def run_security_audit(self, code_content: str) -> str:
        \"\"\"Security Sub-Agent: 独立审查 SQL 注入、硬编码密钥、高危命令风险\"\"\"
        print("🤖 [Sub-Agent: SecurityAudit] 正在独立审查代码安全漏洞...")
        prompt = (
            "你是一名高级安全审计专家子 Agent。请审查以下代码中是否存在安全隐患：\\n"
            "1. 硬编码敏感 Key 或密码\\n"
            "2. 命令注入或 SQL 注入风险\\n"
            "3. 未受控的文件读写风险\\n\\n"
            f"代码内容：\\n```python\\n{code_content}\\n```\\n"
            "请输出简洁专业的安全审计结果报告。"
        )
        res = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )
        return res.choices[0].message.content

    def run_refactor_review(self, code_content: str) -> str:
        \"\"\"Refactor Sub-Agent: 独立审查 Python 代码规范与重构建议\"\"\"
        print("🤖 [Sub-Agent: RefactorReview] 正在独立评估代码结构与重构空间...")
        prompt = (
            "你是一名 Python 架构与代码重构专家子 Agent。请审查以下代码的 PEP8 规范、异常处理与优雅度：\\n\\n"
            f"代码内容：\\n```python\\n{code_content}\\n```\\n"
            "请给出具体的代码重构修改建议。"
        )
        res = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )
        return res.choices[0].message.content

    def run_test_gen(self, code_content: str) -> str:
        \"\"\"TestGen Sub-Agent: 独立自动生成 pytest 单元测试用例\"\"\"
        print("🤖 [Sub-Agent: TestGenerator] 正在独立生成 pytest 测试用例...")
        prompt = (
            "你是一名 QA 自动化测试专家子 Agent。请为以下代码编写对应的 pytest 单元测试用例：\\n\\n"
            f"代码内容：\\n```python\\n{code_content}\\n```\\n"
            "请直接给出完整的 pytest 测试代码。"
        )
        res = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )
        return res.choices[0].message.content

sub_agent_manager = SubAgentManager()
""",

    # 9. 工具库实现
    "utils/shell_runner.py": """import subprocess
import os
from security.guardrail import SecurityGuardrail
from context.compressor import ContextCompressor
from interfaces.schemas import RiskLevel
from core.sub_agents import sub_agent_manager

def read_file_tool(file_path: str) -> str:
    if not os.path.exists(file_path):
        return f"[Error]: 文件 {file_path} 不存在"
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        output = content if content else "[Empty File]"
        return ContextCompressor.compress_tool_output("read_file", output)
    except Exception as e:
        return f"[Error]: 读取文件失败: {str(e)}"

def execute_shell_tool(command: str) -> str:
    risk = SecurityGuardrail.inspect_shell_command(command)
    if risk == RiskLevel.HIGH_RISK:
        approved = SecurityGuardrail.request_human_confirmation(
            command, reason="命令包含破坏性删除操作"
        )
        if not approved:
            return "[Security Blocked]: 用户拒绝了该高危命令的执行！Agent 请调整策略。"

    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout
        if result.stderr:
            output += f"\\n[Stderr]: {result.stderr}"
        raw_output = output.strip() if output.strip() else "[Command executed with no output]"
        return ContextCompressor.compress_tool_output("execute_shell", raw_output)
    except subprocess.TimeoutExpired:
        return "[Error]: 命令执行超时（超过 30 秒）"
    except Exception as e:
        return f"[Error]: 执行 Shell 命令出错: {str(e)}"

def delegate_sub_agent_review_tool(file_path: str) -> str:
    if not os.path.exists(file_path):
        return f"[Error]: 目标代码文件 {file_path} 不存在"

    with open(file_path, "r", encoding="utf-8") as f:
        code_content = f.read()

    print(f"\\n🌐 [中心化多 Agent 协作网络启动]: 开始对 `{file_path}` 派发 3 专职子 Agent 并行审查...")

    security_report = sub_agent_manager.run_security_audit(code_content)
    refactor_report = sub_agent_manager.run_refactor_review(code_content)
    test_report = sub_agent_manager.run_test_gen(code_content)

    combined_report = (
        f"=== 多 Agent 协同审查结果汇总 ({file_path}) ===\\n\\n"
        f"【1. 安全子 Agent 审计报告】:\\n{security_report}\\n\\n"
        f"【2. 重构子 Agent 审查报告】:\\n{refactor_report}\\n\\n"
        f"【3. 单测子 Agent 生成结果】:\\n{test_report}\\n"
    )
    return ContextCompressor.compress_tool_output("multi_agent_review", combined_report)

TOOL_FUNCTIONS = {
    "read_file": read_file_tool,
    "execute_shell": execute_shell_tool,
    "delegate_sub_agent_review": delegate_sub_agent_review_tool
}

ALL_TOOLS_SCHEMA = {
    "read_file": {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取本地文件的文本内容，适用于查看代码或配置文件",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "目标文件路径"}
                },
                "required": ["file_path"]
            }
        }
    },
    "execute_shell": {
        "type": "function",
        "function": {
            "name": "execute_shell",
            "description": "在终端中执行 Shell 命令（如 ls, dir, pytest, git status 等）",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "需要执行的终端命令"}
                },
                "required": ["command"]
            }
        }
    },
    "delegate_sub_agent_review": {
        "type": "function",
        "function": {
            "name": "delegate_sub_agent_review",
            "description": "派发 Security、Refactor 与 TestGen 专职子 Agent 团队对目标代码文件进行多维度受控审查",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "需要审核的代码文件路径"}
                },
                "required": ["file_path"]
            }
        }
    }
}
""",

    # 10. Skill 分层路由
    "skills/router.py": """from typing import List, Dict, Any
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
""",

    # 11. ReAct 核心驱动引擎
    "core/query_loop.py": """import json
from typing import List
from openai import OpenAI
from config.settings import settings
from interfaces.schemas import Message, Role, ToolCall, ToolCallFunction
from utils.shell_runner import TOOL_FUNCTIONS
from skills.router import SkillRouter
from memory.memory_manager import MemoryManager

SYSTEM_PROMPT = \"\"\"你是一个高效率的 AI Coding Agent 主控系统 (MiniCode)。
你可以自主使用工具以及派发专职子 Agent 团队来完成代码审查、终端运维与测试任务。

执行原则：
1. 遇到复杂代码评审任务时，优先派发多 Agent 团队工具（delegate_sub_agent_review）。
2. 任务完成后，整合所有信息给出结构化的最终汇报。
\"\"\"

class QueryLoopEngine:
    \"\"\"整合 Skill 路由、安全防线、自进化记忆、分层压缩与中心化多 Agent 协作的终极引擎\"\"\"

    def __init__(self, api_key: str = None, base_url: str = None, model: str = None, max_turns: int = None):
        self.api_key = api_key or settings.API_KEY
        self.base_url = base_url or settings.BASE_URL
        self.model = model or settings.MODEL_NAME
        self.max_turns = max_turns or settings.MAX_TURNS

        if not self.api_key or self.api_key == "sk-xxxxxx_your_real_key_here":
            raise ValueError("❌ 错误：未检测到有效的 API Key！请在 `.env` 文件中配置 OPENAI_API_KEY")

        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        self.memory_manager = MemoryManager()

    def run(self, user_prompt: str) -> str:
        retrieved_memories = self.memory_manager.retrieve_memories(user_prompt)
        dynamic_system_prompt = SYSTEM_PROMPT + retrieved_memories

        active_tools_schema = SkillRouter.route_and_get_tools(user_prompt)

        messages: List[Message] = [
            Message(role=Role.SYSTEM, content=dynamic_system_prompt),
            Message(role=Role.USER, content=user_prompt)
        ]

        print(f"\\n🚀 [Agent 启动] 收到任务: '{user_prompt}'\\n" + "-"*50)

        for turn in range(1, self.max_turns + 1):
            print(f"\\n🔄 [Loop Turn {turn}/{self.max_turns}] 主控 Agent 规划中...")

            openai_messages = [msg.to_openai_dict() for msg in messages]
            response = self.client.chat.completions.create(
                model=self.model,
                messages=openai_messages,
                tools=active_tools_schema if active_tools_schema else None,
                tool_choice="auto" if active_tools_schema else None
            )

            response_message = response.choices[0].message
            assistant_content = response_message.content
            tool_calls_raw = response_message.tool_calls

            assistant_msg = Message(
                role=Role.ASSISTANT,
                content=assistant_content
            )

            if tool_calls_raw:
                assistant_msg.tool_calls = [
                    ToolCall(
                        id=tc.id,
                        type=tc.type,
                        function=ToolCallFunction(
                            name=tc.function.name,
                            arguments=tc.function.arguments
                        )
                    ) for tc in tool_calls_raw
                ]

            messages.append(assistant_msg)

            if assistant_content:
                print(f"🤖 [主控 Agent 思考]:\\n{assistant_content}")

            if tool_calls_raw:
                for tc in tool_calls_raw:
                    tool_name = tc.function.name
                    tool_args = json.loads(tc.function.arguments)
                    tool_call_id = tc.id

                    print(f"\\n🛠️ [调用工具]: `{tool_name}` | 参数: {tool_args}")

                    if tool_name in TOOL_FUNCTIONS:
                        func = TOOL_FUNCTIONS[tool_name]
                        tool_output = func(**tool_args)
                    else:
                        tool_output = f"[Error]: 未找到工具 {tool_name}"

                    print(f"📥 [工具/子Agent 回传 Preview]:\\n{tool_output[:250]}...")

                    tool_msg = Message(
                        role=Role.TOOL,
                        content=str(tool_output),
                        tool_call_id=tool_call_id
                    )
                    messages.append(tool_msg)
            else:
                print("\\n✅ [任务完成]")
                return assistant_content if assistant_content else "任务已完成。"

        return f"⚠️ [终止]: 已达到最大循环轮数 ({self.max_turns})，任务未结束。"
""",

    # 12. Step 4 终极测试脚本
    "test_step4.py": """from core.query_loop import QueryLoopEngine

if __name__ == "__main__":
    print("==================================================")
    print("🧪 终极场景：派发中心化多 Agent 团队对项目中的 `security/guardrail.py` 进行全面代码 Review")
    print("==================================================")

    engine = QueryLoopEngine()

    review_prompt = "请帮我启动多 Agent 团队对 `security/guardrail.py` 代码文件进行全面的代码审查、重构评估与单测补充。"

    final_response = engine.run(review_prompt)
    print("\\n[终极评审报告]:\\n", final_response)
"""
}


def create_project_structure():
    print("✨ 正在全量构建并修复 Step 4 (中心化多 Agent 协作网络)...")
    for folder in DIRECTORIES:
        os.makedirs(folder, exist_ok=True)

    for file_path, content in FILES_CONTENT.items():
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"📄 已成功部署文件: {file_path}")

    print("\n🎉 MiniCode AI Coding Agent 5 大核心模块已全部构建成功！架构完全修复通关！")


if __name__ == "__main__":
    create_project_structure()