<template>
  <div class="record-layout">
    <!-- 顶部标题栏 -->
    <header class="record-header">
      <h2>💬 聊天记录查询</h2>
      <p class="subtitle">使用 AI 自然语言查询聊天记录，例如："查找张三的图片消息"</p>
    </header>

    <!-- 消息展示区 -->
    <div class="messages-area" ref="messagesEl">
      <!-- 欢迎屏 -->
      <div v-if="!hasResults && !aiLoading" class="welcome">
        <div class="welcome-icon">
          <svg width="80" height="80" viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="12" r="10" stroke="#a0752d" stroke-width="1.5" fill="none" />
            <path d="M8 10h8M8 14h4" stroke="#a0752d" stroke-width="1.5" stroke-linecap="round" />
            <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"
                  stroke="#a0752d" stroke-width="1.2" fill="none" opacity="0.5" />
          </svg>
        </div>
        <h3>AI 驱动的聊天记录查询</h3>
        <p class="welcome-desc">在下方输入框中用自然语言描述你的查询需求</p>

        <div class="suggestions">
          <h4>💡 试试这些查询：</h4>
          <button
            v-for="(s, idx) in suggestions"
            :key="idx"
            class="suggestion"
            @click="useSuggestion(s)"
          >
            {{ s }}
          </button>
        </div>

        <div class="features">
          <div class="feature-item">
            <span class="feature-icon">🔍</span>
            <div>
              <strong>智能检索</strong>
              <p>按联系人、时间、类型自动筛选</p>
            </div>
          </div>
          <div class="feature-item">
            <span class="feature-icon">📊</span>
            <div>
              <strong>分类展示</strong>
              <p>自动按消息类型分组显示</p>
            </div>
          </div>
          <div class="feature-item">
            <span class="feature-icon">💬</span>
            <div>
              <strong>微信风格</strong>
              <p>还原真实聊天界面体验</p>
            </div>
          </div>
        </div>
      </div>

      <!-- AI 查询结果 -->
      <div v-if="aiLoading" class="ai-loading-state">
        <span class="spin">⟳</span>
        <p>AI 正在分析你的查询...</p>
        <div v-if="aiToolCalls.length" class="ai-tools">
          正在调用工具：<strong>{{ aiToolCalls.join(' · ') }}</strong>
        </div>
      </div>

      <!-- 结构化结果展示 -->
      <div v-if="aiParsedData" class="results-container">
        <div class="results-header">
          <h3>📊 查询结果</h3>
          <div class="results-meta">
            <span class="contact-badge">{{ aiParsedData.contact_name }}</span>
            <span class="total-badge">共 {{ totalMessages }} 条消息</span>
          </div>
        </div>
        <p class="query-desc">{{ aiParsedData.query_desc }}</p>

        <!-- 分页控件 -->
        <div v-if="totalMessages > pageSize" class="pagination-bar">
          <button class="page-btn" :disabled="currentPage === 1" @click="prevPage">
            ← 上一页
          </button>
          <span class="page-info">
            第 {{ currentPage }} / {{ totalPages }} 页（每页 {{ pageSize }} 条）
          </span>
          <button class="page-btn" :disabled="currentPage === totalPages" @click="nextPage">
            下一页 →
          </button>
        </div>

        <!-- 按类型分类展示（分页后的数据） -->
        <div v-for="(cat, idx) in paginatedCategories" :key="idx" class="category-section">
          <div class="category-header">
            <h4>{{ cat.label }}</h4>
            <span class="count-badge">{{ cat.displayCount }} / {{ cat.totalCount }} 条</span>
          </div>
          <div class="messages-list">
            <WxBubble
              v-for="(msg, mi) in cat.messages"
              :key="mi"
              :msg="msg"
            />
          </div>
        </div>

        <!-- 底部分页控件 -->
        <div v-if="totalMessages > pageSize" class="pagination-bar bottom">
          <button class="page-btn" :disabled="currentPage === 1" @click="prevPage">
            ← 上一页
          </button>
          <span class="page-info">
            第 {{ currentPage }} / {{ totalPages }} 页
          </span>
          <button class="page-btn" :disabled="currentPage === totalPages" @click="nextPage">
            下一页 →
          </button>
        </div>
      </div>

      <!-- 纯文本回复（无结构化数据时） -->
      <div v-if="aiResponse && !aiParsedData && !aiLoading" class="text-response">
        <div class="response-icon">ℹ️</div>
        <div class="response-content">{{ aiResponse }}</div>
      </div>
    </div>

    <!-- AI 查询输入区 -->
    <div class="ai-query-area">
      <div class="ai-input-box">
        <textarea
          ref="inputEl"
          v-model="aiQuery"
          placeholder="输入查询，例如：查找张三的所有图片消息、最近一周的通话记录、统计每个联系人的消息数..."
          :rows="inputRows"
          :disabled="aiLoading"
          @keydown.enter.exact.prevent="sendAiQuery"
          @keydown.shift.enter="() => {}"
          @input="adjustRows"
        />
        <button class="ai-send-btn" :disabled="aiLoading || !aiQuery.trim()" @click="sendAiQuery">
          <svg v-if="!aiLoading" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="22" y1="2" x2="11" y2="13" />
            <polygon points="22 2 15 22 11 13 2 9 22 2" />
          </svg>
          <span v-else class="spin">⟳</span>
        </button>
      </div>
      <p class="ai-hint">
        <span>Enter 发送 · Shift+Enter 换行</span>
        <button v-if="hasResults" class="clear-btn" @click="clearResults">清空结果</button>
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, onMounted } from 'vue'
import WxBubble from '@/components/WxBubble.vue'
import {
  recordChat,
  type RecordMessage,
  type ParsedMessages,
} from '@/api'

