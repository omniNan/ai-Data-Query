"""
recordClient.py — 聊天记录查询专用 MCP 客户端

与 client.py 的区别：
  - 只连接 sqlite MCP server（聊天记录查询不需要文件系统/代码沙箱）
  - 系统提示词专注于「定位聊天消息、按类型分类展示」
  - 返回结构化 JSON 消息列表，前端直接渲染为气泡界面
"""

import json
import os
import re
import sys
from contextlib import AsyncExitStack
from pathlib import Path
from typing import Optional

if sys.platform == "win32":
    import io
    try:
        if hasattr(sys.stdout, "buffer") and not sys.stdout.closed:
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        if hasattr(sys.stderr, "buffer") and not sys.stderr.closed:
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    except (ValueError, AttributeError):
        # 在多进程环境下，stdout/stderr 可能已关闭，忽略错误
        pass

import litellm
from dotenv import load_dotenv, dotenv_values
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()

WORKSPACE = Path(__file__).parent.parent  # 指向项目根目录
MCP_JSON  = WORKSPACE / ".vscode" / "mcp.json"

litellm.drop_params = True

# ── 消息类型映射 ──────────────────────────────────────────────
CONTENT_TYPE_LABEL = {
    "01": "文本",
    "02": "图片",
    "03": "语音",
    "04": "名片",
    "05": "链接/文章",
    "06": "通话",
    "07": "文件",
    "08": "红包/转账",
    "09": "小程序",
    "10": "位置",
    "99": "系统通知",
}


def _build_model_name(provider: str, model: str) -> str:
    provider = (provider or "").lower().strip()
    if "/" in model:
        return model
    prefix_map = {
        "deepseek":   "deepseek",
        "claude":     "anthropic",
        "anthropic":  "anthropic",
        "gemini":     "gemini",
        "openrouter": "openrouter",
        "ollama":     "ollama",
        "azure":      "azure",
        "openai":     "openai",  # OpenAI 兼容接口（包括 New API 网关）
        "qwen":       "openai",  # 千问使用 OpenAI 兼容接口
        "tongyi":     "openai",  # 通义千问别名
    }
    prefix = prefix_map.get(provider)
    return f"{prefix}/{model}" if prefix else model


class RecordMCPClient:
    """聊天记录查询专用 MCP 客户端，只连接 sqlite 服务。"""

    def __init__(self):
        self.exit_stack = AsyncExitStack()

        api_key   = os.getenv("LLM_API_KEY")
        base_url  = os.getenv("LLM_BASE_URL")
        provider  = os.getenv("LLM_PROVIDER", "openai")
        raw_model = os.getenv("LLM_MODEL", "gpt-4o")

        if not api_key:
            raise ValueError("未找到 API Key，请在 .env 文件中设置 LLM_API_KEY")

        self.model    = _build_model_name(provider, raw_model)
        self.api_key  = api_key
        self.api_base = base_url if base_url else None

        os.environ["OPENAI_API_KEY"]    = api_key
        os.environ["ANTHROPIC_API_KEY"] = api_key
        os.environ["DEEPSEEK_API_KEY"]  = api_key
        if base_url:
            os.environ["OPENAI_BASE_URL"] = base_url

        self.session: Optional[ClientSession] = None
        self._tools_cache: Optional[list[dict]] = None

    async def connect(self):
        """只连接 sqlite MCP server。"""
        raw = MCP_JSON.read_text(encoding="utf-8")
        raw = re.sub(r"//[^\n]*", "", raw)
        config = json.loads(raw)
        servers = config.get("servers", {})

        if "sqlite" not in servers:
            raise RuntimeError("mcp.json 中未找到 sqlite 服务配置")

        srv = servers["sqlite"]
        command = srv["command"]
        args = srv.get("args", [])

        env = dict(os.environ)
        env_file = srv.get("envFile", "").replace("${workspaceFolder}", str(WORKSPACE))
        if env_file and Path(env_file).exists():
            env.update(dotenv_values(env_file))

        def expand(s: str) -> str:
            s = s.replace("${workspaceFolder}", str(WORKSPACE))
            s = re.sub(r"\$\{env:([^}]+)\}", lambda m: env.get(m.group(1), m.group(0)), s)
            return s

        command = expand(command)
        args = [expand(a) for a in args]

        server_params = StdioServerParameters(command=command, args=args, env=env)
        stdio_transport = await self.exit_stack.enter_async_context(stdio_client(server_params))
        stdio, write = stdio_transport
        self.session = await self.exit_stack.enter_async_context(ClientSession(stdio, write))
        await self.session.initialize()

        # 使用 logging 而不是 print，避免多进程环境下的 I/O 错误
        import logging
        logger = logging.getLogger(__name__)
        logger.info("✅ RecordMCPClient: sqlite 连接成功")

    async def list_tools(self) -> list[dict]:
        if self._tools_cache is not None:
            return self._tools_cache
        resp = await self.session.list_tools()
        tools = []
        for t in resp.tools:
            desc = (t.description or "").replace("\n", " ").strip()
            tools.append({
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": desc,
                    "parameters": t.inputSchema if hasattr(t, "inputSchema") else {},
                },
            })
        self._tools_cache = tools
        return tools

    async def call_tool(self, tool_name: str, tool_args: dict) -> str:
        result = await self.session.call_tool(tool_name, tool_args)
        parts = []
        for c in result.content:
            if hasattr(c, "text"):
                parts.append(c.text)
            else:
                parts.append(str(c))
        return "\n".join(parts)

    async def close(self):
        await self.exit_stack.aclose()


