from openai import OpenAI
from config.settings import settings

class SubAgentManager:
    """受控专职子 Agent 执行中心（运行在独立隔离上下文）"""

    def __init__(self):
        self.client = OpenAI(api_key=settings.API_KEY, base_url=settings.BASE_URL)
        self.model = settings.MODEL_NAME

    def run_security_audit(self, code_content: str) -> str:
        """Security Sub-Agent: 独立审查 SQL 注入、硬编码密钥、高危命令风险"""
        print("🤖 [Sub-Agent: SecurityAudit] 正在独立审查代码安全漏洞...")
        prompt = (
            "你是一名高级安全审计专家子 Agent。请审查以下代码中是否存在安全隐患：\n"
            "1. 硬编码敏感 Key 或密码\n"
            "2. 命令注入或 SQL 注入风险\n"
            "3. 未受控的文件读写风险\n\n"
            f"代码内容：\n```python\n{code_content}\n```\n"
            "请输出简洁专业的安全审计结果报告。"
        )
        res = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )
        return res.choices[0].message.content

    def run_refactor_review(self, code_content: str) -> str:
        """Refactor Sub-Agent: 独立审查 Python 代码规范与重构建议"""
        print("🤖 [Sub-Agent: RefactorReview] 正在独立评估代码结构与重构空间...")
        prompt = (
            "你是一名 Python 架构与代码重构专家子 Agent。请审查以下代码的 PEP8 规范、异常处理与优雅度：\n\n"
            f"代码内容：\n```python\n{code_content}\n```\n"
            "请给出具体的代码重构修改建议。"
        )
        res = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )
        return res.choices[0].message.content

    def run_test_gen(self, code_content: str) -> str:
        """TestGen Sub-Agent: 独立自动生成 pytest 单元测试用例"""
        print("🤖 [Sub-Agent: TestGenerator] 正在独立生成 pytest 测试用例...")
        prompt = (
            "你是一名 QA 自动化测试专家子 Agent。请为以下代码编写对应的 pytest 单元测试用例：\n\n"
            f"代码内容：\n```python\n{code_content}\n```\n"
            "请直接给出完整的 pytest 测试代码。"
        )
        res = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )
        return res.choices[0].message.content

sub_agent_manager = SubAgentManager()
