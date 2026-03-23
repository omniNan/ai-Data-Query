// Package handlers MCP 状态查询
package handlers

import (
	"chatbi-backend/mcp"
	"net/http"

	"github.com/gin-gonic/gin"
)

// GetMCPStatus 获取 MCP 服务状态
func GetMCPStatus(c *gin.Context) {
	manager := mcp.GetGlobalManager()
	if manager == nil {
		c.JSON(http.StatusOK, gin.H{
			"code":    200,
			"message": "success",
			"data": gin.H{
				"services": []map[string]interface{}{},
			},
		})
		return
	}

	connectedServers := manager.GetConnectedServers()

	// 构建服务状态列表
	services := make([]map[string]interface{}, 0)
	allServers := []string{"sqlite", "filesystem", "code-runner", "local-rag"}

	for _, name := range allServers {
		connected := false
		for _, cs := range connectedServers {
			if cs == name {
				connected = true
				break
			}
		}
		services = append(services, map[string]interface{}{
			"name":      name,
			"connected": connected,
		})
	}

	c.JSON(http.StatusOK, gin.H{
		"code":    200,
		"message": "success",
		"data": gin.H{
			"services": services,
		},
	})
}
