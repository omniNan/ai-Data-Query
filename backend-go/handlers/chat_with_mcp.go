// Package handlers HTTP 处理器 - 聊天功能（集成 MCP）
package handlers

import (
	"chatbi-backend/llm"
	"chatbi-backend/mcp"
	"chatbi-backend/models"
	"chatbi-backend/schema"
	"chatbi-backend/storage"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"
)

// ChatWithMCP 带 MCP 工具调用的聊天接口
func ChatWithMCP(c *gin.Context) {
	log.Println("[ChatWithMCP] 收到请求")
	var req models.ChatRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		log.Printf("[ChatWithMCP] 解析请求失败: %v", err)
		c.JSON(http.StatusBadRequest, gin.H{
			"code":    400,
			"message": "消息不能为空",
		})
		return
	}
	log.Printf("[ChatWithMCP] 解析请求成功: message=%s, session_id=%s", req.Message, req.SessionID)

	message := strings.TrimSpace(req.Message)
	if message == "" {
		c.JSON(http.StatusBadRequest, gin.H{
			"code":    400,
			"message": "消息不能为空",
		})
		return
	}

	// 获取或创建会话
	log.Println("[ChatWithMCP] 获取或创建会话...")
	var session *models.ChatSession
	if req.SessionID != "" {
		log.Printf("[ChatWithMCP] 使用现有会话: %s", req.SessionID)
		session = storage.GetSession(req.SessionID)
		if session == nil {
			c.JSON(http.StatusNotFound, gin.H{
				"code":    404,
				"message": "会话不存在",
			})
			return
		}
	} else {
		log.Println("[ChatWithMCP] 创建新会话...")
		var err error
		session, err = storage.CreateSession(message)
		if err != nil {
			log.Printf("[ChatWithMCP] 创建会话失败: %v", err)
			c.JSON(http.StatusInternalServerError, gin.H{
				"code":    500,
				"message": "创建会话失败",
			})
			return
		}
		log.Printf("[ChatWithMCP] 创建会话成功: %s", session.SessionID)
	}

	// 追加用户消息
	storage.AppendMessage(session.SessionID, "user", message, nil)
	log.Printf("[ChatWithMCP] 准备处理消息: %s, session: %s", message, session.SessionID)

	// 设置 SSE 响应头
	c.Header("Content-Type", "text/event-stream")
	c.Header("Cache-Control", "no-cache")
	c.Header("Connection", "keep-alive")
	c.Header("X-Accel-Buffering", "no")
	c.Header("X-Session-Id", session.SessionID)

	// 流式处理
	log.Println("[ChatWithMCP] 开始 Stream 处理...")
	c.Stream(func(w io.Writer) bool {
		log.Println("[ChatWithMCP] Stream 回调函数被调用")
		processWithMCP(w, message, session.SessionID)
		log.Println("[ChatWithMCP] processWithMCP 执行完成")
		return false
	})
	log.Println("[ChatWithMCP] Stream 处理结束")
}

