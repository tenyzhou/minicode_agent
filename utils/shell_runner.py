import subprocess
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
            output += f"\n[Stderr]: {result.stderr}"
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

    print(f"\n🌐 [中心化多 Agent 协作网络启动]: 开始对 `{file_path}` 派发 3 专职子 Agent 并行审查...")

    security_report = sub_agent_manager.run_security_audit(code_content)
    refactor_report = sub_agent_manager.run_refactor_review(code_content)
    test_report = sub_agent_manager.run_test_gen(code_content)

    combined_report = (
        f"=== 多 Agent 协同审查结果汇总 ({file_path}) ===\n\n"
        f"【1. 安全子 Agent 审计报告】:\n{security_report}\n\n"
        f"【2. 重构子 Agent 审查报告】:\n{refactor_report}\n\n"
        f"【3. 单测子 Agent 生成结果】:\n{test_report}\n"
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
