"""
FastAPI 后端入口
提供以下接口：
  POST   /api/chat             — 发送消息（支持 SSE 流式 & 普通 JSON）
  GET    /api/history          — 获取所有会话列表
  GET    /api/history/{id}     — 获取单个会话详情（含消息）
  DELETE /api/history/{id}     — 删除某个会话
  GET    /api/health           — 健康检查
"""
import asyncio
import json
import os
import re
import sys
from pathlib import Path
from datetime import datetime
from typing import AsyncGenerator

import litellm
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager

# 加载根目录 .env
load_dotenv(Path(__file__).parent.parent / ".env")

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.models import ChatRequest, ApiResponse, ChatResponse, ToolCallInfo
from backend import storage
from backend.mcp_manager import get_client, shutdown_client
from backend.db_schema import get_schema_prompt


# ── 应用生命周期 ──────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时预连接 MCP
    print("🚀 正在连接 MCP 服务...")
    try:
        await get_client()
        print("✅ MCP 服务连接成功")
    except Exception as e:
        print(f"❌ MCP 服务连接失败: {e}")
    yield
    # 关闭时清理
    await shutdown_client()
    print("👋 MCP 服务已关闭")


app = FastAPI(
    title="ChatBI SQLite API",
    description="智能数据对话系统后端 API",
    version="1.0.0",
    lifespan=lifespan,
)

# 允许前端跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── 工具调用处理 ──────────────────────────────────────────────
async def _process_with_streaming(
    query: str,
    session_id: str,
) -> AsyncGenerator[str, None]:
    """
    执行多轮工具调用，以 SSE 格式逐步推送进度：
      data: {"type":"tool_start","tool":"...","args":{...}}
      data: {"type":"tool_result","tool":"...","result":"..."}
      data: {"type":"answer","content":"..."}
      data: {"type":"done","session_id":"..."}
      data: {"type":"error","message":"..."}
    """
    client = await get_client()

    def sse(payload: dict) -> str:
        return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"

    try:
        response = await client.session.list_tools()
        available_tools = [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.inputSchema,
                },
            }
            for t in response.tools
        ]

        # ── System Prompt：内嵌完整数据库结构文档 ──────────────────
        schema_doc = get_schema_prompt()
        system_prompt = f"""你是一个专业的数字取证数据分析助手，精通以下 SQLite 数据库的完整结构。

## 数据库表结构说明
{schema_doc}

## 可用 MCP 工具
- query_db(sql)：执行 SELECT 语句查询数据，最多返回 200 行
- list_tables：列出所有表名（通常不需要，因为你已知道所有表）
- describe_table(table_name)：查看某张表的列结构（有疑问时才调用）

## 工作规则
1. 根据用户问题，直接参照上方文档定位相关表和字段，构造精准的 SQL 语句
2. 时间字段类型为 bigint，存储毫秒级时间戳，转换时使用：datetime(字段名/1000, 'unixepoch', 'localtime')
3. delete_status 字段：'0' 或 NULL 表示正常数据，'1' 表示已删除；查询时默认过滤已删除记录（WHERE delete_status != '1' 或 WHERE (delete_status IS NULL OR delete_status = '0')）
4. 只执行 SELECT 查询，禁止任何写操作（INSERT/UPDATE/DELETE/DROP 等）
5. 回答使用中文，返回 Markdown 格式；数据量较大时进行汇总统计后再展示
6. 若 SQL 查询无结果，尝试去掉过滤条件后重试，并如实告知用户

请直接根据上方文档构造查询，无需先调用 list_tables 探索表结构。"""

        # ── 多轮对话上下文：从历史记录中还原 messages ──────────────
        session = storage.get_session(session_id)
        history_messages: list[dict] = []
        if session and session.messages:
            # 取最近 N 轮（避免 context 过长），跳过本次刚追加的用户消息（最后一条）
            recent = session.messages[:-1]  # 排除本次用户消息（main 路由里已 append）
            # 保留最近 20 条（10轮对话）
            recent = recent[-20:]
            for m in recent:
                if m.role == "user":
                    history_messages.append({"role": "user", "content": m.content})
                elif m.role == "assistant":
                    # 只保留最终文字回答，不重播工具调用过程（避免格式问题）
                    if m.content:
                        history_messages.append({"role": "assistant", "content": m.content})

        messages = (
            [{"role": "system", "content": system_prompt}]
            + history_messages
            + [{"role": "user", "content": query}]
        )

        tool_calls_log: list[ToolCallInfo] = []

        # ── 多轮工具调用循环 ──────────────────────────────────────
        while True:
            llm_response = litellm.completion(
                model=client.model,
                messages=messages,
                tools=available_tools,
                tool_choice="auto",
                api_key=client.api_key,
                api_base=client.api_base,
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

                # 推送工具调用开始
                yield sse({"type": "tool_start", "tool": tool_name, "args": tool_args})

                result = await client.session.call_tool(tool_name, tool_args)
                tool_result_text = result.content[0].text if result.content else ""

                # 推送工具结果
                yield sse({"type": "tool_result", "tool": tool_name, "result": tool_result_text[:500]})

                tool_calls_log.append(
                    ToolCallInfo(
                        tool_name=tool_name,
                        tool_args=tool_args,
                        tool_result=tool_result_text,
                    )
                )

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": tool_result_text,
                })

        # 保存到历史
        storage.append_message(session_id, "assistant", final_answer, tool_calls_log)

        yield sse({"type": "answer", "content": final_answer})
        yield sse({"type": "done", "session_id": session_id})

    except Exception as e:
        yield sse({"type": "error", "message": str(e)})


# ── 路由 ─────────────────────────────────────────────────────

@app.get("/api/health")
async def health():
    return {"code": 200, "message": "ok", "data": {"status": "running"}}


@app.post("/api/chat")
async def chat(req: ChatRequest):
    """
    发送消息。
    - 若不传 session_id 则自动新建会话
    - 返回 SSE 流式响应，Content-Type: text/event-stream
    """
    message = req.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="消息不能为空")

    # 获取或创建会话
    if req.session_id:
        session = storage.get_session(req.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="会话不存在")
    else:
        session = storage.create_session(message)

    # 记录用户消息
    storage.append_message(session.session_id, "user", message)

    return StreamingResponse(
        _process_with_streaming(message, session.session_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "X-Session-Id": session.session_id,
        },
    )


@app.get("/api/history")
async def get_history():
    """获取所有会话列表（不含消息内容，只有元信息）"""
    sessions = storage.get_all_sessions()
    data = [
        {
            "session_id": s.session_id,
            "title": s.title,
            "created_at": s.created_at.isoformat(),
            "updated_at": s.updated_at.isoformat(),
            "message_count": len(s.messages),
        }
        for s in sessions
    ]
    return {"code": 200, "message": "success", "data": data}


@app.get("/api/history/{session_id}")
async def get_session_detail(session_id: str):
    """获取单个会话的完整消息记录"""
    session = storage.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    return {"code": 200, "message": "success", "data": session.model_dump()}


@app.delete("/api/history/{session_id}")
async def delete_session(session_id: str):
    """删除指定会话"""
    ok = storage.delete_session(session_id)
    if not ok:
        raise HTTPException(status_code=404, detail="会话不存在")
    return {"code": 200, "message": "删除成功", "data": None}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