func processWithMCP(w io.Writer, query, sessionID string) {
	log.Printf("[MCP] 开始处理请求，query: %s, sessionID: %s", query, sessionID)

	// 检查 MCP 管理器
	manager := mcp.GetGlobalManager()
	if manager == nil {
		log.Println("[MCP] 错误: MCP 管理器未初始化")
		sendSSE(w, gin.H{"type": "error", "message": "MCP 管理器未初始化"})
		return
	}
	log.Println("[MCP] MCP 管理器检查通过")

	// 获取当前模型配置
	modelConfig := modelManager.GetCurrentConfig()
	if modelConfig == nil {
		log.Println("[MCP] 错误: 未配置模型")
		sendSSE(w, gin.H{"type": "error", "message": "未配置模型"})
		return
	}
	log.Printf("[MCP] 模型配置: provider=%s, model=%s, baseURL=%s",
		modelConfig.Provider, modelConfig.Model, modelConfig.BaseURL)

	// 创建 LLM 客户端
	client := llm.NewClient(modelConfig)

	// 获取所有 MCP 工具
	mcpTools, err := manager.ListAllTools()
	if err != nil {
		log.Printf("[MCP] 错误: 获取工具列表失败: %v", err)
		sendSSE(w, gin.H{"type": "error", "message": fmt.Sprintf("获取工具列表失败: %v", err)})
		return
	}
	log.Printf("[MCP] 获取到 %d 个工具", len(mcpTools))

	// 转换为 LLM 工具格式
	tools := make([]llm.Tool, len(mcpTools))
	for i, t := range mcpTools {
		tools[i] = llm.Tool{
			Type: "function",
			Function: llm.Function{
				Name:        t.Name,
				Description: t.Description,
				Parameters:  t.InputSchema,
			},
		}
	}

	// 构建系统提示（包含完整数据库结构文档）
	schemaDoc := schema.GetSchemaPrompt()
	systemPrompt := fmt.Sprintf(`你是一个专业的数字取证数据分析助手，精通以下 SQLite 数据库的完整结构。

## 数据库表结构说明
%s

## 可用 MCP 工具

### [sqlite] 数据库查询
- read_query(query)：执行 SELECT 语句，最多返回 200 行
- list_tables()：列出所有表名（⛔️ 禁止使用，上方已提供完整表名）
- describe_table(table_name)：查看表的列结构（⛔️ 禁止使用，上方已提供完整结构）

### [filesystem] 文件系统（允许访问 data/ 和 llm_outputs/ 目录）
- read_file(path)：读取本地文件完整内容
- write_file(path, content)：创建或覆盖写入文件（导出报告到 llm_outputs/ 目录）
- list_directory(path)：列出目录下的文件和子目录

### [code-runner] Python 代码沙箱
- execute_python(code)：在本地安全沙箱中执行 Python 代码，返回 stdout 输出
  - 用途：复杂统计分析、时间线排序、金额汇总计算、生成 Markdown/CSV 表格
  - 可用标准库：json / csv / datetime / collections / statistics / math / re 等
  - 限制：无网络、无文件系统、无数据库，输出 ≤ 10000 字符

## 工作规则
1. ⚠️ **重要**：上方已提供完整数据库结构文档，**严禁调用 list_tables 或 describe_table**，直接参照文档构造 SQL
2. 根据用户问题，直接在文档中定位相关表和字段，构造精准的 SQL 语句
3. 时间字段类型为 bigint，存储毫秒级时间戳，转换方式：datetime(字段名/1000, 'unixepoch', 'localtime')
4. delete_status：'0' 或 NULL 表示正常，'1' 表示已删除；查询时默认加 WHERE delete_status != '1'
5. 只执行 SELECT（read_query），禁止任何写操作（write_query / INSERT / UPDATE / DELETE / DROP）
6. 需要复杂统计时，先 read_query 取数据，再 execute_python 处理
7. 需要导出报告时，用 write_file 保存到 llm_outputs/ 目录，并告知用户完整路径
8. 回答使用中文，Markdown 格式；数据量大时先汇总统计再展示，避免全量列举
9. SQL 无结果时，尝试去掉 delete_status 过滤条件重试，并如实告知用户
10. 【重要】回答时绝对不要提及任何数据库表名（如 mm_message、contact 等），只描述数据内容和分析结论；如需说明数据来源，用"聊天记录""联系人""通话记录"等业务语言代替表名

**再次强调**：所有表结构信息已在上方文档中完整提供，直接使用文档信息构造查询，不要浪费时间调用 list_tables 或 describe_table。`, schemaDoc)

	// 获取会话历史消息（最近 10 条）
	session := storage.GetSession(sessionID)
	messages := []llm.Message{
		{
			Role:    "system",
			Content: systemPrompt,
		},
	}

	// 添加历史对话上下文（排除当前刚添加的用户消息）
	if session != nil && len(session.Messages) > 1 {
		historyCount := 0
		maxHistory := 10 // 最多保留最近 10 轮对话

		// 从倒数第二条开始（倒数第一条是刚添加的当前消息）
		for i := len(session.Messages) - 2; i >= 0 && historyCount < maxHistory*2; i-- {
			msg := session.Messages[i]
			messages = append(messages, llm.Message{
				Role:    msg.Role,
				Content: msg.Content,
			})
			historyCount++
		}

		// 反转顺序（因为是从后往前遍历的）
		for i, j := 1, len(messages)-1; i < j; i, j = i+1, j-1 {
			messages[i], messages[j] = messages[j], messages[i]
		}
	}

	// 添加当前用户问题
	messages = append(messages, llm.Message{
		Role:    "user",
		Content: query,
	})

	// 记录所有工具调用
	var toolCalls []models.ToolCallInfo
	var fullAnswer strings.Builder
	maxRounds := 15 // 最多 15 轮工具调用

	for round := 0; round < maxRounds; round++ {
		log.Printf("[MCP] 第 %d 轮开始，当前消息数: %d", round+1, len(messages))

		// 调用 LLM
		log.Println("[MCP] 调用 LLM API...")
		resp, err := client.Complete(messages, tools)
		if err != nil {
			log.Printf("[MCP] LLM 调用失败: %v", err)
			sendSSE(w, gin.H{"type": "error", "message": fmt.Sprintf("LLM 调用失败: %v", err)})
			return
		}
		log.Printf("[MCP] LLM 返回成功，choices 数量: %d", len(resp.Choices))

		if len(resp.Choices) == 0 {
			log.Println("[MCP] 错误: LLM 返回为空")
			sendSSE(w, gin.H{"type": "error", "message": "LLM 返回为空"})
			return
		}

		choice := resp.Choices[0]
		msg := choice.Message
		log.Printf("[MCP] LLM 响应: content=%s, toolCalls数量=%d", msg.Content, len(msg.ToolCalls))

		// 如果没有工具调用，说明是最终答案
		if len(msg.ToolCalls) == 0 {
			fullAnswer.WriteString(msg.Content)
			log.Println("[MCP] 返回最终答案")
			sendSSE(w, gin.H{"type": "answer", "content": msg.Content})
			break
		}

		// 处理工具调用
		messages = append(messages, llm.Message{
			Role:      "assistant",
			Content:   msg.Content,
			ToolCalls: msg.ToolCalls,
		})

		for _, tc := range msg.ToolCalls {
			toolName := tc.Function.Name
			var toolArgs map[string]interface{}
			if err := json.Unmarshal([]byte(tc.Function.Arguments), &toolArgs); err != nil {
				toolArgs = make(map[string]interface{})
			}

			// 发送工具开始事件
			sendSSE(w, gin.H{
				"type": "tool_start",
				"tool": toolName,
				"args": toolArgs,
			})

			// 调用 MCP 工具
			result, err := manager.CallTool(toolName, toolArgs)
			if err != nil {
				result = fmt.Sprintf("工具调用失败: %v", err)
				log.Printf("工具 [%s] 调用失败: %v", toolName, err)
			}

			// 发送工具结果事件
			sendSSE(w, gin.H{
				"type":   "tool_result",
				"tool":   toolName,
				"result": result,
			})

			// 记录工具调用
			toolCalls = append(toolCalls, models.ToolCallInfo{
				ToolName:   toolName,
				ToolArgs:   toolArgs,
				ToolResult: result,
			})

			// 添加工具结果到消息列表
			messages = append(messages, llm.Message{
				Role:       "tool",
				Content:    result,
				ToolCallID: tc.ID,
				Name:       toolName,
			})
		}

		// 检查是否达到最大轮次
		if round == maxRounds-1 {
			log.Println("[MCP] 达到最大轮次限制，强制结束")
			errorMsg := "抱歉，查询过程较为复杂，已达到最大处理轮次。请尝试简化问题或分步提问。"
			fullAnswer.WriteString(errorMsg)
			sendSSE(w, gin.H{"type": "answer", "content": errorMsg})
			break
		}
	}

	// 保存助手回复
	answer := fullAnswer.String()
	storage.AppendMessage(sessionID, "assistant", answer, toolCalls)

	// 生成相关推荐问题
	suggestions := generateSuggestions(client, query, answer)

	// 发送完成事件（包含推荐问题）
	sendSSE(w, gin.H{
		"type":        "done",
		"session_id":  sessionID,
		"suggestions": suggestions,
	})
}

