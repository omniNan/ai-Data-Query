// Package handlers HTTP 处理器 - 历史记录管理
package handlers

import (
	"chatbi-backend/storage"
	"net/http"

	"github.com/gin-gonic/gin"
)

// GetHistory 获取所有会话列表（不含消息内容）
func GetHistory(c *gin.Context) {
	sessions := storage.GetAllSessions()

	data := make([]gin.H, len(sessions))
	for i, s := range sessions {
		data[i] = gin.H{
			"session_id":    s.SessionID,
			"title":         s.Title,
			"created_at":    s.CreatedAt.Format("2006-01-02T15:04:05Z07:00"),
			"updated_at":    s.UpdatedAt.Format("2006-01-02T15:04:05Z07:00"),
			"message_count": len(s.Messages),
		}
	}

	c.JSON(http.StatusOK, gin.H{
		"code":    200,
		"message": "success",
		"data":    data,
	})
}

// GetSessionDetail 获取单个会话的完整消息记录
func GetSessionDetail(c *gin.Context) {
	sessionID := c.Param("session_id")

	session := storage.GetSession(sessionID)
	if session == nil {
		c.JSON(http.StatusNotFound, gin.H{
			"code":    404,
			"message": "会话不存在",
		})
		return
	}

	c.JSON(http.StatusOK, gin.H{
		"code":    200,
		"message": "success",
		"data":    session,
	})
}

// DeleteSession 删除指定会话
func DeleteSession(c *gin.Context) {
	sessionID := c.Param("session_id")

	ok := storage.DeleteSession(sessionID)
	if !ok {
		c.JSON(http.StatusNotFound, gin.H{
			"code":    404,
			"message": "会话不存在",
		})
		return
	}

	c.JSON(http.StatusOK, gin.H{
		"code":    200,
		"message": "删除成功",
		"data":    nil,
	})
}
