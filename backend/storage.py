"""
对话历史存储（内存 + JSON 文件持久化）
"""
import json
import uuid
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
from .models import ChatSession, ChatMessage, ToolCallInfo

HISTORY_FILE = Path(__file__).parent.parent / "llm_outputs" / "chat_history.json"


def _load() -> Dict[str, dict]:
    if HISTORY_FILE.exists():
        try:
            return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def _save(data: Dict[str, dict]):
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    HISTORY_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )


# 内存缓存
_store: Dict[str, dict] = _load()


def create_session(first_message: str) -> ChatSession:
    session_id = str(uuid.uuid4())
    now = datetime.now()
    title = first_message[:30] + ("..." if len(first_message) > 30 else "")
    session = ChatSession(
        session_id=session_id,
        title=title,
        created_at=now,
        updated_at=now,
        messages=[],
    )
    _store[session_id] = session.model_dump()
    _save(_store)
    return session


def get_session(session_id: str) -> Optional[ChatSession]:
    raw = _store.get(session_id)
    if not raw:
        return None
    return ChatSession(**raw)


def get_all_sessions() -> List[ChatSession]:
    sessions = [ChatSession(**v) for v in _store.values()]
    sessions.sort(key=lambda s: s.updated_at, reverse=True)
    return sessions


def append_message(
    session_id: str,
    role: str,
    content: str,
    tool_calls: Optional[List[ToolCallInfo]] = None,
) -> ChatSession:
    raw = _store[session_id]
    session = ChatSession(**raw)
    msg = ChatMessage(
        role=role,
        content=content,
        timestamp=datetime.now(),
        tool_calls=tool_calls,
    )
    session.messages.append(msg)
    session.updated_at = datetime.now()
    _store[session_id] = session.model_dump()
    _save(_store)
    return session


def delete_session(session_id: str) -> bool:
    if session_id in _store:
        del _store[session_id]
        _save(_store)
        return True
    return False
