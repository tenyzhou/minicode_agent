from core.query_loop import QueryLoopEngine

if __name__ == "__main__":
    print("==================================================")
    print("🧪 终极场景：派发中心化多 Agent 团队对项目中的 `security/guardrail.py` 进行全面代码 Review")
    print("==================================================")

    engine = QueryLoopEngine()

    review_prompt = "请帮我启动多 Agent 团队对 `security/guardrail.py` 代码文件进行全面的代码审查、重构评估与单测补充。"

    final_response = engine.run(review_prompt)
    print("\n[终极评审报告]:\n", final_response)
