"""
MCP 多服务器客户端
架构：
  .vscode/mcp.json ── MCP 服务配置（可配置多个 server）
  backend/mcp_config.py ── 并发启动所有 MCP 服务，汇总工具，LLM 统一调用

MCP 服务说明（本地 / 远程）：
  ✅ sqlite       — mcp-server-sqlite      本地，uvx 运行，查询 SQLite 数据库
  ✅ filesystem   — mcp-server-filesystem  本地，uvx 运行，读写本地文件
  ✅ code-runner  — mcp-server-code-runner 本地，uvx 运行，执行 Python 代码做统计分析
  ⚠️ local-rag   — mcp-local-rag          需要 Embedding 模型（本地需 Ollama，或远程 API），默认禁用

运行方式：
    python -m backend.mcp_config
"""

import asyncio
import os
import sys
import json
from pathlib import Path
from typing import Optional
from contextlib import AsyncExitStack
from datetime import datetime
import re

# Windows GBK 终端：强制 stdout/stderr 使用 UTF-8，避免 emoji 打印报错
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

WORKSPACE = Path(__file__).parent.parent  # 项目根目录
MCP_JSON  = WORKSPACE / ".vscode" / "mcp.json"

# ── LiteLLM 全局配置 ──────────────────────────────────────────
litellm.drop_params = True


def _safe_print(msg: str):
    """Windows GBK 终端安全打印：emoji 降级为 ASCII。"""
    try:
        # 检查 stdout 是否可用
        if hasattr(sys.stdout, 'closed') and sys.stdout.closed:
            return
        if not hasattr(sys.stdout, 'write'):
            return
        print(msg)
    except (UnicodeEncodeError, ValueError, AttributeError, OSError) as e:
        # 尝试使用 ASCII 降级
        try:
            if hasattr(sys.stdout, 'closed') and sys.stdout.closed:
                return
            fallback = msg.encode("ascii", errors="replace").decode("ascii")
            print(fallback)
        except Exception:
            # 完全失败时使用 logging
            try:
                import logging
                logging.getLogger(__name__).info(msg)
            except Exception:
                # 最后的防线：完全忽略
                pass


def _build_model_name(provider: str, model: str) -> str:
    """根据 provider 自动拼装 LiteLLM 的 model 字符串。"""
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


