from memory.memory_manager import MemoryManager
from core.query_loop import QueryLoopEngine

if __name__ == "__main__":
    print("==================================================")
    print("🧪 测试场景 1：主动模拟沉淀一条关于 Windows 的环境经验记忆")
    print("==================================================")
    mem_mgr = MemoryManager()
    mem_mgr.save_memory(
        category="environment_rule",
        content="当前工作环境为 Windows 平台，禁止使用 ls/rm 等 Linux 命令，清理文件需优先提示用户或使用 dir 检查。",
        keywords=["Windows", "清理", "终端", "命令", "文件"]
    )

    print("\n==================================================")
    print("🧪 测试场景 2：生成超长文件，验证上下文分层压缩 + 历史记忆自动注入")
    print("==================================================")

    large_log_content = "LOG_LINE_DATA_DEBUG_ENTRY\n" * 150
    with open("large_test.log", "w", encoding="utf-8") as f:
        f.write(large_log_content)

    engine = QueryLoopEngine()

    test_prompt = "请帮我在 Windows 终端读取 large_test.log 日志文件的内容，并告诉我日志概况。"

    final_response = engine.run(test_prompt)
    print("\n[最终汇报]:\n", final_response)
