// Package handlers 数据源管理
package handlers

import (
	"chatbi-backend/mcp"
	"io/ioutil"
	"net/http"
	"path/filepath"
	"strings"

	"github.com/gin-gonic/gin"
)

// GetDataSources 获取数据源列表
func GetDataSources(c *gin.Context) {
	dataDir := "../data"
	files, err := ioutil.ReadDir(dataDir)
	if err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{
			"code":    500,
			"message": "读取数据目录失败",
		})
		return
	}

	var dataSources []map[string]string
	for _, file := range files {
		if !file.IsDir() && strings.HasSuffix(file.Name(), ".db") {
			name := strings.TrimSuffix(file.Name(), ".db")
			dataSources = append(dataSources, map[string]string{
				"filename": file.Name(),
				"name":     name,
			})
		}
	}

	// 获取当前数据源
	currentDB := mcp.GetCurrentDatabase()
	currentFilename := filepath.Base(currentDB)

	c.JSON(http.StatusOK, gin.H{
		"code":    200,
		"message": "success",
		"data": gin.H{
			"datasources": dataSources,
			"current":     currentFilename,
		},
	})
}

// SwitchDataSource 切换数据源
func SwitchDataSource(c *gin.Context) {
	var req struct {
		Filename string `json:"filename"`
	}
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{
			"code":    400,
			"message": "参数错误",
		})
		return
	}

	// 构建完整路径
	dbPath, _ := filepath.Abs("../data/" + req.Filename)

	// 切换数据源
	if err := mcp.SwitchDatabase(dbPath); err != nil {
		c.JSON(http.StatusInternalServerError, gin.H{
			"code":    500,
			"message": "切换数据源失败: " + err.Error(),
		})
		return
	}

	c.JSON(http.StatusOK, gin.H{
		"code":    200,
		"message": "切换成功",
	})
}
