// Package handlers MCP 工具调用处理
package handlers

import (
	"chatbi-backend/mcp"
	"net/http"

	"github.com/gin-gonic/gin"
)

// MCPToolsResponse MCP 工具列表响应
type MCPToolsResponse struct {
	Success bool       `json:"success"`
	Tools   []mcp.Tool `json:"tools,omitempty"`
	Error   string     `json:"error,omitempty"`
}

// MCPCallRequest MCP 工具调用请求
type MCPCallRequest struct {
	ToolName  string                 `json:"tool_name" binding:"required"`
	Arguments map[string]interface{} `json:"arguments"`
}

// MCPCallResponse MCP 工具调用响应
type MCPCallResponse struct {
	Success bool   `json:"success"`
	Result  string `json:"result,omitempty"`
	Error   string `json:"error,omitempty"`
}

// ListMCPTools 列出所有可用的 MCP 工具
func ListMCPTools(c *gin.Context) {
	manager := mcp.GetGlobalManager()
	if manager == nil {
		c.JSON(http.StatusServiceUnavailable, MCPToolsResponse{
			Success: false,
			Error:   "MCP 管理器未初始化",
		})
		return
	}

	tools, err := manager.ListAllTools()
	if err != nil {
		c.JSON(http.StatusInternalServerError, MCPToolsResponse{
			Success: false,
			Error:   err.Error(),
		})
		return
	}

	c.JSON(http.StatusOK, MCPToolsResponse{
		Success: true,
		Tools:   tools,
	})
}

// CallMCPTool 调用指定的 MCP 工具
func CallMCPTool(c *gin.Context) {
	var req MCPCallRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, MCPCallResponse{
			Success: false,
			Error:   "无效的请求参数: " + err.Error(),
		})
		return
	}

	manager := mcp.GetGlobalManager()
	if manager == nil {
		c.JSON(http.StatusServiceUnavailable, MCPCallResponse{
			Success: false,
			Error:   "MCP 管理器未初始化",
		})
		return
	}

	result, err := manager.CallTool(req.ToolName, req.Arguments)
	if err != nil {
		c.JSON(http.StatusInternalServerError, MCPCallResponse{
			Success: false,
			Error:   err.Error(),
		})
		return
	}

	c.JSON(http.StatusOK, MCPCallResponse{
		Success: true,
		Result:  result,
	})
}
