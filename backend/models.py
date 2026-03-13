"""
Pydantic 数据模型定义
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None  # 可选的会话 ID，不传则新建会话


class ToolCallInfo(BaseModel):
    tool_name: str
    tool_args: dict
    tool_result: str


class ChatMessage(BaseModel):
    role: str           # "user" | "assistant"
    content: str
    timestamp: datetime
    tool_calls: Optional[List[ToolCallInfo]] = None


class ChatSession(BaseModel):
    session_id: str
    title: str          # 第一条用户消息作为标题
    created_at: datetime
    updated_at: datetime
    messages: List[ChatMessage] = []


class ApiResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: Optional[object] = None


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    tool_calls: List[ToolCallInfo] = []
