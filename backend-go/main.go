// Package main 主入口
package main

import (
	"chatbi-backend/mcp"
	"chatbi-backend/routes"
	"log"
	"path/filepath"

	"github.com/gin-gonic/gin"
	"github.com/joho/godotenv"
)

func main() {
	// 加载 .env 文件
	if err := godotenv.Load("../.env"); err != nil {
		log.Println("警告: 未找到 .env 文件，使用默认配置")
	}

	// 初始化 MCP 管理器（项目根目录在上一级）
	workspaceFolder, _ := filepath.Abs("..")
	if err := mcp.InitGlobalManager(workspaceFolder); err != nil {
		log.Printf("⚠️  MCP 管理器初始化失败: %v", err)
		log.Println("⚠️  后端将在没有 MCP 支持的情况下启动")
	}
	// 注册优雅关闭
	defer func() {
		if err := mcp.CloseGlobalManager(); err != nil {
			log.Printf("⚠️  关闭 MCP 管理器失败: %v", err)
		}
	}()

	// 设置 Gin 模式
	gin.SetMode(gin.ReleaseMode)

	// 创建 Gin 引擎
	r := gin.Default()

	// 设置路由
	routes.SetupRoutes(r)

	// 启动服务器
	log.Println("🚀 ChatBI Go 后端启动成功！")
	log.Println("📡 监听地址: http://0.0.0.0:8000")

	if err := r.Run(":8000"); err != nil {
		log.Fatalf("❌ 服务器启动失败: %v", err)
	}
}
