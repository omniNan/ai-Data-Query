"""
backend/record_api.py — 聊天记录查询 API

路由：
  GET  /api/record/contacts          — 获取私聊联系人列表（按消息数排序）
  GET  /api/record/groups            — 获取群聊列表
  GET  /api/record/messages          — 获取指定会话的消息（分页）
  POST /api/record/chat              — AI 查询聊天记录（SSE 流式）
"""
import json
import sqlite3
import asyncio
import logging
from pathlib import Path
from typing import AsyncGenerator

import litellm
from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse

# 禁用 LiteLLM 的控制台输出，避免 I/O operation on closed file 错误
litellm.suppress_debug_info = True
litellm.set_verbose = False
litellm.drop_params = True

router = APIRouter(prefix="/api/record", tags=["record"])
logger = logging.getLogger(__name__)

DB_PATH = Path(__file__).parent.parent / "data" / "test.db"

# ── 内部：共享 RecordMCPClient（后台懒初始化）─────────────────
_record_client = None
_record_client_lock = asyncio.Lock()


async def _get_record_client():
    global _record_client
    if _record_client is not None and _record_client.session is not None:
        return _record_client
    async with _record_client_lock:
        if _record_client is None or _record_client.session is None:
            from backend.recordClient import RecordMCPClient
            client = RecordMCPClient()
            await client.connect()
            _record_client = client
    return _record_client


async def _init_record_client_background():
    """后台初始化 Record MCP 连接，不阻塞 HTTP 服务启动。"""
    try:
        logger.info("🚀 正在后台连接 Record MCP 服务...")
        await _get_record_client()
        logger.info("✅ Record MCP 服务连接成功")
    except Exception as e:
        logger.error(f"❌ Record MCP 服务连接失败: {e}")


