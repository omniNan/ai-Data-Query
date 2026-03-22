# ChatBI Go 后端

这是 ChatBI 项目的 Go 语言后端实现，从 Python 版本转换而来。

## 📁 项目结构

```
backend-go/
├── main.go              # 主入口
├── go.mod               # 依赖管理
├── models/              # 数据模型
│   └── models.go
├── storage/             # 存储层（JSON 文件持久化）
│   └── storage.go
├── config/              # 配置
│   ├── db_schema.go     # 数据库结构文档加载
│   └── model_config.go  # 多模型配置管理
├── llm/                 # LLM 客户端封装
│   └── client.go
├── handlers/            # HTTP 处理器
│   ├── health.go        # 健康检查
│   ├── chat.go          # 聊天功能
│   ├── history.go       # 历史记录管理
│   └── model.go         # 模型切换
└── routes/              # 路由统一管理
    └── routes.go
```

## 🚀 快速开始

### 1. 安装 Go

确保已安装 Go 1.21 或更高版本：

```bash
go version
```

### 2. 安装依赖

```bash
cd backend-go
go mod tidy
```

### 3. 配置环境变量

在项目根目录创建 `.env` 文件（或使用现有的）：

```env
LLM_API_KEY=your_api_key
LLM_BASE_URL=https://api.example.com/v1
LLM_PROVIDER=openai
LLM_MODEL=gpt-4
```

### 4. 运行服务

```bash
go run main.go
```

或编译后运行：

```bash
go build -o chatbi-server
./chatbi-server
```

服务将在 `http://0.0.0.0:8000` 启动。

## 📡 API 接口

### 健康检查
```
GET /api/health
```

### 聊天接口
```
POST /api/chat
Content-Type: application/json

{
  "message": "你好",
  "session_id": "可选，不传则新建会话"
}
```

返回 SSE 流式响应。

### 历史记录
```
GET /api/history                    # 获取所有会话列表
GET /api/history/:session_id        # 获取单个会话详情
DELETE /api/history/:session_id     # 删除会话
```

### 模型管理
```
GET /api/models                     # 获取所有可用模型
POST /api/models/switch             # 切换模型
{
  "model_id": "claude"
}
```

## 🔧 技术栈

- **Web 框架**: Gin
- **LLM 调用**: 直接 HTTP 调用 OpenAI 兼容 API
- **存储**: JSON 文件（会话历史）
- **SSE**: Gin 原生支持流式响应

## ⚠️ 当前限制

1. **MCP 工具调用**: 暂未实现（Python 版本的核心功能），需要后续补充
2. **记录查询 API**: 暂未实现（`/api/record/*` 接口）
3. **数据库查询**: 暂未集成 SQLite 查询功能

## 🛠 后续优化

1. 实现 MCP stdio 通信（子进程管理）
2. 添加 SQLite 数据库查询支持
3. 实现记录查询相关接口
4. 添加工具调用功能（read_query, execute_python 等）
5. 完善错误处理和日志记录

## 📝 与 Python 版本的对应关系

| Python 文件 | Go 文件 | 说明 |
|------------|---------|------|
| models.py | models/models.go | 数据模型 |
| storage.py | storage/storage.go | 存储层 |
| db_schema.py | config/db_schema.go | 数据库结构 |
| model_config.py | config/model_config.go | 模型配置 |
| main.py | main.go + handlers/ + routes/ | 主入口和路由 |
| mcp_config.py | ❌ 暂未实现 | MCP 客户端 |
| record_api.py | ❌ 暂未实现 | 记录查询 API |

## 🐛 调试

启用详细日志：

```bash
GIN_MODE=debug go run main.go
```

## 📄 许可证

与主项目保持一致
