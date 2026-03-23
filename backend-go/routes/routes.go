// Package routes 路由统一管理
package routes

import (
	"chatbi-backend/handlers"

	"github.com/gin-contrib/cors"
	"github.com/gin-gonic/gin"
)

// SetupRoutes 设置所有路由
func SetupRoutes(r *gin.Engine) {
	// CORS 中间件
	r.Use(cors.New(cors.Config{
		AllowOrigins:     []string{"*"},
		AllowMethods:     []string{"GET", "POST", "PUT", "DELETE", "OPTIONS"},
		AllowHeaders:     []string{"*"},
		AllowCredentials: true,
	}))

	// API 路由组
	api := r.Group("/api")
	{
		// 健康检查
		api.GET("/health", handlers.Health)

		// 聊天接口（集成 MCP 工具调用）
		api.POST("/chat", handlers.ChatWithMCP)

		// 历史记录
		api.GET("/history", handlers.GetHistory)
		api.GET("/history/:session_id", handlers.GetSessionDetail)
		api.DELETE("/history/:session_id", handlers.DeleteSession)

		// 模型管理
		api.GET("/models", handlers.GetModels)
		api.POST("/models/switch", handlers.SwitchModel)

		// 数据源管理
		api.GET("/datasources", handlers.GetDataSources)
		api.POST("/datasources/switch", handlers.SwitchDataSource)

		// MCP 工具管理
		api.GET("/mcp/tools", handlers.ListMCPTools)
		api.POST("/mcp/call", handlers.CallMCPTool)
		api.GET("/mcp/status", handlers.GetMCPStatus)

		// 记录查询（简化版，暂不实现）
		// record := api.Group("/record")
		// {
		// 	record.GET("/contacts", handlers.GetContacts)
		// 	record.GET("/groups", handlers.GetGroups)
		// 	record.GET("/messages", handlers.GetMessages)
		// 	record.POST("/chat", handlers.RecordChat)
		// }
	}
}
