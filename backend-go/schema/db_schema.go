// Package schema 数据库结构文档加载模块
package schema

import (
	"log"
	"os"
	"path/filepath"
	"sync"
)

const (
	// 最大字符数（约 12000 token 以内）
	maxChars = 30000
)

var (
	schemaCache string
	schemaMutex sync.Once
)

// GetSchemaPrompt 返回 dataStructure.md 的内容（带长度保护）
// 多次调用只读一次文件
func GetSchemaPrompt() string {
	schemaMutex.Do(func() {
		// 从 backend-go 目录向上一级到项目根目录
		schemaFile := filepath.Join("..", "dataStructure.md")
		log.Printf("[Schema] 尝试读取数据库文档: %s", schemaFile)

		data, err := os.ReadFile(schemaFile)
		if err != nil {
			log.Printf("[Schema] 读取失败: %v", err)
			schemaCache = "（未找到 dataStructure.md，请先探索表结构）"
			return
		}

		content := string(data)
		log.Printf("[Schema] 成功读取数据库文档，大小: %d 字节", len(content))

		// 超长时截断并提示
		if len(content) > maxChars {
			content = content[:maxChars] + "\n\n...（文档已截断，详情请调用 describe_table 查询）"
			log.Printf("[Schema] 文档已截断到 %d 字符", maxChars)
		}

		schemaCache = content
	})

	return schemaCache
}
