// Package config 模型配置管理
package config

import (
	"chatbi-backend/models"
	"sync"
)

// ModelConfig 单个模型配置
type ModelConfig struct {
	ID          string `json:"id"`
	Name        string `json:"name"`
	Provider    string `json:"provider"`
	APIKey      string `json:"api_key"`
	BaseURL     string `json:"base_url"`
	Model       string `json:"model"`
	Description string `json:"description"`
	Icon        string `json:"icon"`
}

// 预定义的模型配置
var predefinedModels = []ModelConfig{
	{
		ID:          "deepseek",
		Name:        "DeepSeek",
		Provider:    "deepseek",
		APIKey:      "sk-7e00562ef0864ef4bb6a70ba1865e7f0",
		BaseURL:     "https://api.deepseek.com/v1",
		Model:       "deepseek-chat",
		Description: "DeepSeek 深度求索 - 高性价比推理模型",
		Icon:        "🔷",
	},
	{
		ID:          "claude",
		Name:        "Claude Sonnet 4.5",
		Provider:    "openai", // New API 网关使用 OpenAI 兼容格式
		APIKey:      "sk-MNph27R0prmPo3xYQ3ALwiHRUMcZY1PLU2FAEf0Q6LL3za6E",
		BaseURL:     "https://code.o2oe.net/v1",
		Model:       "claude-sonnet-4-5-20250929",
		Description: "Claude 4.5 - Anthropic 最新旗舰模型",
		Icon:        "🤖",
	},
	{
		ID:          "qwen",
		Name:        "通义千问",
		Provider:    "qwen",
		APIKey:      "sk-52f4672926f2496aa8973fdb0fcd7b91",
		BaseURL:     "https://dashscope.aliyuncs.com/compatible-mode/v1",
		Model:       "qwen-max",
		Description: "通义千问 - 阿里云大模型",
		Icon:        "🌟",
	},
}

// ModelManager 模型管理器（单例）
type ModelManager struct {
	currentModelID string
	mu             sync.RWMutex
}

var (
	managerInstance *ModelManager
	managerOnce     sync.Once
)

// GetModelManager 获取模型管理器单例
func GetModelManager() *ModelManager {
	managerOnce.Do(func() {
		managerInstance = &ModelManager{
			currentModelID: "deepseek", // 默认使用 DeepSeek（配置正确且可用）
		}
	})
	return managerInstance
}

// GetAllModels 获取所有可用模型（不包含敏感信息）
func (m *ModelManager) GetAllModels() []models.ModelInfo {
	result := make([]models.ModelInfo, len(predefinedModels))
	for i, model := range predefinedModels {
		result[i] = models.ModelInfo{
			ID:          model.ID,
			Name:        model.Name,
			Description: model.Description,
			Icon:        model.Icon,
		}
	}
	return result
}

// GetCurrentModelID 获取当前使用的模型 ID
func (m *ModelManager) GetCurrentModelID() string {
	m.mu.RLock()
	defer m.mu.RUnlock()
	return m.currentModelID
}

// SetCurrentModel 设置当前使用的模型
func (m *ModelManager) SetCurrentModel(modelID string) bool {
	for _, model := range predefinedModels {
		if model.ID == modelID {
			m.mu.Lock()
			m.currentModelID = modelID
			m.mu.Unlock()
			return true
		}
	}
	return false
}

// GetCurrentConfig 获取当前模型的完整配置
func (m *ModelManager) GetCurrentConfig() *ModelConfig {
	m.mu.RLock()
	currentID := m.currentModelID
	m.mu.RUnlock()

	return m.GetConfigByID(currentID)
}

// GetConfigByID 根据 ID 获取模型配置
func (m *ModelManager) GetConfigByID(modelID string) *ModelConfig {
	for _, model := range predefinedModels {
		if model.ID == modelID {
			return &model
		}
	}
	return nil
}

// BuildModelName 根据 provider 自动拼装 LiteLLM 的 model 字符串
func BuildModelName(provider, model string) string {
	if len(model) > 0 && (model[0] == '/' || contains(model, "/")) {
		return model
	}

	// DeepSeek API 不需要前缀，直接使用模型名
	if provider == "deepseek" {
		return model
	}

	prefixMap := map[string]string{
		"claude":     "anthropic",
		"anthropic":  "anthropic",
		"gemini":     "gemini",
		"openrouter": "openrouter",
		"ollama":     "ollama",
		"azure":      "azure",
		"openai":     "openai",
		"qwen":       "openai",
		"tongyi":     "openai",
	}

	if prefix, ok := prefixMap[provider]; ok {
		return prefix + "/" + model
	}

	return model
}

func contains(s, substr string) bool {
	for i := 0; i < len(s); i++ {
		if s[i] == '/' {
			return true
		}
	}
	return false
}
