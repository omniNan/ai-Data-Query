"""
数据库结构文档加载模块
读取根目录 dataStructure.md，构建注入 System Prompt 的数据库说明文本。
使用模块级缓存，只读一次文件。
"""
from pathlib import Path

_schema_cache: str | None = None

_SCHEMA_FILE = Path(__file__).parent.parent / "dataStructure.md"

# 单次可注入 prompt 的最大字符数（约 12000 token 以内）
_MAX_CHARS = 30_000


def get_schema_prompt() -> str:
    """
    返回 dataStructure.md 的内容（带长度保护）。
    多次调用只读一次文件。
    """
    global _schema_cache
    if _schema_cache is not None:
        return _schema_cache

    if not _SCHEMA_FILE.exists():
        _schema_cache = "（未找到 dataStructure.md，请先探索表结构）"
        return _schema_cache

    content = _SCHEMA_FILE.read_text(encoding="utf-8").strip()

    # 超长时截断并提示
    if len(content) > _MAX_CHARS:
        content = content[:_MAX_CHARS] + "\n\n...（文档已截断，详情请调用 describe_table 查询）"

    _schema_cache = content
    return _schema_cache


def reload_schema() -> str:
    """强制重新从文件加载（文件更新后调用）。"""
    global _schema_cache
    _schema_cache = None
    return get_schema_prompt()
