// Package mcp MCP stdio 客户端实现
package mcp

import (
	"bufio"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"os/exec"
	"sync"
	"sync/atomic"
	"time"
)

// Client MCP stdio 客户端
type Client struct {
	serverName string
	cmd        *exec.Cmd
	stdin      io.WriteCloser
	stdout     io.ReadCloser
	stderr     io.ReadCloser

	// JSON-RPC 请求 ID 计数器
	requestID  atomic.Int64

	// 响应通道映射（用于异步请求/响应）
	pendingReqs sync.Map // map[interface{}]chan *JSONRPCResponse

	// 客户端状态
	initialized bool
	mu          sync.RWMutex

	// 上下文
	ctx    context.Context
	cancel context.CancelFunc
}

// NewClient 创建新的 MCP 客户端
func NewClient(serverName string, command string, args []string, env map[string]string) (*Client, error) {
	ctx, cancel := context.WithCancel(context.Background())

	// 创建命令
	cmd := exec.CommandContext(ctx, command, args...)

	// 设置环境变量
	if env != nil {
		envList := make([]string, 0, len(env))
		for k, v := range env {
			envList = append(envList, fmt.Sprintf("%s=%s", k, v))
		}
		cmd.Env = envList
	}

	// 创建管道
	stdin, err := cmd.StdinPipe()
	if err != nil {
		cancel()
		return nil, fmt.Errorf("创建 stdin 管道失败: %w", err)
	}

	stdout, err := cmd.StdoutPipe()
	if err != nil {
		cancel()
		return nil, fmt.Errorf("创建 stdout 管道失败: %w", err)
	}

	stderr, err := cmd.StderrPipe()
	if err != nil {
		cancel()
		return nil, fmt.Errorf("创建 stderr 管道失败: %w", err)
	}

	client := &Client{
		serverName: serverName,
		cmd:        cmd,
		stdin:      stdin,
		stdout:     stdout,
		stderr:     stderr,
		ctx:        ctx,
		cancel:     cancel,
	}

	// 启动子进程
	if err := cmd.Start(); err != nil {
		cancel()
		return nil, fmt.Errorf("启动 MCP 服务失败: %w", err)
	}

	// 启动消息读取协程
	go client.readLoop()
	go client.logStderr()

	return client, nil
}

// readLoop 持续读取 stdout 的 JSON-RPC 响应
func (c *Client) readLoop() {
	scanner := bufio.NewScanner(c.stdout)
	// 设置更大的缓冲区以处理大型响应
	scanner.Buffer(make([]byte, 64*1024), 1024*1024)

	for scanner.Scan() {
		line := scanner.Bytes()

		var resp JSONRPCResponse
		if err := json.Unmarshal(line, &resp); err != nil {
			log.Printf("[%s] 解析响应失败: %v, 原始数据: %s", c.serverName, err, string(line))
			continue
		}

		// 查找对应的等待通道（处理 ID 类型转换：float64 → int64）
		var lookupID int64
		switch id := resp.ID.(type) {
		case float64:
			lookupID = int64(id)
		case int64:
			lookupID = id
		case int:
			lookupID = int64(id)
		default:
			log.Printf("[%s] 未知的响应 ID 类型: %T, 值: %v", c.serverName, resp.ID, resp.ID)
			continue
		}

		if ch, ok := c.pendingReqs.LoadAndDelete(lookupID); ok {
			respChan := ch.(chan *JSONRPCResponse)
			select {
			case respChan <- &resp:
			case <-c.ctx.Done():
				return
			}
		}
	}

	if err := scanner.Err(); err != nil {
		log.Printf("[%s] 读取 stdout 出错: %v", c.serverName, err)
	}
}

// logStderr 读取并记录 stderr 输出
func (c *Client) logStderr() {
	scanner := bufio.NewScanner(c.stderr)
	for scanner.Scan() {
		log.Printf("[%s stderr] %s", c.serverName, scanner.Text())
	}
}

