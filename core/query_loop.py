import json
from typing import List
from openai import OpenAI
from config.settings import settings
from interfaces.schemas import Message, Role, ToolCall, ToolCallFunction
from utils.shell_runner import TOOL_FUNCTIONS
from skills.router import SkillRouter
from memory.memory_manager import MemoryManager

SYSTEM_PROMPT = """你是一个高效率的 AI Coding Agent 主控系统 (MiniCode)。
你可以自主使用工具以及派发专职子 Agent 团队来完成代码审查、终端运维与测试任务。

执行原则：
1. 遇到复杂代码评审任务时，优先派发多 Agent 团队工具（delegate_sub_agent_review）。
2. 任务完成后，整合所有信息给出结构化的最终汇报。
"""

class QueryLoopEngine:
    """整合 Skill 路由、安全防线、自进化记忆、分层压缩与中心化多 Agent 协作的终极引擎"""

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

        print(f"\n🚀 [Agent 启动] 收到任务: '{user_prompt}'\n" + "-"*50)

        for turn in range(1, self.max_turns + 1):
            print(f"\n🔄 [Loop Turn {turn}/{self.max_turns}] 主控 Agent 规划中...")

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
                print(f"🤖 [主控 Agent 思考]:\n{assistant_content}")

            if tool_calls_raw:
                for tc in tool_calls_raw:
                    tool_name = tc.function.name
                    tool_args = json.loads(tc.function.arguments)
                    tool_call_id = tc.id

                    print(f"\n🛠️ [调用工具]: `{tool_name}` | 参数: {tool_args}")

                    if tool_name in TOOL_FUNCTIONS:
                        func = TOOL_FUNCTIONS[tool_name]
                        tool_output = func(**tool_args)
                    else:
                        tool_output = f"[Error]: 未找到工具 {tool_name}"

                    print(f"📥 [工具/子Agent 回传 Preview]:\n{tool_output[:250]}...")

                    tool_msg = Message(
                        role=Role.TOOL,
                        content=str(tool_output),
                        tool_call_id=tool_call_id
                    )
                    messages.append(tool_msg)
            else:
                print("\n✅ [任务完成]")
                return assistant_content if assistant_content else "任务已完成。"

        return f"⚠️ [终止]: 已达到最大循环轮数 ({self.max_turns})，任务未结束。"
