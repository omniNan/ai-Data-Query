"""临时测试脚本：验证 mcp.json 占位符展开逻辑"""
import re
import json
from pathlib import Path

WORKSPACE = Path(__file__).parent.resolve()
MCP_JSON = WORKSPACE / ".vscode" / "mcp.json"

raw = MCP_JSON.read_text(encoding="utf-8")
raw = re.sub(r"//[^\n]*", "", raw)
config = json.loads(raw)
servers = config["servers"]

workspace_str = str(WORKSPACE)
PLACEHOLDER = "${workspaceFolder}"

print(f"workspaceFolder = {workspace_str}\n")

for name, srv in servers.items():
    if srv.get("disabled"):
        print(f"[{name}] DISABLED\n")
        continue
    cmd_raw = srv["command"]
    args_raw = srv.get("args", [])
    cmd_expanded = cmd_raw.replace(PLACEHOLDER, workspace_str)
    args_expanded = [a.replace(PLACEHOLDER, workspace_str) for a in args_raw]
    print(f"[{name}]")
    print(f"  raw command : {cmd_raw!r}")
    print(f"  exp command : {cmd_expanded}")
    print(f"  exp args    : {args_expanded}")
    print()
