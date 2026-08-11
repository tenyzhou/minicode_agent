from enum import Enum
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
