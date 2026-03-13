import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()
#暂时不用，后续会改成更通用的版本，支持用户指定数据库路径和查询语句。
#自己定义的mcp服务，提供了三个工具：list_tables、describe_table、query_db，分别用于列出表名、描述表结构和执行查询语句。
# 优先读取环境变量 SQLITE_DB_PATH，回退到同目录下的 data/test.db
DB_PATH = Path(os.getenv("SQLITE_DB_PATH", str(Path(__file__).parent / "data" / "test.db")))

# 初始化 MCP 服务器（SQLite 数据读取服务）
mcp = FastMCP("SQLiteServer")


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@mcp.tool()
def list_tables() -> list:
    """列出 data/test.db 中所有的表名。"""
    with _get_conn() as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        ).fetchall()
    return [r["name"] for r in rows]


@mcp.tool()
def describe_table(table_name: str) -> list:
    """
    查看指定表的列信息（列名、类型、是否非空、默认值、是否主键）。

    参数:
        table_name (str): 要查询的表名
    """
    with _get_conn() as conn:
        rows = conn.execute(f"PRAGMA table_info('{table_name}')").fetchall()
    return [dict(r) for r in rows]


@mcp.tool()
def query_db(sql: str) -> list:
    """
    对 data/test.db 执行一条 SELECT 语句，最多返回 200 行。

    参数:
        sql (str): 要执行的 SELECT 语句
    """
    if not sql.strip().lower().startswith("select"):
        raise ValueError("只允许执行 SELECT 语句")
    with _get_conn() as conn:
        rows = conn.execute(sql).fetchmany(200)
    return [dict(r) for r in rows]
# ───────────────────────────────────────────────────────────────







if __name__ == "__main__":
    mcp.run(transport='stdio')
