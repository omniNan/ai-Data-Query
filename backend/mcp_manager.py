"""
MCPClient 单例管理 — 全局维护一个已连接的 MCPClient 实例（支持多服务器）
由于 MCPClient 内部维护 asyncio 子进程（MCP stdio 服务），
整个 FastAPI 进程只需初始化一次。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.mcp_config import MCPClient  # noqa: E402

_client: MCPClient | None = None


async def get_client() -> MCPClient:
    global _client
    if _client is None:
        _client = MCPClient()
        await _client.connect_from_mcp_json()
    return _client


async def shutdown_client():
    global _client
    if _client is not None:
        await _client.cleanup()
        _client = None
