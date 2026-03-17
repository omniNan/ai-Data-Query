# ChatBI - 智能数据对话系统

实现大模型调用 MCP 访问 SQLite 数据库进行智能对话

## 🚀 快速启动

### Windows 用户

右键点击 `start.ps1`，选择 **"使用 PowerShell 运行"**

或在 PowerShell 中运行：
```powershell
.\start.ps1
```

脚本会自动：
- ✅ 检查环境（虚拟环境、数据库、前端依赖）
- ✅ 检查并释放端口占用
- ✅ 启动后端服务（http://localhost:8000）
- ✅ 启动前端服务（http://localhost:5173）
- ✅ 自动在浏览器中打开前端页面

### 访问地址

- 📱 **前端界面**：http://localhost:5173
- 🔧 **后端 API**：http://localhost:8000
- 💚 **健康检查**：http://localhost:8000/api/health
- 📖 **API 文档**：http://localhost:8000/docs

### 停止服务

直接关闭启动的 PowerShell 窗口即可。

## 📋 环境要求

- Python 3.10+
- Node.js 16+
- uv 工具（`pip install uv`）
- 虚拟环境（`.venv`）

## 🔧 手动安装依赖

如果首次运行，需要先安装依赖：

### 后端依赖
```bash
python -m venv .venv
.venv\Scripts\pip.exe install -r requirements.txt
pip install uv
```

### 前端依赖
```bash
cd web
npm install
```

## 🛠️ MCP 服务

本项目使用 3 个 MCP 服务器：

1. **sqlite** - 数据库查询（uvx mcp-server-sqlite）
2. **filesystem** - 文件系统操作（npx @modelcontextprotocol/server-filesystem）
3. **code-runner** - Python 代码执行（本地 server_code.py）

## 📝 故障排查

如果遇到问题：

1. 确保已安装所有依赖
2. 确保端口 8000 和 5173 未被占用
3. 检查 `.env` 文件配置是否正确
4. 查看启动窗口的错误日志

## 📚 项目结构

```
chatForSqlite/
├── backend/           # 后端代码
│   ├── main.py       # FastAPI 入口
│   ├── record_api.py # 记录查询 API
│   └── recordClient.py # 记录查询 MCP 客户端
├── web/              # 前端代码
│   ├── src/
│   └── package.json
├── data/             # 数据库文件
├── .vscode/          # MCP 配置
│   └── mcp.json
├── start.ps1         # 一键启动脚本
└── README.md
```

## 🎯 功能特性

- ✅ 智能数据对话
- ✅ SQLite 数据库查询
- ✅ 聊天记录检索
- ✅ 流式响应
- ✅ 多轮对话
- ✅ 工具调用可视化

## 📄 许可证

MIT
