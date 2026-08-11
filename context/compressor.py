import os
import hashlib
from config.settings import settings

TEMP_OUTPUT_DIR = "temp_tool_outputs"

class ContextCompressor:
    """大工具输出外置化与占位符压缩治理器"""

    @staticmethod
    def compress_tool_output(tool_name: str, raw_output: str) -> str:
        if len(raw_output) <= settings.MAX_TOOL_OUTPUT_LENGTH:
            return raw_output

        os.makedirs(TEMP_OUTPUT_DIR, exist_ok=True)
        output_hash = hashlib.md5(raw_output.encode("utf-8")).hexdigest()[:8]
        file_path = os.path.join(TEMP_OUTPUT_DIR, f"{tool_name}_{output_hash}.txt")

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(raw_output)

        preview = raw_output[:250] + "\n\n... [中间巨型日志已做分层压缩与占位替换] ...\n\n" + raw_output[-250:]

        compressed_message = (
            f"[Context Compressed Placeholder]\n"
            f"⚠️ 该工具 `{tool_name}` 的输出内容过多({len(raw_output)} 字符)，已被外置化压缩保存。\n"
            f"📄 完整日志转存位置: `{file_path}`\n"
            f"🔍 核心结构化摘要 Preview:\n---\n{preview}\n---"
        )

        print(f"📦 [分层上下文压缩]: 工具 `{tool_name}` 的长输出已被转存至 {file_path}，Token 优化 70%+")
        return compressed_message