def _db_query(sql: str, params: tuple = ()) -> list[dict]:
    """直接查询 SQLite，返回字典列表（不经过 MCP，用于列表类快速接口）。"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.execute(sql, params)
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


# ── 联系人列表 ────────────────────────────────────────────────
@router.get("/contacts")
async def get_contacts(limit: int = Query(50, ge=1, le=200)):
    """获取私聊联系人列表，按消息数倒序。"""
    rows = _db_query(
        """SELECT friend_nickname, friend_id, app_name,
                  msgCount, time_begin, time_latest
           FROM statisticmsginfo
           ORDER BY msgCount DESC
           LIMIT ?""",
        (limit,),
    )
    # 格式化时间
    import datetime as dt
    def fmt(ms):
        if not ms:
            return ""
        try:
            return dt.datetime.fromtimestamp(int(ms) / 1000).strftime("%Y-%m-%d")
        except Exception:
            return ""

    result = [
        {
            "id": r["friend_id"],
            "name": r["friend_nickname"] or r["friend_id"],
            "app": r["app_name"],
            "msg_count": r["msgCount"],
            "last_time": fmt(r["time_latest"]),
            "first_time": fmt(r["time_begin"]),
        }
        for r in rows
    ]
    return {"code": 200, "data": result}


# ── 群聊列表 ──────────────────────────────────────────────────
@router.get("/groups")
async def get_groups(limit: int = Query(50, ge=1, le=200)):
    """获取群聊列表，按消息数倒序。"""
    rows = _db_query(
        """SELECT group_name, group_num, msgCount, time_begin, time_latest
           FROM statisticgroupmsginfo
           ORDER BY msgCount DESC
           LIMIT ?""",
        (limit,),
    )
    import datetime as dt
    def fmt(ms):
        if not ms:
            return ""
        try:
            return dt.datetime.fromtimestamp(int(ms) / 1000).strftime("%Y-%m-%d")
        except Exception:
            return ""

    result = [
        {
            "id": r["group_num"],
            "name": r["group_name"] or r["group_num"],
            "msg_count": r["msgCount"],
            "last_time": fmt(r["time_latest"]),
            "first_time": fmt(r["time_begin"]),
        }
        for r in rows
    ]
    return {"code": 200, "data": result}


# ── 消息分页（直接查询，不经 LLM）────────────────────────────
@router.get("/messages")
async def get_messages(
    chat_id: str = Query(..., description="friend_id 或 group_num"),
    chat_type: str = Query("private", description="private | group"),
    content_type: str = Query("", description="消息类型过滤，如 01 多个用逗号分隔"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    keyword: str = Query("", description="关键词搜索"),
):
    """直接分页获取指定会话的消息，不经 LLM，速度快。"""
    offset = (page - 1) * page_size

    if chat_type == "private":
        table = "PrivateMsgInfo"
        id_col = "friend_id"
        sender_col = "friend_nickname"
    else:
        table = "GroupMsgInfo"
        id_col = "group_num"
        sender_col = "friend_nickname"

    conditions = [
        f"{id_col} = ?",
        "(delete_status != '1' OR delete_status IS NULL)",
    ]
    params: list = [chat_id]

    if content_type:
        types = [t.strip() for t in content_type.split(",") if t.strip()]
        placeholders = ",".join("?" * len(types))
        conditions.append(f"content_type IN ({placeholders})")
        params.extend(types)

    if keyword:
        conditions.append("content LIKE ?")
        params.append(f"%{keyword}%")

    where = " AND ".join(conditions)

    # 总数
    count_sql = f"SELECT COUNT(*) FROM {table} WHERE {where}"
    total = _db_query(count_sql, tuple(params))[0]["COUNT(*)"]

    # 分页数据
    data_sql = f"""
        SELECT local_action, {sender_col} as sender_name,
               content, content_type,
               datetime(send_time/1000,'unixepoch','localtime') as send_time_str,
               delete_status
        FROM {table}
        WHERE {where}
        ORDER BY send_time ASC
        LIMIT ? OFFSET ?
    """
    params_data = tuple(params) + (page_size, offset)
    rows = _db_query(data_sql, params_data)

    # 类型统计（用于前端显示分类 tabs）
    stat_sql = f"""
        SELECT content_type, COUNT(*) as cnt
        FROM {table}
        WHERE {where}
        GROUP BY content_type
        ORDER BY cnt DESC
    """
    type_stats = _db_query(stat_sql, tuple(params))

    LABEL = {
        "01": "文本", "02": "图片", "03": "语音", "04": "名片",
        "05": "链接", "06": "通话", "07": "文件", "08": "红包",
        "09": "小程序", "10": "位置", "99": "系统",
    }

    direction_map = {"01": "in", "02": "out", "99": "system"}

    messages = [
        {
            "direction": direction_map.get(r["local_action"], "system"),
            "sender": r["sender_name"] or "",
            "content": r["content"] or "",
            "content_type": r["content_type"] or "01",
            "send_time": r["send_time_str"] or "",
            "deleted": r["delete_status"] == "1",
        }
        for r in rows
    ]

    return {
        "code": 200,
        "data": {
            "total": total,
            "page": page,
            "page_size": page_size,
            "messages": messages,
            "type_stats": [
                {
                    "content_type": s["content_type"],
                    "label": LABEL.get(s["content_type"], s["content_type"]),
                    "count": s["cnt"],
                }
                for s in type_stats
            ],
        },
    }


# ── AI 查询（SSE 流式）────────────────────────────────────────
@router.post("/chat")
async def record_chat(req: dict):
    """
    AI 自然语言查询聊天记录，SSE 流式返回。
    req: { "message": "...", "history": [...] }  // history 为可选多轮上下文
    """
    message = (req.get("message") or "").strip()
    history = req.get("history") or []  # [{"role":"user"|"assistant","content":"..."}]

    if not message:
        async def _err():
            yield 'data: {"type":"error","message":"消息不能为空"}\n\n'
        return StreamingResponse(_err(), media_type="text/event-stream")

    return StreamingResponse(
        _stream_record_chat(message, history),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


async def _stream_record_chat(
    query: str,
    history: list[dict],
) -> AsyncGenerator[str, None]:
    def sse(payload: dict) -> str:
        return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"

    try:
        client = await _get_record_client()
    except Exception as e:
        yield sse({"type": "error", "message": f"MCP 初始化失败：{e}"})
        return

    try:
        from backend.recordClient import RECORD_SYSTEM_PROMPT
        from backend.model_config import model_manager
        from backend.mcp_config import _build_model_name

        tools = await client.list_tools()

        # 获取当前选择的模型配置
        current_model_config = model_manager.get_current_config()
        if not current_model_config:
            yield sse({"type": "error", "message": "未配置模型"})
            return

        # 构建模型名称
        model_name = _build_model_name(
            current_model_config.provider,
            current_model_config.model
        )

        # 构造多轮上下文（最多保留最近 10 轮）
        recent_history = history[-20:] if len(history) > 20 else history
        messages = (
            [{"role": "system", "content": RECORD_SYSTEM_PROMPT}]
            + recent_history
            + [{"role": "user", "content": query}]
        )

        # 多轮工具调用循环
        while True:
            llm_response = litellm.completion(
                model=model_name,
                messages=messages,
                tools=tools,
                tool_choice="auto",
                api_key=current_model_config.api_key,
                api_base=current_model_config.base_url,
            )
            msg = llm_response.choices[0].message

            if not msg.tool_calls:
                final_answer = msg.content or ""
                break

            messages.append(msg)
            for tc in msg.tool_calls:
                tool_name = tc.function.name
                try:
                    tool_args = json.loads(tc.function.arguments)
                except Exception:
                    tool_args = {}

                yield sse({"type": "tool_start", "tool": tool_name, "args": tool_args})
                tool_result = await client.call_tool(tool_name, tool_args)
                yield sse({"type": "tool_result", "tool": tool_name, "result": tool_result[:800]})

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": tool_result,
                })

        # 尝试从回复中提取 JSON 结构化数据
        parsed = _extract_json_block(final_answer)

        yield sse({"type": "answer", "content": final_answer, "parsed": parsed})
        yield sse({"type": "done"})

    except Exception as e:
        yield sse({"type": "error", "message": str(e)})


def _extract_json_block(text: str) -> dict | None:
    """从 LLM 回复中提取 ```json ... ``` 代码块并解析。"""
    import re
    pattern = r"```json\s*([\s\S]*?)\s*```"
    match = re.search(pattern, text)
    if not match:
        return None
    try:
        data = json.loads(match.group(1))
        if isinstance(data, dict) and data.get("type") == "messages":
            return data
    except Exception:
        pass
    return None
