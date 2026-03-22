// Package mcp MCP 配置加载
package mcp

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"strings"
)

// MCPConfig MCP 配置文件结构
type MCPConfig struct {
	Servers map[string]ServerConfig `json:"servers"`
}

// ServerConfig 单个 MCP 服务器配置
type ServerConfig struct {
	Command  string            `json:"command"`
	Args     []string          `json:"args"`
	Env      map[string]string `json:"env,omitempty"`
	EnvFile  string            `json:"envFile,omitempty"`
	Disabled bool              `json:"disabled,omitempty"`
}

// LoadMCPConfig 从指定路径加载 MCP 配置文件
func LoadMCPConfig(configPath string) (*MCPConfig, error) {
	// 读取文件内容
	data, err := os.ReadFile(configPath)
	if err != nil {
		return nil, fmt.Errorf("读取配置文件失败: %w", err)
	}

	// 移除 JSON 注释 (// 开头的行)
	content := removeJSONComments(string(data))

	// 解析 JSON
	var config MCPConfig
	if err := json.Unmarshal([]byte(content), &config); err != nil {
		return nil, fmt.Errorf("解析配置文件失败: %w", err)
	}

	return &config, nil
}

// removeJSONComments 移除 JSON 中的注释行
func removeJSONComments(jsonStr string) string {
	// 移除 // 注释（但不移除字符串中的 //）
	re := regexp.MustCompile(`(?m)^\s*//.*$`)
	return re.ReplaceAllString(jsonStr, "")
}

// ExpandVariables 展开配置中的变量占位符
// 支持 ${workspaceFolder} 和 ${env:VAR} 格式
func ExpandVariables(s string, workspaceFolder string, env map[string]string) string {
	// 替换 ${workspaceFolder}
	s = strings.ReplaceAll(s, "${workspaceFolder}", workspaceFolder)

	// 替换 ${env:VAR}
	envRe := regexp.MustCompile(`\$\{env:([^}]+)\}`)
	s = envRe.ReplaceAllStringFunc(s, func(match string) string {
		// 提取变量名
		varName := envRe.FindStringSubmatch(match)[1]
		// 先从自定义 env map 查找，再从系统环境变量查找
		if val, ok := env[varName]; ok {
			return val
		}
		if val := os.Getenv(varName); val != "" {
			return val
		}
		// 未找到则保持原样
		return match
	})

	return s
}

// LoadEnvFile 加载 .env 文件到 map
func LoadEnvFile(envFilePath string) (map[string]string, error) {
	env := make(map[string]string)

	data, err := os.ReadFile(envFilePath)
	if err != nil {
		return env, err
	}

	lines := strings.Split(string(data), "\n")
	for _, line := range lines {
		line = strings.TrimSpace(line)
		// 跳过空行和注释
		if line == "" || strings.HasPrefix(line, "#") {
			continue
		}

		// 解析 KEY=VALUE
		parts := strings.SplitN(line, "=", 2)
		if len(parts) == 2 {
			key := strings.TrimSpace(parts[0])
			value := strings.TrimSpace(parts[1])
			env[key] = value
		}
	}

	return env, nil
}

// PrepareServerConfig 准备服务器配置，展开所有变量
func PrepareServerConfig(serverName string, config ServerConfig, workspaceFolder string) (ServerConfig, error) {
	// 创建环境变量 map（合并系统环境变量和自定义 env）
	env := make(map[string]string)
	for k, v := range config.Env {
		env[k] = v
	}

	// 加载 envFile（如果指定）
	if config.EnvFile != "" {
		envFilePath := ExpandVariables(config.EnvFile, workspaceFolder, env)
		if envData, err := LoadEnvFile(envFilePath); err == nil {
			for k, v := range envData {
				env[k] = v
			}
		}
	}

	// 展开 command
	config.Command = ExpandVariables(config.Command, workspaceFolder, env)

	// 展开 args
	for i, arg := range config.Args {
		config.Args[i] = ExpandVariables(arg, workspaceFolder, env)
	}

	// 添加系统环境变量到 env
	for _, e := range os.Environ() {
		pair := strings.SplitN(e, "=", 2)
		if len(pair) == 2 {
			key := pair[0]
			// 只添加不存在的环境变量（自定义 env 优先）
			if _, exists := env[key]; !exists {
				env[key] = pair[1]
			}
		}
	}

	config.Env = env
	return config, nil
}

// GetDefaultConfigPath 获取默认配置文件路径
func GetDefaultConfigPath(workspaceFolder string) string {
	return filepath.Join(workspaceFolder, ".vscode", "mcp.json")
}