// ── AI 查询 ──
const aiQuery = ref('')
const aiLoading = ref(false)
const aiResponse = ref('')
const aiToolCalls = ref<string[]>([])
const aiParsedData = ref<ParsedMessages | null>(null)
const messagesEl = ref<HTMLElement | null>(null)
const inputEl = ref<HTMLTextAreaElement | null>(null)
const inputRows = ref(2)

// ── 分页状态 ──
const currentPage = ref(1)
const pageSize = ref(100)

const hasResults = computed(() => !!aiParsedData.value || !!aiResponse.value)

// 计算总消息数
const totalMessages = computed(() => {
  if (!aiParsedData.value) return 0
  return aiParsedData.value.categories.reduce((sum, cat) => sum + cat.messages.length, 0)
})

// 计算总页数
const totalPages = computed(() => {
  return Math.ceil(totalMessages.value / pageSize.value)
})

// 分页后的分类数据
const paginatedCategories = computed(() => {
  if (!aiParsedData.value) return []

  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value

  // 将所有分类的消息合并并分页
  let allMessages: RecordMessage[] = []
  aiParsedData.value.categories.forEach(cat => {
    allMessages = allMessages.concat(cat.messages)
  })

  const pagedMessages = allMessages.slice(start, end)

  // 按类型重新分组
  const grouped = new Map<string, RecordMessage[]>()
  pagedMessages.forEach(msg => {
    const type = msg.content_type
    if (!grouped.has(type)) {
      grouped.set(type, [])
    }
    grouped.get(type)!.push(msg)
  })

  // 构造分页后的分类数据
  return aiParsedData.value.categories
    .map(cat => {
      const msgs = grouped.get(cat.content_type) || []
      const totalCount = cat.messages.length
      return {
        label: cat.label,
        content_type: cat.content_type,
        totalCount: totalCount,
        displayCount: msgs.length,
        messages: msgs,
      }
    })
    .filter(cat => cat.messages.length > 0)
})

const suggestions = [
  '查找张三的所有图片消息',
  '最近一周的通话记录',
  '统计每个联系人的消息数量',
  '查看2024年1月的聊天记录',
  '找出所有语音消息',
  '查询包含"会议"关键词的消息',
]

function useSuggestion(text: string) {
  aiQuery.value = text
  inputEl.value?.focus()
}

function adjustRows() {
  const lines = aiQuery.value.split('\n').length
  inputRows.value = Math.min(Math.max(lines, 2), 6)
}

async function sendAiQuery() {
  const text = aiQuery.value.trim()
  if (!text || aiLoading.value) return

  aiLoading.value = true
  aiResponse.value = ''
  aiToolCalls.value = []
  aiParsedData.value = null
  currentPage.value = 1  // 重置到第一页

  try {
    await recordChat(text, [], (evt) => {
      if (evt.type === 'tool_start') {
        aiToolCalls.value = [...aiToolCalls.value, evt.tool]
      } else if (evt.type === 'tool_result') {
        aiToolCalls.value = aiToolCalls.value.filter((t) => t !== evt.tool)
      } else if (evt.type === 'answer') {
        aiResponse.value = evt.content
        aiParsedData.value = evt.parsed
        scrollTop()
      } else if (evt.type === 'done') {
        aiLoading.value = false
      } else if (evt.type === 'error') {
        aiResponse.value = `❌ 错误：${evt.message}`
        aiLoading.value = false
      }
    })
  } catch (e: unknown) {
    const err = e instanceof Error ? e.message : String(e)
    aiResponse.value = `❌ 请求失败：${err}`
    aiLoading.value = false
  }
}

