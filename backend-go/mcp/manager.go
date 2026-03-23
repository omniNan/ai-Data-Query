// Package mcp MCP 多服务器管理器
package mcp

import (
	"context"
	"fmt"
	"log"
	"path/filepath"
	"strings"
	"sync"
)

// Manager MCP 多服务器管理器
type Manager struct {
	// 服务名 → 客户端
	clients map[string]*Client

	// 工具名 → 服务名(路由表)
	toolRouter map[string]string

	// 工作目录
	workspaceFolder string

	mu sync.RWMutex
}

// NewManager 创建新的 MCP 管理器
func NewManager(workspaceFolder string) *Manager {
	return &Manager{
		clients:         make(map[string]*Client),
		toolRouter:      make(map[string]string),
		workspaceFolder: workspaceFolder,
	}
}

// ConnectFromMCPJSON 从 mcp.json 配置文件连接所有服务器
func (m *Manager) ConnectFromMCPJSON() error {
	// 获取配置文件路径
	configPath := GetDefaultConfigPath(m.workspaceFolder)

	// 加载配置
	config, err := LoadMCPConfig(configPath)
	if err != nil {
		return fmt.Errorf("加载配置文件失败: %w", err)
	}

	if len(config.Servers) == 0 {
		return fmt.Errorf("配置文件中未找到任何服务器")
	}

	// 并发连接所有服务器
	var wg sync.WaitGroup
	var mu sync.Mutex
	errorList := make([]string, 0)

	for name, serverConfig := range config.Servers {
		// 跳过禁用的服务
		if serverConfig.Disabled {
			log.Printf("⏭  跳过已禁用服务：%s", name)
			continue
		}

		wg.Add(1)
		go func(serverName string, cfg ServerConfig) {
			defer wg.Done()

			if err := m.connectOne(serverName, cfg); err != nil {
				mu.Lock()
				errorList = append(errorList, fmt.Sprintf("[%s] %v", serverName, err))
				mu.Unlock()
				log.Printf("⚠️  服务 [%s] 连接失败,已跳过：%v", serverName, err)
			}
		}(name, serverConfig)
	}

	wg.Wait()

	m.mu.RLock()
	connectedCount := len(m.clients)
	m.mu.RUnlock()

	if connectedCount == 0 {
		return fmt.Errorf("所有 MCP 服务均连接失败：%s", strings.Join(errorList, "; "))
	}

	log.Printf("✅ 成功连接 %d 个 MCP 服务", connectedCount)
	return nil
}

// connectOne 连接单个 MCP 服务器
func (m *Manager) connectOne(serverName string, config ServerConfig) error {
	// 准备配置（展开变量）
	preparedConfig, err := PrepareServerConfig(serverName, config, m.workspaceFolder)
	if err != nil {
		return fmt.Errorf("准备配置失败: %w", err)
	}

	log.Printf("\n📦 连接 MCP 服务：%s", serverName)
	log.Printf("   命令：%s %s", preparedConfig.Command, strings.Join(preparedConfig.Args, " "))

	// 创建客户端
	client, err := NewClient(serverName, preparedConfig.Command, preparedConfig.Args, preparedConfig.Env)
	if err != nil {
		return fmt.Errorf("创建客户端失败: %w", err)
	}

	// 初始化连接
	if err := client.Initialize(); err != nil {
		client.Close()
		return fmt.Errorf("初始化失败: %w", err)
	}

	// 获取工具列表
	tools, err := client.ListTools()
	if err != nil {
		client.Close()
		return fmt.Errorf("获取工具列表失败: %w", err)
	}

	toolNames := make([]string, len(tools))
	for i, tool := range tools {
		toolNames[i] = tool.Name
	}
	log.Printf("   ✅ 工具列表：%v", toolNames)

	// 注册客户端和工具路由
	m.mu.Lock()
	m.clients[serverName] = client
	for _, tool := range tools {
		m.toolRouter[tool.Name] = serverName
	}
	m.mu.Unlock()

	// 如果是 sqlite 服务，记录当前数据库路径
	if serverName == "sqlite" && len(preparedConfig.Args) > 2 {
		globalManagerMu.Lock()
		currentDatabase = preparedConfig.Args[2]
		globalManagerMu.Unlock()
	}

	return nil
}

// ListAllTools 汇总所有服务器的工具
func (m *Manager) ListAllTools() ([]Tool, error) {
	m.mu.RLock()
	defer m.mu.RUnlock()

	var allTools []Tool

	for serverName, client := range m.clients {
		tools, err := client.ListTools()
		if err != nil {
			log.Printf("⚠️  获取服务 [%s] 工具列表失败: %v", serverName, err)
			continue
		}

		// 添加服务名前缀到描述
		for i := range tools {
			tools[i].Description = fmt.Sprintf("[%s] %s", serverName, tools[i].Description)
		}

		allTools = append(allTools, tools...)
	}

	return allTools, nil
}

