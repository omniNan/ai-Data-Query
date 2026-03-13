"""
MCP SQLite 客户端
架构：
  .vscode/mcp.json ── MCP 服务配置（command / args / envFile）
  client.py        ── 自动读取 mcp.json，启动对应服务，连接大模型，
                       用户输入自然语言指令，大模型自动调用 MCP 工具完成任务

运行方式：
    python client.py
"""

import asyncio
import os
import json
from pathlib import Path
from typing import Optional
from contextlib import AsyncExitStack
from datetime import datetime
import re

import litellm
from dotenv import load_dotenv, dotenv_values
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()

WORKSPACE = Path(__file__).parent
MCP_JSON  = WORKSPACE / ".vscode" / "mcp.json"

# ── LiteLLM 全局配置 ──────────────────────────────────────────
# LiteLLM 通过统一接口支持 OpenAI / DeepSeek / Claude / Gemini 等
# .env 中的 LLM_PROVIDER 决定模型前缀规则：
#   deepseek  → model = "deepseek/deepseek-chat"
#   openai    → model = "gpt-4o"（直接填模型名）
#   claude    → model = "anthropic/claude-3-5-sonnet-20241022"
#   openrouter→ model = "openrouter/..."
# 如果 .env 里 LLM_MODEL 已含 provider 前缀则直接使用
litellm.drop_params = True        # 不同模型参数不同，自动丢弃不支持的参数


def _build_model_name(provider: str, model: str) -> str:
    """根据 provider 自动拼装 LiteLLM 的 model 字符串。"""
    provider = (provider or "").lower().strip()
    # 若 model 已包含 "/" 说明用户已手动填写前缀，直接使用
    if "/" in model:
        return model
    prefix_map = {
        "deepseek": "deepseek",
        "claude": "anthropic",
        "anthropic": "anthropic",
        "gemini": "gemini",
        "openrouter": "openrouter",
        "ollama": "ollama",
        "azure": "azure",
    }
    prefix = prefix_map.get(provider)
    return f"{prefix}/{model}" if prefix else model   # openai 等直接用模型名