// generateSuggestions 根据用户问题和回答生成 2-3 个相关推荐问题
func generateSuggestions(client *llm.Client, userQuery, aiAnswer string) []string {
	prompt := fmt.Sprintf(`用户刚才问了："%s"

我的回答是："%s"

请根据这次对话，生成 2-3 个用户可能感兴趣的后续问题。要求：
1. 问题要与当前对话相关，是自然的延伸
2. 问题要具体、可操作，不要太宽泛
3. 每个问题一行，不要编号，不要其他说明文字
4. 直接输出问题，不要任何前缀或后缀`, userQuery, aiAnswer)

	messages := []llm.Message{
		{Role: "system", Content: "你是一个专业的数据分析助手，擅长提出有价值的后续问题。"},
		{Role: "user", Content: prompt},
	}

	resp, err := client.Complete(messages, nil)
	if err != nil || len(resp.Choices) == 0 {
		return []string{}
	}

	content := strings.TrimSpace(resp.Choices[0].Message.Content)
	lines := strings.Split(content, "\n")

	suggestions := make([]string, 0, 3)
	for _, line := range lines {
		line = strings.TrimSpace(line)
		// 移除可能的编号前缀
		line = strings.TrimPrefix(line, "- ")
		line = strings.TrimPrefix(line, "• ")
		for i := 1; i <= 9; i++ {
			line = strings.TrimPrefix(line, fmt.Sprintf("%d. ", i))
			line = strings.TrimPrefix(line, fmt.Sprintf("%d、", i))
		}
		line = strings.TrimSpace(line)

		if line != "" && len(suggestions) < 3 {
			suggestions = append(suggestions, line)
		}
	}

	return suggestions
}
