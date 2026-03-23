// Package storage 对话历史存储（内存 + JSON 文件持久化）
package storage

import (
	"chatbi-backend/models"
	"encoding/json"
	"os"
	"path/filepath"
	"sort"
	"sync"
	"time"

	"github.com/google/uuid"
)

var (
	historyFile = filepath.Join("llm_outputs", "chat_history.json")
	store       = make(map[string]*models.ChatSession)
	storeMutex  sync.RWMutex
)

func init() {
	loadStore()
}

// loadStore 从文件加载历史记录
func loadStore() {
	storeMutex.Lock()
	defer storeMutex.Unlock()

	data, err := os.ReadFile(historyFile)
	if err != nil {
		if !os.IsNotExist(err) {
			// 文件读取失败但不是不存在错误，记录日志
			return
		}
		// 文件不存在，使用空 store
		return
	}

	var sessions map[string]*models.ChatSession
	if err := json.Unmarshal(data, &sessions); err != nil {
		return
	}

	store = sessions
}

// saveStore 保存到文件（外部调用）
func saveStore() error {
	storeMutex.RLock()
	defer storeMutex.RUnlock()
	return saveStoreUnsafe()
}

// saveStoreUnsafe 保存到文件（内部调用，调用方需要持有锁）
func saveStoreUnsafe() error {
	// 确保目录存在
	dir := filepath.Dir(historyFile)
	if err := os.MkdirAll(dir, 0755); err != nil {
		return err
	}

	data, err := json.MarshalIndent(store, "", "  ")
	if err != nil {
		return err
	}

	return os.WriteFile(historyFile, data, 0644)
}

// CreateSession 创建新会话
func CreateSession(firstMessage string) (*models.ChatSession, error) {
	sessionID := uuid.New().String()
	now := time.Now()

	title := firstMessage
	if len(title) > 30 {
		title = title[:30] + "..."
	}

	session := &models.ChatSession{
		SessionID: sessionID,
		Title:     title,
		CreatedAt: now,
		UpdatedAt: now,
		Messages:  []models.ChatMessage{},
	}

	storeMutex.Lock()
	store[sessionID] = session
	err := saveStoreUnsafe()
	storeMutex.Unlock()

	if err != nil {
		return nil, err
	}

	return session, nil
}

// GetSession 获取会话
func GetSession(sessionID string) *models.ChatSession {
	storeMutex.RLock()
	defer storeMutex.RUnlock()

	return store[sessionID]
}

// GetAllSessions 获取所有会话（按更新时间倒序）
func GetAllSessions() []*models.ChatSession {
	storeMutex.RLock()
	defer storeMutex.RUnlock()

	sessions := make([]*models.ChatSession, 0, len(store))
	for _, session := range store {
		sessions = append(sessions, session)
	}

	// 按更新时间倒序排序
	sort.Slice(sessions, func(i, j int) bool {
		return sessions[i].UpdatedAt.After(sessions[j].UpdatedAt)
	})

	return sessions
}

// AppendMessage 追加消息到会话
func AppendMessage(sessionID, role, content string, toolCalls []models.ToolCallInfo) (*models.ChatSession, error) {
	storeMutex.Lock()
	defer storeMutex.Unlock()

	session, exists := store[sessionID]
	if !exists {
		return nil, nil
	}

	msg := models.ChatMessage{
		Role:      role,
		Content:   content,
		Timestamp: time.Now(),
		ToolCalls: toolCalls,
	}

	session.Messages = append(session.Messages, msg)
	session.UpdatedAt = time.Now()

	if err := saveStoreUnsafe(); err != nil {
		return nil, err
	}

	return session, nil
}

// DeleteSession 删除会话
func DeleteSession(sessionID string) bool {
	storeMutex.Lock()
	defer storeMutex.Unlock()

	if _, exists := store[sessionID]; !exists {
		return false
	}

	delete(store, sessionID)
	saveStoreUnsafe()

	return true
}
