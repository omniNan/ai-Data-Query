// Package models 定义数据模型
package models

import "time"

// ChatRequest 聊天请求
type ChatRequest struct {
	Message   string `json:"message" binding:"required"`
	SessionID string `json:"session_id,omitempty"` // 可选的会话 ID，不传则新建会话
}

// ToolCallInfo 工具调用信息
type ToolCallInfo struct {
	ToolName   string                 `json:"tool_name"`
	ToolArgs   map[string]interface{} `json:"tool_args"`
	ToolResult string                 `json:"tool_result"`
}

// ChatMessage 聊天消息
type ChatMessage struct {
	Role      string         `json:"role"`      // "user" | "assistant"
	Content   string         `json:"content"`
	Timestamp time.Time      `json:"timestamp"`
	ToolCalls []ToolCallInfo `json:"tool_calls,omitempty"`
}

// ChatSession 聊天会话
type ChatSession struct {
	SessionID string        `json:"session_id"`
	Title     string        `json:"title"`       // 第一条用户消息作为标题
	CreatedAt time.Time     `json:"created_at"`
	UpdatedAt time.Time     `json:"updated_at"`
	Messages  []ChatMessage `json:"messages"`
}

// ApiResponse 通用 API 响应
type ApiResponse struct {
	Code    int         `json:"code"`
	Message string      `json:"message"`
	Data    interface{} `json:"data,omitempty"`
}

// ChatResponse 聊天响应
type ChatResponse struct {
	SessionID string         `json:"session_id"`
	Answer    string         `json:"answer"`
	ToolCalls []ToolCallInfo `json:"tool_calls"`
}

// ModelInfo 模型信息（不含敏感信息）
type ModelInfo struct {
	ID          string `json:"id"`
	Name        string `json:"name"`
	Description string `json:"description"`
	Icon        string `json:"icon"`
}

// ModelSwitchRequest 模型切换请求
type ModelSwitchRequest struct {
	ModelID string `json:"model_id" binding:"required"`
}