// sendRequest 发送 JSON-RPC 请求并等待响应
func (c *Client) sendRequest(method string, params interface{}) (*JSONRPCResponse, error) {
	// 生成请求 ID
	reqID := c.requestID.Add(1)

	// 创建响应通道
	respChan := make(chan *JSONRPCResponse, 1)
	c.pendingReqs.Store(reqID, respChan)
	defer c.pendingReqs.Delete(reqID)

	// 构造请求
	req := JSONRPCRequest{
		JSONRPC: "2.0",
		ID:      reqID,
		Method:  method,
		Params:  params,
	}

	// 序列化请求
	reqData, err := json.Marshal(req)
	if err != nil {
		return nil, fmt.Errorf("序列化请求失败: %w", err)
	}

	// 发送请求（每条消息一行）
	c.mu.Lock()
	_, err = c.stdin.Write(append(reqData, '\n'))
	c.mu.Unlock()
	if err != nil {
		return nil, fmt.Errorf("发送请求失败: %w", err)
	}

	// 等待响应（30秒超时）
	timeout := time.After(30 * time.Second)
	select {
	case resp := <-respChan:
		if resp.Error != nil {
			return nil, fmt.Errorf("RPC 错误 [%d]: %s", resp.Error.Code, resp.Error.Message)
		}
		return resp, nil
	case <-timeout:
		return nil, fmt.Errorf("请求超时（30秒）")
	case <-c.ctx.Done():
		return nil, fmt.Errorf("客户端已关闭")
	}
}

// Initialize 初始化 MCP 连接
func (c *Client) Initialize() error {
	params := InitializeRequest{
		ProtocolVersion: "2024-11-05",
		Capabilities: map[string]interface{}{
			"tools": map[string]interface{}{},
		},
		ClientInfo: ClientInfo{
			Name:    "chatbi-go-backend",
			Version: "1.0.0",
		},
	}

	resp, err := c.sendRequest("initialize", params)
	if err != nil {
		return fmt.Errorf("初始化失败: %w", err)
	}

	// 解析初始化结果
	var result InitializeResult
	resultData, _ := json.Marshal(resp.Result)
	if err := json.Unmarshal(resultData, &result); err != nil {
		return fmt.Errorf("解析初始化结果失败: %w", err)
	}

	c.mu.Lock()
	c.initialized = true
	c.mu.Unlock()

	log.Printf("[%s] ✅ 初始化成功: %s v%s", c.serverName, result.ServerInfo.Name, result.ServerInfo.Version)

	// 发送 initialized 通知
	notification := JSONRPCRequest{
		JSONRPC: "2.0",
		Method:  "notifications/initialized",
	}
	notifData, _ := json.Marshal(notification)
	c.mu.Lock()
	c.stdin.Write(append(notifData, '\n'))
	c.mu.Unlock()

	return nil
}

// ListTools 列出所有可用工具
func (c *Client) ListTools() ([]Tool, error) {
	c.mu.RLock()
	if !c.initialized {
		c.mu.RUnlock()
		return nil, fmt.Errorf("客户端未初始化")
	}
	c.mu.RUnlock()

	resp, err := c.sendRequest("tools/list", nil)
	if err != nil {
		return nil, fmt.Errorf("获取工具列表失败: %w", err)
	}

	// 解析工具列表
	var result ListToolsResult
	resultData, _ := json.Marshal(resp.Result)
	if err := json.Unmarshal(resultData, &result); err != nil {
		return nil, fmt.Errorf("解析工具列表失败: %w", err)
	}

	return result.Tools, nil
}

// CallTool 调用指定工具
func (c *Client) CallTool(toolName string, arguments map[string]interface{}) (string, error) {
	c.mu.RLock()
	if !c.initialized {
		c.mu.RUnlock()
		return "", fmt.Errorf("客户端未初始化")
	}
	c.mu.RUnlock()

	params := CallToolRequest{
		Name:      toolName,
		Arguments: arguments,
	}

	resp, err := c.sendRequest("tools/call", params)
	if err != nil {
		return "", fmt.Errorf("调用工具失败: %w", err)
	}

	// 解析工具调用结果
	var result CallToolResult
	resultData, _ := json.Marshal(resp.Result)
	if err := json.Unmarshal(resultData, &result); err != nil {
		return "", fmt.Errorf("解析工具结果失败: %w", err)
	}

	// 提取文本内容
	if len(result.Content) > 0 {
		return result.Content[0].Text, nil
	}

	return "", nil
}

// Close 关闭客户端并清理资源
func (c *Client) Close() error {
	c.cancel()

	// 关闭 stdin（触发子进程退出）
	if c.stdin != nil {
		c.stdin.Close()
	}

	// 等待进程结束
	if c.cmd != nil && c.cmd.Process != nil {
		c.cmd.Wait()
	}

	return nil
}

// IsInitialized 检查客户端是否已初始化
func (c *Client) IsInitialized() bool {
	c.mu.RLock()
	defer c.mu.RUnlock()
	return c.initialized
}
