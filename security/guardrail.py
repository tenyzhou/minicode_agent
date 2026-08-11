import re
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
        print(f"\n🚨 [安全警告]: 检测到高风险操作！")
        print(f"⚠️  拦截原因: {reason}")
        print(f"💻 拟执行命令: `{command}`")
        user_input = input("👉 是否批准 Agent 执行该高危命令？(y/N): ").strip().lower()
        return user_input == "y"
