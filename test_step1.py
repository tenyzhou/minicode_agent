from core.query_loop import QueryLoopEngine

if __name__ == "__main__":
    # 实例化引擎（自动从 config/settings.py -> .env 加载 Key 和配置）
    engine = QueryLoopEngine()

    test_prompt = "请帮我看看当前目录下有哪些文件，如果存在 requirements.txt，把它的内容读出来告诉我。"

    final_response = engine.run(test_prompt)
    print("\n[结果汇报]:\n", final_response)
