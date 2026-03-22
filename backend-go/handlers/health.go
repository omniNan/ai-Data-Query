// Package handlers HTTP 处理器 - 健康检查
package handlers

import (
	"chatbi-backend/mcp"
	"net/http"

	"github.com/gin-gonic/gin"
)

// Health 健康检查
func Health(c *gin.Context) {
	// 检查 MCP 管理器状态
	manager := mcp.GetGlobalManager()
	mcpReady := manager != nil
	mcpServers := []string{}

	if mcpReady {
		mcpServers = manager.GetConnectedServers()
	}

	c.JSON(http.StatusOK, gin.H{
		"code":    200,
		"message": "ok",
		"data": gin.H{
			"status":      "running",
			"mcp_ready":   mcpReady,
			"mcp_servers": mcpServers,
		},
	})
}