function prevPage() {
  if (currentPage.value > 1) {
    currentPage.value--
    scrollTop()
  }
}

function nextPage() {
  if (currentPage.value < totalPages.value) {
    currentPage.value++
    scrollTop()
  }
}

function clearResults() {
  aiQuery.value = ''
  aiResponse.value = ''
  aiParsedData.value = null
  aiToolCalls.value = []
  inputRows.value = 2
  currentPage.value = 1
}

async function scrollTop() {
  await nextTick()
  if (messagesEl.value) {
    messagesEl.value.scrollTop = 0
  }
}

onMounted(() => {
  inputEl.value?.focus()
})
</script>

<style scoped>
.record-layout {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;
  background: #f5f5f5;
}

/* ── 顶部标题栏 ── */
.record-header {
  padding: 20px 32px;
  background: linear-gradient(135deg, #faf6ef 0%, #f5ede4 100%);
  border-bottom: 2px solid #e8d5c4;
  flex-shrink: 0;
}

.record-header h2 {
  font-size: 1.5rem;
  font-weight: 700;
  color: #7b4f1a;
  margin: 0 0 8px 0;
}

.subtitle {
  font-size: 0.9rem;
  color: #a0752d;
  margin: 0;
}

/* ── 消息展示区 ── */
.messages-area {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}

/* 欢迎屏 */
.welcome {
  max-width: 700px;
  margin: 40px auto;
  text-align: center;
}

.welcome-icon {
  margin-bottom: 24px;
  opacity: 0.9;
}

.welcome h3 {
  font-size: 1.8rem;
  font-weight: 700;
  color: var(--color-text);
  margin-bottom: 12px;
}

.welcome-desc {
  font-size: 1rem;
  color: var(--color-text-muted);
  margin-bottom: 32px;
}

.suggestions {
  margin-bottom: 40px;
}

.suggestions h4 {
  font-size: 1rem;
  font-weight: 600;
  color: #a0752d;
  margin-bottom: 16px;
}

.suggestion {
  display: inline-block;
  margin: 6px;
  padding: 10px 18px;
  background: #ffffff;
  border: 1.5px solid #e8d5c4;
  border-radius: 20px;
  color: #7b4f1a;
  cursor: pointer;
  font-size: 0.9rem;
  font-weight: 500;
  transition: all 0.2s;
  font-family: inherit;
}

.suggestion:hover {
  border-color: var(--color-primary);
  background: rgba(210, 180, 140, 0.1);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(160, 117, 45, 0.15);
}

.features {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-top: 40px;
}

.feature-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 20px;
  background: #ffffff;
  border: 1px solid #e8d5c4;
  border-radius: 12px;
  text-align: left;
}

.feature-icon {
  font-size: 2rem;
  flex-shrink: 0;
}

.feature-item strong {
  display: block;
  font-size: 0.95rem;
  color: var(--color-text);
  margin-bottom: 4px;
}

.feature-item p {
  font-size: 0.85rem;
  color: var(--color-text-muted);
  margin: 0;
}

/* AI 加载状态 */
.ai-loading-state {
  max-width: 600px;
  margin: 80px auto;
  text-align: center;
  padding: 40px;
  background: #ffffff;
  border: 2px solid #e8d5c4;
  border-radius: 16px;
}

.ai-loading-state p {
  font-size: 1.1rem;
  color: #a0752d;
  margin: 16px 0;
}

.ai-tools {
  margin-top: 12px;
  padding: 12px;
  background: #faf6ef;
  border-radius: 8px;
  font-size: 0.9rem;
  color: var(--color-text-muted);
}

.ai-tools strong {
  color: #a0752d;
}

/* 结果容器 */
.results-container {
  max-width: 900px;
  margin: 0 auto;
}

.results-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 2px solid #e8d5c4;
}

.results-header h3 {
  font-size: 1.3rem;
  font-weight: 700;
  color: #7b4f1a;
  margin: 0;
}

.results-meta {
  display: flex;
  align-items: center;
  gap: 10px;
}

