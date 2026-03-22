// Package handlers HTTP 处理器 - 模型管理
package handlers

import (
	"chatbi-backend/config"
	"net/http"

	"github.com/gin-gonic/gin"
)

var modelManager = config.GetModelManager()

// GetModels 获取所有可用模型列表
func GetModels(c *gin.Context) {
	models := modelManager.GetAllModels()
	currentID := modelManager.GetCurrentModelID()

	c.JSON(http.StatusOK, gin.H{
		"code":    200,
		"message": "success",
		"data": gin.H{
			"models":  models,
			"current": currentID,
		},
	})
}

// SwitchModel 切换当前使用的模型
func SwitchModel(c *gin.Context) {
	var req struct {
		ModelID string `json:"model_id" binding:"required"`
	}

	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{
			"code":    400,
			"message": "缺少 model_id 参数",
		})
		return
	}

	success := modelManager.SetCurrentModel(req.ModelID)
	if !success {
		c.JSON(http.StatusNotFound, gin.H{
			"code":    404,
			"message": "模型不存在",
		})
		return
	}

	c.JSON(http.StatusOK, gin.H{
		"code":    200,
		"message": "切换成功",
		"data": gin.H{
			"current": req.ModelID,
		},
	})
}