// CallTool 根据路由表调用指定工具
func (m *Manager) CallTool(toolName string, arguments map[string]interface{}) (string, error) {
	m.mu.RLock()
	serverName, exists := m.toolRouter[toolName]
	if !exists {
		m.mu.RUnlock()
		return "", fmt.Errorf("⚠️ 未知工具：%s", toolName)
	}

	client, exists := m.clients[serverName]
	if !exists {
		m.mu.RUnlock()
		return "", fmt.Errorf("⚠️ 服务 [%s] 不存在", serverName)
	}
	m.mu.RUnlock()

	return client.CallTool(toolName, arguments)
}

// Close 关闭所有客户端并清理资源
func (m *Manager) Close() error {
	m.mu.Lock()
	defer m.mu.Unlock()

	for name, client := range m.clients {
		if err := client.Close(); err != nil {
			log.Printf("⚠️  关闭服务 [%s] 失败: %v", name, err)
		}
	}

	m.clients = make(map[string]*Client)
	m.toolRouter = make(map[string]string)

	log.Println("✅ MCP 管理器已关闭")
	return nil
}

// GetClient 获取指定名称的客户端
func (m *Manager) GetClient(serverName string) (*Client, bool) {
	m.mu.RLock()
	defer m.mu.RUnlock()
	client, exists := m.clients[serverName]
	return client, exists
}

// GetConnectedServers 获取所有已连接的服务名列表
func (m *Manager) GetConnectedServers() []string {
	m.mu.RLock()
	defer m.mu.RUnlock()

	servers := make([]string, 0, len(m.clients))
	for name := range m.clients {
		servers = append(servers, name)
	}
	return servers
}

// 全局单例
var (
	globalManager     *Manager
	globalManagerOnce sync.Once
	globalManagerMu   sync.RWMutex
)

// InitGlobalManager 初始化全局 MCP 管理器（单例）
func InitGlobalManager(workspaceFolder string) error {
	var initErr error

	globalManagerOnce.Do(func() {
		if workspaceFolder == "" {
			// 默认使用当前目录的上一级目录（项目根目录）
			workspaceFolder = filepath.Join(".", "..")
		}

		log.Printf("🚀 初始化 MCP 管理器，工作目录: %s", workspaceFolder)

		manager := NewManager(workspaceFolder)
		if err := manager.ConnectFromMCPJSON(); err != nil {
			initErr = err
			return
		}

		globalManagerMu.Lock()
		globalManager = manager
		globalManagerMu.Unlock()

		log.Println("✅ MCP 管理器初始化完成")
	})

	return initErr
}

// GetGlobalManager 获取全局 MCP 管理器
func GetGlobalManager() *Manager {
	globalManagerMu.RLock()
	defer globalManagerMu.RUnlock()
	return globalManager
}

// CloseGlobalManager 关闭全局 MCP 管理器
func CloseGlobalManager() error {
	globalManagerMu.Lock()
	defer globalManagerMu.Unlock()

	if globalManager != nil {
		if err := globalManager.Close(); err != nil {
			return err
		}
		globalManager = nil
	}

	return nil
}

// WithContext 创建带上下文的管理器（用于请求级别的生命周期管理）
func (m *Manager) WithContext(ctx context.Context) *Manager {
	// 这里可以扩展为带上下文的管理器
	// 目前直接返回自身
	return m
}

var currentDatabase string

// GetCurrentDatabase 获取当前数据库路径
func GetCurrentDatabase() string {
	globalManagerMu.RLock()
	defer globalManagerMu.RUnlock()
	return currentDatabase
}

// SwitchDatabase 切换数据库
func SwitchDatabase(dbPath string) error {
	globalManagerMu.Lock()
	defer globalManagerMu.Unlock()

	if globalManager == nil {
		return fmt.Errorf("MCP 管理器未初始化")
	}

	// 获取 sqlite 客户端
	client, exists := globalManager.clients["sqlite"]
	if !exists {
		return fmt.Errorf("sqlite 服务未连接")
	}

	// 关闭旧连接
	client.Close()

	// 重新连接新数据库
	config := ServerConfig{
		Command: "uvx",
		Args:    []string{"mcp-server-sqlite", "--db-path", dbPath},
	}

	preparedConfig, err := PrepareServerConfig("sqlite", config, globalManager.workspaceFolder)
	if err != nil {
		return fmt.Errorf("准备配置失败: %w", err)
	}

	newClient, err := NewClient("sqlite", preparedConfig.Command, preparedConfig.Args, preparedConfig.Env)
	if err != nil {
		return fmt.Errorf("创建客户端失败: %w", err)
	}

	if err := newClient.Initialize(); err != nil {
		newClient.Close()
		return fmt.Errorf("初始化失败: %w", err)
	}

	// 更新客户端
	globalManager.clients["sqlite"] = newClient
	currentDatabase = dbPath

	log.Printf("✅ 数据库已切换至: %s", dbPath)
	return nil
}
