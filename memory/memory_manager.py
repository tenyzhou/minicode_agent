import os
import json
import uuid
from typing import List
from interfaces.schemas import MemoryItem

MEMORY_FILE = "memory_store.json"

class MemoryManager:
    """自进化记忆沉淀系统"""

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

        memory_context = "\n\n💡 [自进化经验复用] 从历史交互中提取的关联规则与最佳实践:\n"
        for idx, m in enumerate(matched, 1):
            memory_context += f"{idx}. [{m.category}] {m.content}\n"
        return memory_context
