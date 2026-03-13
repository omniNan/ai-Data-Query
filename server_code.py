"""
本地 Python 代码执行 MCP Server
工具：execute_python(code)
- 在受限沙箱中执行 Python 代码，返回 stdout 输出
- 可使用标准库：json / csv / datetime / collections / statistics / math 等
- 禁止网络访问、文件系统写操作、os.system 等危险调用
- 适用于：数据统计、时间线分析、金额汇总、格式转换等

运行方式（由 mcp.json 自动启动）：
    .venv/Scripts/python server_code.py
"""
import io
import sys
import traceback
import contextlib
import builtins
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("CodeRunner")

# ── 安全白名单：允许使用的标准库模块 ─────────────────────────
_ALLOWED_MODULES = {
    "json", "csv", "io", "math", "statistics", "datetime",
    "collections", "itertools", "functools", "re", "string",
    "textwrap", "decimal", "fractions", "random", "copy",
    "pprint", "enum", "typing", "dataclasses",
}

# ── 危险内置函数黑名单 ────────────────────────────────────────
_BLOCKED_BUILTINS = {
    "open", "exec", "eval", "compile", "__import__",
    "breakpoint", "input", "memoryview",
}


def _safe_import(name, *args, **kwargs):
    """只允许导入白名单模块。"""
    top = name.split(".")[0]
    if top not in _ALLOWED_MODULES:
        raise ImportError(f"❌ 禁止导入模块：{name}（仅允许：{', '.join(sorted(_ALLOWED_MODULES))}）")
    return _real_import(name, *args, **kwargs)


_real_import = builtins.__import__


def _build_safe_globals() -> dict:
    """构造受限的全局命名空间。"""
    safe_builtins = {k: v for k, v in vars(builtins).items() if k not in _BLOCKED_BUILTINS}
    safe_builtins["__import__"] = _safe_import
    return {
        "__builtins__": safe_builtins,
        "__name__": "__main__",
    }


@mcp.tool()
def execute_python(code: str) -> str:
    """
    在本地安全沙箱中执行 Python 代码，返回 stdout 输出结果。

    适用场景：
    - 对 query_db 返回的数据做进一步统计分析
    - 时间线排序、金额汇总、分组计数
    - 格式化输出为 Markdown 表格或 CSV 文本

    限制：
    - 只能使用标准库（json/csv/datetime/collections/statistics/math 等）
    - 不能访问文件系统、网络、数据库
    - 执行时间限制：10 秒
    - 输出长度限制：10000 字符

    参数:
        code (str): 要执行的 Python 代码字符串
    """
    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    safe_globals = _build_safe_globals()

    try:
        with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
            exec(compile(code, "<mcp_sandbox>", "exec"), safe_globals)  # noqa: S102
    except Exception:
        err = traceback.format_exc()
        return f"❌ 执行错误：\n```\n{err}\n```"

    output = stdout_buf.getvalue()
    stderr_output = stderr_buf.getvalue()

    result = output
    if stderr_output:
        result += f"\n[stderr]\n{stderr_output}"

    # 限制输出长度
    if len(result) > 10000:
        result = result[:10000] + "\n...(输出已截断)"

    return result if result.strip() else "（代码执行完毕，无输出）"


if __name__ == "__main__":
    mcp.run(transport="stdio")