.contact-badge {
  padding: 6px 14px;
  background: linear-gradient(135deg, #a0752d, #c0934d);
  color: #fff;
  border-radius: 20px;
  font-size: 0.9rem;
  font-weight: 600;
}

.total-badge {
  padding: 6px 14px;
  background: rgba(210, 180, 140, 0.2);
  color: #7b4f1a;
  border: 1px solid #e8d5c4;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 600;
}

.query-desc {
  font-size: 0.95rem;
  color: var(--color-text-muted);
  margin-bottom: 24px;
  padding: 12px 16px;
  background: #faf6ef;
  border-left: 3px solid #a0752d;
  border-radius: 6px;
}

/* 分页控件 */
.pagination-bar {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 20px;
  padding: 16px;
  margin-bottom: 20px;
  background: linear-gradient(135deg, #faf6ef, #f5ede4);
  border: 1px solid #e8d5c4;
  border-radius: 12px;
}

.pagination-bar.bottom {
  margin-top: 20px;
  margin-bottom: 0;
}

.page-btn {
  padding: 8px 20px;
  background: linear-gradient(135deg, var(--color-primary), var(--color-primary-hover));
  border: none;
  border-radius: 8px;
  color: #fff;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 2px 6px rgba(160, 117, 45, 0.3);
  font-family: inherit;
}

.page-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 10px rgba(160, 117, 45, 0.4);
}

.page-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.page-info {
  font-size: 0.9rem;
  color: #7b4f1a;
  font-weight: 600;
  padding: 0 10px;
}

/* 分类区块 */
.category-section {
  margin-bottom: 32px;
  background: #ffffff;
  border: 1px solid #e8d5c4;
  border-radius: 12px;
  overflow: hidden;
}

.category-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 20px;
  background: linear-gradient(135deg, #faf6ef, #f5ede4);
  border-bottom: 1px solid #e8d5c4;
}

.category-header h4 {
  font-size: 1.05rem;
  font-weight: 600;
  color: #7b4f1a;
  margin: 0;
}

.count-badge {
  padding: 4px 12px;
  background: rgba(160, 117, 45, 0.15);
  color: #a0752d;
  border-radius: 12px;
  font-size: 0.85rem;
  font-weight: 600;
}

.messages-list {
  padding: 16px;
  background: #f9f9f9;
}

/* 纯文本回复 */
.text-response {
  max-width: 700px;
  margin: 40px auto;
  padding: 24px;
  background: #ffffff;
  border: 2px solid #e8d5c4;
  border-radius: 12px;
  display: flex;
  align-items: flex-start;
  gap: 16px;
}

.response-icon {
  font-size: 2rem;
  flex-shrink: 0;
}

.response-content {
  flex: 1;
  font-size: 1rem;
  color: var(--color-text);
  line-height: 1.7;
  white-space: pre-wrap;
}

/* AI 查询输入区 */
.ai-query-area {
  flex-shrink: 0;
  padding: 20px 32px 16px;
  background: #ffffff;
  border-top: 2px solid #e8d5c4;
}

.ai-input-box {
  display: flex;
  align-items: flex-end;
  gap: 12px;
  background: var(--color-panel);
  border: 2px solid #e8d5c4;
  border-radius: 16px;
  padding: 12px 14px;
  transition: border-color 0.2s;
}

.ai-input-box:focus-within {
  border-color: var(--color-primary);
  box-shadow: 0 0 0 3px rgba(210, 180, 140, 0.1);
}

.ai-input-box textarea {
  flex: 1;
  background: none;
  border: none;
  outline: none;
  color: var(--color-text);
  font-size: 0.95rem;
  line-height: 1.6;
  resize: none;
  font-family: inherit;
  max-height: 140px;
}

.ai-input-box textarea::placeholder {
  color: var(--color-text-muted);
}

.ai-input-box textarea:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.ai-send-btn {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  background: linear-gradient(135deg, var(--color-primary), var(--color-primary-hover));
  border: none;
  color: #fff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: all 0.2s;
  box-shadow: 0 2px 8px rgba(160, 117, 45, 0.3);
}

.ai-send-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(160, 117, 45, 0.4);
}

.ai-send-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
  transform: none;
}

.ai-hint {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 10px;
  font-size: 0.8rem;
  color: var(--color-text-muted);
}

.clear-btn {
  padding: 4px 12px;
  background: none;
  border: 1px solid #e8d5c4;
  border-radius: 6px;
  color: #a0752d;
  cursor: pointer;
  font-size: 0.8rem;
  transition: all 0.15s;
  font-family: inherit;
}

.clear-btn:hover {
  background: rgba(210, 180, 140, 0.1);
  border-color: var(--color-primary);
}

/* 旋转动画 */
.spin {
  display: inline-block;
  animation: spin 0.8s linear infinite;
  font-size: 1.5rem;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
