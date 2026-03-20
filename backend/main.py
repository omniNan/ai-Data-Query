"""
FastAPI 后端入口
提供以下接口：
  POST   /api/chat             — 发送消息（SSE 流式）
  GET    /api/history          — 获取所有会话列表
  GET    /api/history/{id}     — 获取单个会话详情（含消息）
  DELETE /api/history/{id}     — 删除某个会话
  GET    /api/health           — 健康检查
"""
import json
import sys
import asyncio
import logging
from pathlib import Path
from typing import AsyncGenerator

import litellm
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager

load_dotenv(Path(__file__).parent.parent / ".env")

# 禁用 LiteLLM 的控制台输出，避免 I/O operation on closed file 错误
litellm.suppress_debug_info = True
litellm.set_verbose = False
litellm.drop_params = True
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.models import ChatRequest, ToolCallInfo
from backend import storage
from backend.mcp_manager import get_client, shutdown_client
from backend.db_schema import get_schema_prompt
from backend.record_api import router as record_router, _init_record_client_background
from backend.model_config import model_manager

# 配置日志
logger = logging.getLogger(__name__)


# ── 应用生命周期 ──────────────────────────────────────────────
async def _init_mcp_background():
    """后台初始化 MCP 连接，不阻塞 HTTP 服务启动。"""
    try:
        logger.info("🚀 正在后台连接 MCP 服务...")
        await get_client()
        logger.info("✅ MCP 服务连接成功")
    except Exception as e:
        logger.error(f"❌ MCP 服务连接失败: {e}", exc_info=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 后台启动两个 MCP 初始化，HTTP 接口立即可用
    asyncio.create_task(_init_mcp_background())
    asyncio.create_task(_init_record_client_background())
    yield
    await shutdown_client()
    logger.info("👋 MCP 服务已关闭")


app = FastAPI(
    title="ChatBI SQLite API",
    description="智能数据对话系统后端 API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(record_router)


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
    from backend.mcp_manager import _client as _current_client

    def sse(payload: dict) -> str:
        return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"

    # MCP 尚未就绪时快速报错，不阻塞
    if _current_client is None or not _current_client.sessions:
        yield sse({"type": "error", "message": "MCP 服务正在初始化，请稍候几秒后重试"})
        return

    client = await get_client()

    try:
        available_tools = await client.list_all_tools()

        # ── System Prompt：内嵌完整数据库结构文档 ──────────────
        schema_doc = get_schema_prompt()
        system_prompt = f"""你是一个专业的数字取证数据分析助手，精通以下 SQLite 数据库的完整结构。

## 数据库表结构说明
{schema_doc}

## 可用 MCP 工具

### [sqlite] 数据库查询
- read_query(query)：执行 SELECT 语句，最多返回 200 行
- list_tables()：列出所有表名（已有文档，通常不需要）
- describe_table(table_name)：查看表的列结构（有疑问时才调用）

### [filesystem] 文件系统（允许访问 data/ 和 llm_outputs/ 目录）
- read_file(path)：读取本地文件完整内容
- write_file(path, content)：创建或覆盖写入文件（导出报告到 llm_outputs/ 目录）
- list_directory(path)：列出目录下的文件和子目录

### [code-runner] Python 代码沙箱
- execute_python(code)：在本地安全沙箱中执行 Python 代码，返回 stdout 输出
  - 用途：复杂统计分析、时间线排序、金额汇总计算、生成 Markdown/CSV 表格
  - 可用标准库：json / csv / datetime / collections / statistics / math / re 等
  - 限制：无网络、无文件系统、无数据库，输出 ≤ 10000 字符

## 工作规则
1. 根据用户问题，直接参照上方文档定位相关表和字段，构造精准的 SQL 语句
2. 时间字段类型为 bigint，存储毫秒级时间戳，转换方式：datetime(字段名/1000, 'unixepoch', 'localtime')
3. delete_status：'0' 或 NULL 表示正常，'1' 表示已删除；查询时默认加 WHERE delete_status != '1'
4. 只执行 SELECT（read_query），禁止任何写操作（write_query / INSERT / UPDATE / DELETE / DROP）
5. 需要复杂统计时，先 read_query 取数据，再 execute_python 处理
6. 需要导出报告时，用 write_file 保存到 llm_outputs/ 目录，并告知用户完整路径
7. 回答使用中文，Markdown 格式；数据量大时先汇总统计再展示，避免全量列举
8. SQL 无结果时，尝试去掉 delete_status 过滤条件重试，并如实告知用户
9. 【重要】回答时绝对不要提及任何数据库表名（如 mm_message、contact 等），只描述数据内容和分析结论；如需说明数据来源，用"聊天记录""联系人""通话记录"等业务语言代替表名

请直接根据上方文档构造查询，无需先调用 list_tables 探索表结构。"""

        # ── 多轮对话上下文 ──────────────────────────────────────
        session = storage.get_session(session_id)
        history_messages: list[dict] = []
        if session and session.messages:
            recent = session.messages[:-1]   # 排除本次刚追加的用户消息
            recent = recent[-20:]            # 保留最近 20 条（约 10 轮）
            for m in recent:
                if m.role == "user":
                    history_messages.append({"role": "user", "content": m.content})
                elif m.role == "assistant" and m.content:
                    history_messages.append({"role": "assistant", "content": m.content})

        messages = (
            [{"role": "system", "content": system_prompt}]
            + history_messages
            + [{"role": "user", "content": query}]
        )

        tool_calls_log: list[ToolCallInfo] = []

        # 获取当前选择的模型配置
        current_model_config = model_manager.get_current_config()
        if not current_model_config:
            yield sse({"type": "error", "message": "未配置模型"})
            return

        # 构建模型名称
        from backend.mcp_config import _build_model_name
        model_name = _build_model_name(
            current_model_config.provider,
            current_model_config.model
        )

        # ── 多轮工具调用循环 ────────────────────────────────────
        while True:
            llm_response = litellm.completion(
                model=model_name,
                messages=messages,
                tools=available_tools,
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

                # 通过路由表找到对应服务器执行工具
                tool_result_text = await client.call_tool(tool_name, tool_args)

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

        storage.append_message(session_id, "assistant", final_answer, tool_calls_log)

        yield sse({"type": "answer", "content": final_answer})
        yield sse({"type": "done", "session_id": session_id})

    except Exception as e:
        yield sse({"type": "error", "message": str(e)})


# ── 路由 ─────────────────────────────────────────────────────

@app.get("/api/health")
async def health():
    from backend.mcp_manager import _client as _current_client
    mcp_ready = _current_client is not None and bool(_current_client.sessions)
    return {
        "code": 200,
        "message": "ok",
        "data": {
            "status": "running",
            "mcp_ready": mcp_ready,
            "mcp_servers": list(_current_client.sessions.keys()) if mcp_ready else [],
        },
    }


@app.post("/api/chat")
async def chat(req: ChatRequest):
    """发送消息，返回 SSE 流式响应。不传 session_id 则自动新建会话。"""
    message = req.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="消息不能为空")

    if req.session_id:
        session = storage.get_session(req.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="会话不存在")
    else:
        session = storage.create_session(message)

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
    """获取所有会话列表（不含消息内容）"""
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


# ── 模型管理 API ──────────────────────────────────────────────

@app.get("/api/models")
async def get_models():
    """获取所有可用模型列表"""
    models = model_manager.get_all_models()
    current_id = model_manager.get_current_model_id()
    return {
        "code": 200,
        "message": "success",
        "data": {
            "models": models,
            "current": current_id,
        },
    }


@app.post("/api/models/switch")
async def switch_model(request: dict):
    """切换当前使用的模型"""
    model_id = request.get("model_id")
    if not model_id:
        raise HTTPException(status_code=400, detail="缺少 model_id 参数")

    success = model_manager.set_current_model(model_id)
    if not success:
        raise HTTPException(status_code=404, detail="模型不存在")

    return {
        "code": 200,
        "message": "切换成功",
        "data": {"current": model_id},
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