# ── 系统提示词 ─────────────────────────────────────────────────
RECORD_SYSTEM_PROMPT = """你是一个专业的聊天记录检索与分析助手，负责从 SQLite 数据库中精准定位、检索并分类展示聊天消息。

## 数据库核心表说明

### PrivateMsgInfo（私聊消息）
关键字段：
- friend_nickname：对方昵称
- friend_id：对方账号ID
- regis_nickname：本机用户昵称（即"朴現汰"，wxid_cbmi972i2u7s12）
- local_action：'01'=对方发出，'02'=本机发出，'99'=系统消息
- content_type：消息类型（见下方类型表）
- content：消息正文
- send_time：发送时间（毫秒时间戳），转换：datetime(send_time/1000,'unixepoch','localtime')
- delete_status：'1'=已删除，其他=正常
- talk_id：会话ID

### GroupMsgInfo（群聊消息）
关键字段：
- group_name：群名称
- group_num：群ID（如 xxxxx@chatroom）
- friend_nickname：发言人昵称
- friend_id：发言人ID
- local_action：同上
- content_type、content、send_time、delete_status：同上

### statisticmsginfo（私聊汇总统计，用于快速获取会话列表）
- friend_nickname, friend_id, msgCount, time_begin, time_latest

### statisticgroupmsginfo（群聊汇总统计）
- group_name, group_num, msgCount, time_begin, time_latest

## 消息类型（content_type）
| 值  | 含义         |
|-----|--------------|
| 01  | 文本/表情    |
| 02  | 图片         |
| 03  | 语音         |
| 04  | 名片         |
| 05  | 链接/文章    |
| 06  | 通话记录     |
| 07  | 文件         |
| 08  | 红包/转账    |
| 09  | 小程序       |
| 10  | 位置         |
| 99  | 系统通知     |

## 工作规则

1. 优先用 statisticmsginfo / statisticgroupmsginfo 获取会话列表，不要全表扫描
2. 时间过滤：send_time 是毫秒时间戳，示例：send_time BETWEEN 1609459200000 AND 1640995200000
3. 分页：默认最多返回 100 条消息，用 LIMIT + OFFSET
4. 删除过滤：默认加 AND (delete_status != '1' OR delete_status IS NULL)
5. 类型分类：用户要求分类时，先用 SELECT content_type, COUNT(*) 统计，再按类型分别查询
6. 关键词搜索：用 content LIKE '%关键词%'

## 输出格式要求（必须严格遵守！）

当用户要求查看、检索、展示聊天记录时，必须在最终回复中包含以下 JSON 代码块：

```json
{
  "type": "messages",
  "contact_name": "对方昵称（群聊填群名）",
  "contact_id": "对方ID",
  "chat_type": "private",
  "total": 100,
  "query_desc": "本次查询的简要说明",
  "categories": [
    {
      "label": "文本",
      "content_type": "01",
      "count": 50,
      "messages": [
        {
          "direction": "in",
          "sender": "发送者昵称",
          "content": "消息内容",
          "content_type": "01",
          "send_time": "2024-01-15 14:23:45",
          "deleted": false
        }
      ]
    }
  ]
}
```

字段说明：
- direction：local_action='01'→'in'（左侧），'02'→'out'（右侧绿色），其他→'system'（居中灰色）
- 如只查特定类型，categories 只包含该类型
- 消息过多（>200条）时，取最新的100条，在 query_desc 中说明
- 纯统计问题（如"共有多少条"）可直接用自然语言回答，无需 JSON

重要：JSON 必须是合法格式，不要在 JSON 中加注释。
"""
