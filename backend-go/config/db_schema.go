// Package config 数据库结构文档加载模块
package config

import (
	"os"
	// "path/filepath"
	"sync"
)

var (
	schemaCache     string
	schemaCacheLock sync.Once
	schemaFile      = "dataStructure.md"
	maxChars        = 30000
)

// GetSchemaPrompt 返回 dataStructure.md 的内容（带长度保护）
// 多次调用只读一次文件
func GetSchemaPrompt() string {
	schemaCacheLock.Do(func() {
		loadSchema()
	})
	return schemaCache
}

func loadSchema() {
	if _, err := os.Stat(schemaFile); os.IsNotExist(err) {
		schemaCache = "（未找到 dataStructure.md，请先探索表结构）"
		return
	}

	data, err := os.ReadFile(schemaFile)
	if err != nil {
		schemaCache = "（读取 dataStructure.md 失败）"
		return
	}

	content := string(data)

	// 超长时截断并提示
	if len(content) > maxChars {
		content = content[:maxChars] + "\n\n...（文档已截断，详情请调用 describe_table 查询）"
	}

	schemaCache = content
}

// ReloadSchema 强制重新从文件加载（文件更新后调用）
func ReloadSchema() string {
	schemaCacheLock = sync.Once{} // 重置 Once
	loadSchema()
	return schemaCache
}