class MCPClient:

    def __init__(self):
        self.exit_stack = AsyncExitStack()

        api_key   = os.getenv("LLM_API_KEY")
        base_url  = os.getenv("LLM_BASE_URL")
        provider  = os.getenv("LLM_PROVIDER", "openai")
        raw_model = os.getenv("LLM_MODEL", "gpt-4o")

        if not api_key:
            raise ValueError("❌ 未找到 API Key，请在 .env 文件中设置 LLM_API_KEY")

        self.model    = _build_model_name(provider, raw_model)
        self.api_key  = api_key
        self.api_base = base_url if base_url else None

        os.environ["OPENAI_API_KEY"]    = api_key
        os.environ["ANTHROPIC_API_KEY"] = api_key
        os.environ["GEMINI_API_KEY"]    = api_key
        os.environ["DEEPSEEK_API_KEY"]  = api_key
        if base_url:
            os.environ["OPENAI_BASE_URL"] = base_url

        # 多服务器：{ server_name: ClientSession }
        self.sessions: dict[str, ClientSession] = {}
        # 工具名 → 所属服务名 的路由表
        self._tool_server: dict[str, str] = {}
        # 兼容旧代码：指向第一个成功连接的 session
        self.session: Optional[ClientSession] = None

    # ── 多服务器连接 ────────────────────────────────────────────

    async def connect_from_mcp_json(self, server_name: str = None):
        """
        读取 .vscode/mcp.json，连接所有未禁用的服务器（或指定 server_name）。
        每个服务器独立启动子进程，工具名汇总到统一路由表。
        """
        raw = MCP_JSON.read_text(encoding="utf-8")
        raw = re.sub(r"//[^\n]*", "", raw)
        config = json.loads(raw)

        servers: dict = config.get("servers") or config.get("mcp", {}).get("servers", {})
        if not servers:
            raise ValueError(f"mcp.json 中未找到 servers 配置：{MCP_JSON}")

        targets = {server_name: servers[server_name]} if server_name else servers

        for name, srv in targets.items():
            if srv.get("disabled", False):
                _safe_print(f"⏭  跳过已禁用服务：{name}")
                continue
            try:
                await self._connect_one(name, srv)
            except Exception as e:
                _safe_print(f"⚠️  服务 [{name}] 连接失败，已跳过：{e}")

        if not self.sessions:
            raise RuntimeError("所有 MCP 服务均连接失败，请检查 mcp.json 配置")

        self.session = next(iter(self.sessions.values()))

    async def _connect_one(self, name: str, srv: dict):
        """连接单个 MCP 服务器并注册其工具到路由表。"""
        command = srv["command"]
        args    = srv.get("args", [])

        env = dict(os.environ)
        env_file = srv.get("envFile", "")
        if env_file:
            env_file = env_file.replace("${workspaceFolder}", str(WORKSPACE))
            env_path = Path(env_file)
            if env_path.exists():
                env.update(dotenv_values(env_path))

        workspace_str = str(WORKSPACE)

        # 替换字符串中的 ${workspaceFolder} 和 ${env:VAR} 占位符
        def expand(s: str) -> str:
            # 先替换 ${workspaceFolder}
            s = s.replace("${workspaceFolder}", workspace_str)
            # 再替换 ${env:VAR}
            s = re.sub(
                r"\$\{env:([^}]+)\}",
                lambda m: env.get(m.group(1), m.group(0)),
                s,
            )
            return s

        # command 和 args 都需要展开占位符
        command = expand(command)
        args = [expand(a) for a in args]

        _safe_print(f"\n📦 连接 MCP 服务：{name}")
        _safe_print(f"   命令：{command} {' '.join(args)}")

        # 在多进程环境下，重定向 stdout/stderr 到 devnull 避免 I/O 错误
        import logging
        logger = logging.getLogger(__name__)

        try:
            server_params = StdioServerParameters(command=command, args=args, env=env)
            stdio_transport = await self.exit_stack.enter_async_context(
                stdio_client(server_params)
            )
            stdio, write = stdio_transport
            session = await self.exit_stack.enter_async_context(
                ClientSession(stdio, write)
            )
            await session.initialize()

            response   = await session.list_tools()
            tool_names = [t.name for t in response.tools]
            _safe_print(f"   ✅ 工具列表：{tool_names}")

            self.sessions[name] = session
            for t in tool_names:
                self._tool_server[t] = name
        except Exception as e:
            # 使用 logging 而不是 print，避免 I/O 错误
            logger.error(f"连接 MCP 服务 [{name}] 失败: {e}", exc_info=True)
            raise

    # ── 工具汇总 & 调用 ─────────────────────────────────────────

    def _sanitize_schema(self, schema: dict) -> dict:
        """清理 MCP schema，确保兼容 OpenAI API（JSON Schema draft 2020-12）"""
        if not schema or not isinstance(schema, dict):
            return {"type": "object", "properties": {}}

        # 需要移除的字段（可能导致不兼容）
        remove_keys = {"$schema", "$id", "$ref", "$defs", "additionalProperties",
                       "$comment", "examples", "default"}

        def clean_recursive(obj):
            if not isinstance(obj, dict):
                return obj

            result = {}
            for key, value in obj.items():
                # 跳过不兼容的字段
                if key in remove_keys:
                    continue

                # 递归清理嵌套对象
                if isinstance(value, dict):
                    result[key] = clean_recursive(value)
                elif isinstance(value, list):
                    result[key] = [clean_recursive(item) if isinstance(item, dict) else item
                                   for item in value]
                else:
                    result[key] = value

            return result

        clean = clean_recursive(schema)

        # 确保有 type 字段
        if "type" not in clean:
            clean["type"] = "object"

        # 确保 object 类型有 properties
        if clean.get("type") == "object" and "properties" not in clean:
            clean["properties"] = {}

        return clean

    async def list_all_tools(self) -> list[dict]:
        """汇总所有服务器的工具，返回 LiteLLM 格式的 tools 列表。"""
        tools = []
        for name, session in self.sessions.items():
            resp = await session.list_tools()
            for t in resp.tools:
                # 将多行描述压缩为单行，避免 LLM 解析异常
                desc = (t.description or "").replace("\n", " ").strip()
                tools.append({
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": f"[{name}] {desc}",
                        "parameters": self._sanitize_schema(t.inputSchema),
                    },
                })
        return tools

    async def call_tool(self, tool_name: str, tool_args: dict) -> str:
        """根据路由表找到对应服务器调用工具，返回结果文本。"""
        server_name = self._tool_server.get(tool_name)
        if not server_name:
            return f"❌ 未知工具：{tool_name}"
        session = self.sessions[server_name]
        result  = await session.call_tool(tool_name, tool_args)
        return result.content[0].text if result.content else ""

    # ── 兼容旧接口（单服务器直接命令启动） ──────────────────────

    async def connect_to_server(self, command: str, args: list):
        """直接指定 command/args 启动 MCP 服务（兼容旧调用）。"""
        server_params = StdioServerParameters(command=command, args=args, env=None)
        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )
        self.stdio, self.write = stdio_transport
        self.session = await self.exit_stack.enter_async_context(
            ClientSession(self.stdio, self.write)
        )
        await self.session.initialize()
        response = await self.session.list_tools()
        print("\n✅ 已连接到服务器，支持以下工具:", [t.name for t in response.tools])

    # ── 交互式对话（命令行使用） ─────────────────────────────────

    async def process_query(self, query: str) -> str:
        """将自然语言问题发给 LLM，LLM 自动调用 MCP 工具完成任务。"""
        from backend.db_schema import get_schema_prompt
        schema_doc = get_schema_prompt()

        available_tools = await self.list_all_tools()

        system_prompt = f"""你是一个专业的数字取证数据分析助手，精通以下 SQLite 数据库的完整结构。

## 数据库表结构说明
{schema_doc}

## 可用 MCP 工具
- read_query(query)：[sqlite] 执行 SELECT 语句，最多 200 行
- list_tables()：[sqlite] 列出所有表名
- describe_table(table_name)：[sqlite] 查看表结构
- read_file(path)：[filesystem] 读取本地文件内容
- list_directory(path)：[filesystem] 列出目录下的文件
- write_file(path, content)：[filesystem] 写入文件（导出报告到 llm_outputs/）
- execute_python(code)：[code-runner] 执行 Python 代码进行统计分析

## 工作规则
1. 直接参照文档构造 SQL，无需先探索表结构
2. 时间字段为毫秒时间戳：datetime(字段/1000, 'unixepoch', 'localtime')
3. 默认过滤已删除数据：WHERE delete_status != '1'
4. 只执行 SELECT（read_query），禁止任何写操作
5. 复杂统计先 read_query 取数，再 execute_python 计算
6. 回答用中文，Markdown 格式"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query},
        ]

        while True:
            llm_response = litellm.completion(
                model=self.model,
                messages=messages,
                tools=available_tools,
                tool_choice="auto",
                api_key=self.api_key,
                api_base=self.api_base,
            )
            msg = llm_response.choices[0].message

            if not msg.tool_calls:
                final_output = msg.content or ""
                break

            messages.append(msg)
            for tc in msg.tool_calls:
                tool_name = tc.function.name
                try:
                    tool_args = json.loads(tc.function.arguments)
                except Exception:
                    tool_args = {}

                print(f"\n🔧 调用工具：{tool_name}，参数：{tool_args}")
                tool_result_text = await self.call_tool(tool_name, tool_args)
                print(f"✅ 工具返回：{tool_result_text[:300]}")

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": tool_result_text,
                })

        # 保存对话记录到本地文件
        output_dir = "./llm_outputs"
        os.makedirs(output_dir, exist_ok=True)
        timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_query = re.sub(r'[\\/:*?"<>|]', "", query.strip())[:40]
        file_path  = os.path.join(output_dir, f"{safe_query}_{timestamp}.txt")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(f"🗣 用户提问：{query}\n\n🤖 模型回复：\n{final_output}\n")
        print(f"📄 对话记录已保存：{file_path}")

        return final_output

    async def chat_loop(self):
        """交互式对话循环，输入 quit 退出。"""
        print("\n🤖 MCP 多服务客户端已启动！输入 'quit' 退出")
        while True:
            try:
                query = input("\n你: ").strip()
                if not query:
                    continue
                if query.lower() == "quit":
                    break
                response = await self.process_query(query)
                print(f"\n🤖 AI: {response}")
            except EOFError:
                print("\n👋 输入流结束，客户端退出。")
                break
            except KeyboardInterrupt:
                print("\n👋 已中断，客户端退出。")
                break
            except Exception as e:
                print(f"\n⚠️ 发生错误: {e}")
                if "AuthenticationError" in str(type(e).__name__) or "Connection" in str(e):
                    print("❌ 致命错误，客户端退出。")
                    break

    async def cleanup(self):
        await self.exit_stack.aclose()


async def main():
    client = MCPClient()
    try:
        await client.connect_from_mcp_json()
        await client.chat_loop()
    finally:
        await client.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