class MCPClient:

    def __init__(self):
        self.exit_stack = AsyncExitStack()
        api_key  = os.getenv("LLM_API_KEY")
        base_url = os.getenv("LLM_BASE_URL")
        provider = os.getenv("LLM_PROVIDER", "openai")
        raw_model = os.getenv("LLM_MODEL", "gpt-4o")

        if not api_key:
            raise ValueError("❌ 未找到 API Key，请在 .env 文件中设置 LLM_API_KEY")

        self.model = _build_model_name(provider, raw_model)
        self.api_key = api_key
        self.api_base = base_url if base_url else None

        # 将 key / base_url 注入 LiteLLM 环境（它会自动路由）
        os.environ["OPENAI_API_KEY"] = api_key          # DeepSeek/OpenAI 兼容
        os.environ["ANTHROPIC_API_KEY"] = api_key       # Claude
        os.environ["GEMINI_API_KEY"] = api_key          # Gemini
        os.environ["DEEPSEEK_API_KEY"] = api_key        # DeepSeek 专用 Key
        if base_url:
            os.environ["OPENAI_BASE_URL"] = base_url    # 自定义 base_url（DeepSeek 等）

        self.session: Optional[ClientSession] = None

    async def connect_from_mcp_json(self, server_name: str = None):
        """
        自动读取 .vscode/mcp.json，解析指定服务（默认取第一个）的
        command / args / envFile，启动 MCP 服务并完成握手。
        """
        raw = MCP_JSON.read_text(encoding="utf-8")
        # 去掉 JSON 中的单行注释（// ...）
        raw = re.sub(r"//[^\n]*", "", raw)
        config = json.loads(raw)

        servers = config.get("servers") or config.get("mcp", {}).get("servers", {})
        if not servers:
            raise ValueError(f"mcp.json 中未找到 servers 配置：{MCP_JSON}")

        name = server_name or next(iter(servers))
        srv  = servers[name]

        command = srv["command"]
        args    = srv.get("args", [])

        # 处理 envFile：加载 .env 文件并替换 ${workspaceFolder}
        env = dict(os.environ)
        env_file = srv.get("envFile", "")
        if env_file:
            env_file = env_file.replace("${workspaceFolder}", str(WORKSPACE))
            env_path = Path(env_file)
            if env_path.exists():
                file_env = dotenv_values(env_path)
                env.update(file_env)

        # 用加载后的 env 替换 args 中的 ${env:VAR} 占位符
        def expand(s: str) -> str:
            return re.sub(
                r"\$\{env:([^}]+)\}",
                lambda m: env.get(m.group(1), m.group(0)),
                s,
            )
        args = [expand(a) for a in args]

        print(f"\n📦 读取 mcp.json 服务：{name}")
        print(f"   命令：{command} {' '.join(args)}")

        server_params = StdioServerParameters(
            command=command,
            args=args,
            env=env,
        )

        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )
        self.stdio, self.write = stdio_transport

        self.session = await self.exit_stack.enter_async_context(
            ClientSession(self.stdio, self.write)
        )
        await self.session.initialize()

        response = await self.session.list_tools()
        tools = response.tools
        print(f"✅ 已连接到服务器，支持以下工具: {[t.name for t in tools]}")

    async def connect_to_server(self, command: str, args: list):
        """直接指定 command/args 启动 MCP 服务（兼容旧调用）。"""
        server_params = StdioServerParameters(
            command=command,
            args=args,
            env=None,
        )

        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )
        self.stdio, self.write = stdio_transport

        self.session = await self.exit_stack.enter_async_context(
            ClientSession(self.stdio, self.write)
        )
        await self.session.initialize()

        response = await self.session.list_tools()
        tools = response.tools
        print("\n✅ 已连接到服务器，支持以下工具:", [tool.name for tool in tools])

    async def process_query(self, query: str) -> str:
        """
        将用户的自然语言问题发给 LLM，LLM 自动决定调用哪些 MCP 工具，
        循环执行直到 LLM 不再发起工具调用，最终返回回答文本。
        """
        response = await self.session.list_tools()
        available_tools = [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.inputSchema,
                },
            }
            for tool in response.tools
        ]

        # 系统提示词：告诉大模型它的角色和可用工具的用法
        system_prompt = (
            "你是一个专业的 SQLite 数据库分析助手。\n"
            "你可以通过以下 MCP 工具读取本地 SQLite 数据库：\n"
            "  - list_tables：列出数据库中所有表名\n"
            "  - describe_table(table_name)：查看某张表的列结构\n"
            "  - query_db(sql)：执行 SELECT 语句查询数据（最多返回 200 行）\n\n"
            "工作流程：\n"
            "1. 如果用户想了解数据库结构，先调用 list_tables，再按需调用 describe_table\n"
            "2. 如果用户想查询数据，先确认表结构，再构造合适的 SQL 调用 query_db\n"
            "3. 拿到数据后，用清晰的自然语言回答用户，必要时对数据进行汇总、分析或格式化\n"
            "4. 只执行 SELECT 查询，不做任何写操作\n"
            "请用中文回答。"
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query},
        ]

        # 多轮工具调用循环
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

            # 没有工具调用 → 结束循环
            if not msg.tool_calls:
                final_output = msg.content or ""
                break

            # 有工具调用 → 逐一执行并把结果追加到消息链
            messages.append(msg)
            for tc in msg.tool_calls:
                tool_name = tc.function.name
                try:
                    tool_args = json.loads(tc.function.arguments)
                except Exception:
                    tool_args = {}

                print(f"\n🔧 调用工具：{tool_name}，参数：{tool_args}")
                result = await self.session.call_tool(tool_name, tool_args)
                tool_result_text = result.content[0].text if result.content else ""
                print(f"✅ 工具返回：{tool_result_text[:300]}")

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": tool_result_text,
                })

        # 保存对话记录到本地文件
        output_dir = "./llm_outputs"
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_query = re.sub(r'[\\/:*?"<>|]', "", query.strip())[:40]
        file_path = os.path.join(output_dir, f"{safe_query}_{timestamp}.txt")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(f"🗣 用户提问：{query}\n\n🤖 模型回复：\n{final_output}\n")
        print(f"📄 对话记录已保存：{file_path}")

        return final_output

    async def chat_loop(self):
        """交互式对话循环，输入 quit 退出。"""
        print("\n🤖 MCP SQLite 客户端已启动！输入 'quit' 退出")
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
                # 终端关闭或输入流结束，正常退出
                print("\n👋 输入流结束，客户端退出。")
                break
            except KeyboardInterrupt:
                # Ctrl+C 退出
                print("\n👋 已中断，客户端退出。")
                break
            except Exception as e:
                print(f"\n⚠️ 发生错误: {e}")
                # 非致命错误继续等待下一条输入，致命错误则退出
                if "AuthenticationError" in str(type(e).__name__) or "Connection" in str(e):
                    print("❌ 致命错误，客户端退出。")
                    break

    async def cleanup(self):
        await self.exit_stack.aclose()


async def main():
    client = MCPClient()
    try:
        # 自动读取 .vscode/mcp.json 中的服务配置并连接
        await client.connect_from_mcp_json()
        await client.chat_loop()
    finally:
        await client.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
