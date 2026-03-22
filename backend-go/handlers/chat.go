// Package handlers HTTP 处理器 - 聊天功能
package handlers

import (
	"bufio"
	"chatbi-backend/llm"
	"chatbi-backend/models"
	"chatbi-backend/storage"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"
)

// Chat 发送消息，返回 SSE 流式响应
func Chat(c *gin.Context) {
	var req models.ChatRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{
			"code":    400,
			"message": "消息不能为空",
		})
		return
	}

	message := strings.TrimSpace(req.Message)
	if message == "" {
		c.JSON(http.StatusBadRequest, gin.H{
			"code":    400,
			"message": "消息不能为空",
		})
		return
	}

	// 获取或创建会话
	var session *models.ChatSession
	if req.SessionID != "" {
		session = storage.GetSession(req.SessionID)
		if session == nil {
			c.JSON(http.StatusNotFound, gin.H{
				"code":    404,
				"message": "会话不存在",
			})
			return
		}
	} else {
		var err error
		session, err = storage.CreateSession(message)
		if err != nil {
			c.JSON(http.StatusInternalServerError, gin.H{
				"code":    500,
				"message": "创建会话失败",
			})
			return
		}
	}

	// 追加用户消息
	storage.AppendMessage(session.SessionID, "user", message, nil)

	// 设置 SSE 响应头
	c.Header("Content-Type", "text/event-stream")
	c.Header("Cache-Control", "no-cache")
	c.Header("Connection", "keep-alive")
	c.Header("X-Accel-Buffering", "no")
	c.Header("X-Session-Id", session.SessionID)

	// 流式处理
	c.Stream(func(w io.Writer) bool {
		processStreamingChat(w, message, session.SessionID)
		return false
	})
}

func processStreamingChat(w io.Writer, query, sessionID string) {
	// 获取当前模型配置
	modelConfig := modelManager.GetCurrentConfig()
	if modelConfig == nil {
		sendSSE(w, gin.H{"type": "error", "message": "未配置模型"})
		return
	}

	// 创建 LLM 客户端
	client := llm.NewClient(modelConfig)

	// 构建消息（简化版：只包含当前问题，不含历史上下文）
	messages := []llm.Message{
		{
			Role:    "system",
			Content: "你是一个专业的数据分析助手。",
		},
		{
			Role:    "user",
			Content: query,
		},
	}

	// 调用 LLM 流式 API
	stream, err := client.StreamComplete(messages)
	if err != nil {
		sendSSE(w, gin.H{"type": "error", "message": fmt.Sprintf("LLM 调用失败: %v", err)})
		return
	}
	defer stream.Close()

	// 读取流式响应
	var fullAnswer strings.Builder
	scanner := bufio.NewScanner(stream)

	for scanner.Scan() {
		line := scanner.Text()
		if !strings.HasPrefix(line, "data: ") {
			continue
		}

		data := strings.TrimPrefix(line, "data: ")
		if data == "[DONE]" {
			break
		}

		var chunk llm.StreamChunk
		if err := json.Unmarshal([]byte(data), &chunk); err != nil {
			continue
		}

		if len(chunk.Choices) > 0 && chunk.Choices[0].Delta.Content != "" {
			content := chunk.Choices[0].Delta.Content
			fullAnswer.WriteString(content)

			// 发送增量内容
			sendSSE(w, gin.H{"type": "content", "content": content})
		}
	}

	// 保存助手回复
	answer := fullAnswer.String()
	storage.AppendMessage(sessionID, "assistant", answer, nil)

	// 发送完成事件
	sendSSE(w, gin.H{"type": "answer", "content": answer})
	sendSSE(w, gin.H{"type": "done", "session_id": sessionID})
}

func sendSSE(w io.Writer, data interface{}) {
	jsonData, _ := json.Marshal(data)
	fmt.Fprintf(w, "data: %s\n\n", jsonData)
	if f, ok := w.(http.Flusher); ok {
		f.Flush()
	}
}
