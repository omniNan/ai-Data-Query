"""
MCP 多服务器连接测试脚本
验证：sqlite / filesystem / code-runner 三个服务是否能成功启动并列出工具
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from client import MCPClient


async def main():
    client = MCPClient()
    try:
        print("=" * 60)
        print("  MCP 多服务器连接测试")
        print("=" * 60)

        await client.connect_from_mcp_json()

        print("\n" + "=" * 60)
        print("  已连接服务汇总：")
        for name in client.sessions:
            print(f"  ✅ {name}")

        print("\n  工具路由表：")
        for tool, server in sorted(client._tool_server.items()):
            print(f"  [{server:12s}] {tool}")

        print("\n" + "=" * 60)
        print("  list_all_tools() 格式验证：")
        all_tools = await client.list_all_tools()
        for t in all_tools:
            fn = t["function"]
            print(f"  {fn['name']:30s}  {fn['description'][:60]}")

        print(f"\n  共 {len(all_tools)} 个工具")
        print("=" * 60)

        # ── 工具调用冒烟测试 ──────────────────────────────────────
        print("\n  🔧 测试 sqlite: list_tables ...")
        if "list_tables" in client._tool_server:
            result = await client.call_tool("list_tables", {})
            print(f"  结果: {result[:300]}")
        else:
            print("  ⚠️  list_tables 未注册，跳过")

        print("\n  🔧 测试 code-runner: execute_python ...")
        if "execute_python" in client._tool_server:
            result = await client.call_tool("execute_python", {
                "code": (
                    "import math\n"
                    "print(f'sqrt(2) = {math.sqrt(2):.6f}')\n"
                    "print('code-runner OK ✅')"
                )
            })
            print(f"  结果: {result}")
        else:
            print("  ⚠️  execute_python 未注册，跳过")

        print("\n  🔧 测试 filesystem: list_directory ...")
        if "list_directory" in client._tool_server:
            result = await client.call_tool("list_directory", {
                "path": "D:\\chatBI\\chatForSqlite\\data"
            })
            print(f"  结果: {result[:300]}")
        else:
            print("  ⚠️  list_directory 未注册，跳过")

        print("\n✅ 全部测试完成！")

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await client.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
