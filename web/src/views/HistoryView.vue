<template>
  <div class="history-layout">
    <header class="history-header">
      <h2>历史记录</h2>
      <span class="count">共 {{ sessions.length }} 条对话</span>
    </header>

    <!-- 加载中 -->
    <div v-if="loading" class="state-center">
      <span class="spin big">⟳</span>
      <p>加载中...</p>
    </div>

    <!-- 空状态 -->
    <div v-else-if="sessions.length === 0" class="state-center">
      <svg width="64" height="64" viewBox="0 0 24 24" fill="none" opacity="0.3">
        <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="1.5" />
        <path d="M12 7v5l3 3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" />
      </svg>
      <p>暂无历史记录</p>
      <RouterLink to="/chat" class="btn-link">开始第一次对话 →</RouterLink>
    </div>

    <!-- 会话列表 -->
    <div v-else class="session-list">
      <div v-for="s in sessions" :key="s.session_id" class="session-card" @click="openSession(s.session_id)">
        <div class="card-icon">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
            <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
          </svg>
        </div>
        <div class="card-body">
          <p class="card-title">{{ s.title }}</p>
          <p class="card-meta">
            <span>{{ formatTime(s.updated_at) }}</span>
            <span class="dot">·</span>
            <span>{{ s.message_count }} 条消息</span>
          </p>
        </div>
        <button class="btn-delete" title="删除" @click.stop="confirmDelete(s.session_id)">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="3 6 5 6 21 6" />
            <path d="M19 6l-1 14H6L5 6" />
            <path d="M10 11v6M14 11v6" />
            <path d="M9 6V4h6v2" />
          </svg>
        </button>
      </div>
    </div>

    <!-- 删除确认弹窗 -->
    <Teleport to="body">
      <div v-if="deleteTarget" class="modal-overlay" @click.self="deleteTarget = null">
        <div class="modal">
          <h3>删除对话</h3>
          <p>确认删除这条历史记录？此操作不可撤销。</p>
          <div class="modal-actions">
            <button class="btn-cancel" @click="deleteTarget = null">取消</button>
            <button class="btn-confirm" @click="doDelete">删除</button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, RouterLink } from 'vue-router'
import { getHistory, deleteSession } from '@/api'
import type { SessionSummary } from '@/api'

const router = useRouter()
const sessions = ref<SessionSummary[]>([])
const loading = ref(true)
const deleteTarget = ref<string | null>(null)

onMounted(fetchHistory)

async function fetchHistory() {
  loading.value = true
  try {
    sessions.value = await getHistory()
  } finally {
    loading.value = false
  }
}

function openSession(id: string) {
  router.push({ path: `/chat/${id}`, query: { from: 'history' } })
}

function confirmDelete(id: string) {
  console.log('confirmDelete 被调用，id:', id)
  deleteTarget.value = id
  console.log('deleteTarget 设置为:', deleteTarget.value)
}

async function doDelete() {
  console.log('doDelete 被调用，deleteTarget:', deleteTarget.value)
  if (!deleteTarget.value) return
  try {
    await deleteSession(deleteTarget.value)
    console.log('删除成功')
    deleteTarget.value = null
    await fetchHistory()
  } catch (error) {
    console.error('删除失败:', error)
    alert('删除失败，请重试')
  }
}

function formatTime(iso: string): string {
  const d = new Date(iso)
  const now = new Date()
  const diff = now.getTime() - d.getTime()
  const mins = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)
  if (mins < 1) return '刚刚'
  if (mins < 60) return `${mins} 分钟前`
  if (hours < 24) return `${hours} 小时前`
  if (days < 7) return `${days} 天前`
  return d.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' })
}
</script>

<style scoped>
.history-layout {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--color-bg);
}

.history-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 24px;
  border-bottom: 1px solid var(--color-border);
  background: var(--color-sidebar);
  flex-shrink: 0;
}

.history-header h2 {
  font-size: 1rem;
  font-weight: 600;
}

.count {
  font-size: 0.8rem;
  color: var(--color-text-muted);
  background: var(--color-panel);
  padding: 2px 10px;
  border-radius: 20px;
  border: 1px solid var(--color-border);
}

/* 空/加载状态 */
.state-center {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  color: var(--color-text-muted);
}

.spin {
  display: inline-block;
  animation: spin 0.8s linear infinite;
}

.big {
  font-size: 2rem;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.btn-link {
  color: var(--color-primary);
  text-decoration: none;
  font-size: 0.9rem;
}

.btn-link:hover {
  text-decoration: underline;
}

/* 列表 */
.session-list {
  flex: 1;
  overflow-y: auto;
  padding: 20px 24px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.session-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 16px;
  background: var(--color-panel);
  border: 1px solid var(--color-border);
  border-radius: var(--radius);
  cursor: pointer;
  transition: border-color 0.15s, background 0.15s;
}

.session-card:hover {
  border-color: var(--color-primary);
  background: rgba(88, 166, 255, 0.04);
}

.card-icon {
  width: 38px;
  height: 38px;
  border-radius: 8px;
  background: rgba(88, 166, 255, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-primary);
  flex-shrink: 0;
}

.card-body {
  flex: 1;
  min-width: 0;
}

.card-title {
  font-size: 0.925rem;
  font-weight: 500;
  color: var(--color-text);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  margin-bottom: 4px;
}

.card-meta {
  font-size: 0.78rem;
  color: var(--color-text-muted);
  display: flex;
  gap: 6px;
  align-items: center;
}

.dot {
  opacity: 0.5;
}

.btn-delete {
  width: 30px;
  height: 30px;
  border-radius: 6px;
  background: transparent;
  border: 1px solid transparent;
  color: var(--color-text-muted);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.15s;
  flex-shrink: 0;
  opacity: 0;
}

.session-card:hover .btn-delete {
  opacity: 1;
}

.btn-delete:hover {
  background: rgba(248, 81, 73, 0.12);
  border-color: rgba(248, 81, 73, 0.3);
  color: var(--color-danger);
}

/* 弹窗 */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 999;
  backdrop-filter: blur(4px);
}

.modal {
  background: var(--color-panel);
  border: 1px solid var(--color-border);
  border-radius: 14px;
  padding: 28px;
  width: 360px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.4);
}

.modal h3 {
  font-size: 1.05rem;
  margin-bottom: 10px;
}

.modal p {
  color: var(--color-text-muted);
  font-size: 0.9rem;
  margin-bottom: 24px;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.btn-cancel {
  padding: 8px 18px;
  background: var(--color-ai-bubble);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  color: var(--color-text);
  cursor: pointer;
  font-size: 0.875rem;
  transition: background 0.15s;
}

.btn-cancel:hover {
  background: var(--color-panel);
}

.btn-confirm {
  padding: 8px 18px;
  background: var(--color-danger);
  border: none;
  border-radius: 8px;
  color: #fff;
  cursor: pointer;
  font-size: 0.875rem;
  transition: opacity 0.15s;
}

.btn-confirm:hover {
  opacity: 0.85;
}
</style>