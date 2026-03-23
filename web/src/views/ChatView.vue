<template>
  <div class="chat-layout"> <!-- 顶栏 -->
    <header class="chat-header">
      <div class="header-left">
        <h2>数据分析对话</h2>
        <span v-if="currentSessionId" class="session-badge">会话 {{ shortId }}</span>
      </div>
    </header>

    <!-- 消息列表 -->
    <div class="messages-area" ref="messagesEl">
      <!-- 欢迎屏 -->
      <div v-if="messages.length === 0" class="welcome">
        <div class="welcome-icon">
          <svg width="56" height="56" viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="12" r="10" fill="#58a6ff" opacity="0.1" />
            <path d="M8 9h8M8 12h5M8 15h6" stroke="#58a6ff" stroke-width="1.5" stroke-linecap="round" />
            <circle cx="17" cy="15" r="4" fill="#3fb950" opacity="0.9" />
            <path d="M15.5 15l1 1 2-2" stroke="#fff" stroke-width="1.3" stroke-linecap="round"
              stroke-linejoin="round" />
          </svg>
        </div>
        <h3>你好，我是 ChatBI</h3>
        <p>你可以用自然语言询问数据库中的任何问题</p>
        <div class="suggestions">
          <button v-for="s in suggestions" :key="s" class="suggestion" @click="useSuggestion(s)">
            {{ s }}
          </button>
        </div>
      </div>

      <!-- 消息气泡 -->
      <template v-for="(msg, idx) in messages" :key="idx">
        <!-- 用户消息 -->
        <div v-if="msg.role === 'user'" class="msg-row user">
          <div class="bubble user-bubble">{{ msg.content }}</div>
          <div class="avatar user-avatar">你</div>
        </div>

        <!-- AI 消息 -->
        <div v-else class="msg-row ai">
          <div class="avatar ai-avatar">AI</div>
          <div class="bubble-wrap">

            <!-- ① 流式进行中：合并展示正在调用的工具 -->
            <div v-if="msg.streamingTools && msg.streamingTools.length" class="tools-panel streaming">
              <div class="tools-panel-header">
                <span class="spin tools-spin">⟳</span>
                <span class="tools-label">正在调用工具...</span>
                <span class="tools-names">
                  {{ msg.streamingTools.join(' · ') }}
                </span>
              </div>
            </div>

            <!-- ② 工具调用完成：合并为一个可折叠面板 -->
            <div v-else-if="msg.toolCalls && msg.toolCalls.length" class="tools-panel"
              :class="{ expanded: msg.toolPanelOpen }">
              <button class="tools-panel-header" @click="msg.toolPanelOpen = !msg.toolPanelOpen">
                <!-- 工具图标 -->
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                  class="tools-icon">
                  <path
                    d="M14.7 6.3a1 1 0 000 1.4l1.6 1.6a1 1 0 001.4 0l3.77-3.77a6 6 0 01-7.94 7.94l-6.91 6.91a2.12 2.12 0 01-3-3l6.91-6.91a6 6 0 017.94-7.94l-3.76 3.76z" />
                </svg>
                <span class="tools-label">
                  已调用 {{ msg.toolCalls.length }} 个工具
                </span>
                <!-- 工具名称摘要 -->
                <span class="tools-names">
                  {{ msg.toolCalls.map(t => t.tool_name).join(' · ') }}
                </span>
                <!-- 展开/折叠箭头 -->
                <svg class="chevron" :class="{ rotated: msg.toolPanelOpen }" width="14" height="14" viewBox="0 0 24 24"
                  fill="none" stroke="currentColor" stroke-width="2">
                  <polyline points="6 9 12 15 18 9" />
                </svg>
              </button>

              <!-- 展开后显示每条工具明细 -->
              <div v-if="msg.toolPanelOpen" class="tools-panel-body">
                <div v-for="(tc, ti) in msg.toolCalls" :key="ti" class="tool-item">
                  <div class="tool-item-header">
                    <span class="tool-badge">{{ tc.tool_name }}</span>
                    <span class="tool-args-text">
                      {{ formatArgs(tc.tool_args) }}
                    </span>
                  </div>
                  <pre class="tool-result-pre">{{ tc.tool_result }}</pre>
                </div>
              </div>
            </div>

            <!-- ③ 正文气泡 -->
            <div class="bubble ai-bubble" :ref="el => { if (el && msg.content) msgRefs[idx] = el }">
              <MarkdownRenderer v-if="msg.content" :content="msg.content" />
              <span v-else-if="msg.loading" class="typing-dots">
                <span></span><span></span><span></span>
              </span>
              <!-- 导出PDF按钮 -->
              <button
                v-if="msg.content && !msg.loading"
                class="export-pdf-btn"
                title="导出为PDF"
                @click="exportMessageToPdf(idx)"
              >
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M7 10l5 5 5-5M12 15V3"/>
                </svg>
              </button>
            </div>

            <!-- ④ 推荐问题 -->
            <div v-if="msg.suggestions && msg.suggestions.length" class="suggestions-box">
              <button
                v-for="(suggestion, si) in msg.suggestions"
                :key="si"
                class="suggestion-btn"
                @click="useSuggestion(suggestion)"
              >
                {{ suggestion }}
              </button>
            </div>

          </div>
        </div>
      </template>
    </div>

    <!-- 输入区（新对话模式才显示） -->
    <div v-if="!isReadOnly" class="input-area">
      <div class="input-box">
        <textarea ref="inputEl" v-model="inputText" placeholder="输入你的问题，例如：统计各部门的员工人数..." :rows="inputRows"
          :disabled="loading" @keydown.enter.exact.prevent="sendMessage" @keydown.shift.enter="() => {}"
          @input="adjustRows" />
        <button class="send-btn" :disabled="loading || !inputText.trim()" @click="sendMessage">
          <svg v-if="!loading" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor"
            stroke-width="2">
            <line x1="22" y1="2" x2="11" y2="13" />
            <polygon points="22 2 15 22 11 13 2 9 22 2" />
          </svg>
          <span v-else class="spin">⟳</span>
        </button>
      </div>
      <p class="input-hint">Enter 发送 · Shift+Enter 换行</p>
    </div>
    <!-- 只读模式提示 -->
    <div v-else class="readonly-hint">
      <span>正在查看历史记录</span>
      <button class="btn-goto-new" @click="handleNewChat">+ 开始新对话</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, watch, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import MarkdownRenderer from '@/components/MarkdownRenderer.vue'
import { sendMessage as apiSendMessage, getSessionDetail } from '@/api'
import type { ToolCallInfo } from '@/api'
import { exportToPdf } from '@/utils/exportPdf'

interface UiMessage {
  role: 'user' | 'assistant'
  content: string
  loading?: boolean
  toolCalls?: ToolCallInfo[]
  streamingTools?: string[]
  toolPanelOpen?: boolean
  suggestions?: string[]
}

// ── 持久化：把工作区对话缓存到 sessionStorage，防止路由切换丢失 ──
const CACHE_KEY = 'chatbi_work_state'

interface WorkState {
  sessionId: string | null
  messages: UiMessage[]
}

function saveWorkState() {
  // loading 中的消息不持久化（避免存入残缺气泡），只存已完成的
  const msgs = messages.value.filter(m => !m.loading && !m.streamingTools?.length)
  const state: WorkState = { sessionId: currentSessionId.value, messages: msgs }
  sessionStorage.setItem(CACHE_KEY, JSON.stringify(state))
}

function loadWorkState(): WorkState | null {
  try {
    const raw = sessionStorage.getItem(CACHE_KEY)
    return raw ? (JSON.parse(raw) as WorkState) : null
  } catch {
    return null
  }
}

function clearWorkState() {
  sessionStorage.removeItem(CACHE_KEY)
}

const route = useRoute()
const router = useRouter()

const messages = ref<UiMessage[]>([])
const msgRefs = ref<Record<number, HTMLElement>>({})

// 导出消息为PDF
async function exportMessageToPdf(index: number) {
  const element = msgRefs.value[index]
  if (!element) return

  const msg = messages.value[index]
  const userMsg = messages.value[index - 1]
  const filename = userMsg?.content.slice(0, 30) || `分析结果_${index}`

  try {
    await exportToPdf(element, filename)
  } catch (error) {
    console.error('导出PDF失败:', error)
    alert('导出失败，请重试')
  }
}
const inputText = ref('')
const inputRows = ref(1)
const loading = ref(false)
const currentSessionId = ref<string | null>(null)
const messagesEl = ref<HTMLElement | null>(null)
const inputEl = ref<HTMLTextAreaElement | null>(null)

// 是否处于「只读历史查看」模式
const isReadOnly = ref(false)
// 查看历史时，记住工作区对话，返回时恢复
const workStateSnapshot = ref<WorkState | null>(null)

const shortId = computed(() =>
  currentSessionId.value ? currentSessionId.value.slice(0, 8) : ''
)

const suggestions = [
  '联系人总共有多少人？',
  '最近10条短信记录是什么？',
  '通话记录中通话时间最长的前5个联系人',
  '私聊消息最多的前10个联系人是谁？',
  '统计每张表各有多少条记录',
  '帮我导出所有联系人信息到报告文件',
]

// ── 路由监听 ──────────────────────────────────────────────────
// /chat           → 恢复工作区（从 snapshot 或 sessionStorage）
// /chat/:id?from=history → 只读查看历史，先快照当前工作区
// /chat/:id（无 from）  → 正常续接对话（发完消息后 replace 过来的）
watch(
  () => [route.params.sessionId as string | undefined, route.query.from as string | undefined] as const,
  async ([sessionId, from], old) => {
    const wasHistory = old?.[1] === 'history'
    const isHistory = from === 'history'

    if (sessionId && isHistory) {
      // ── 进入只读历史查看：先快照当前工作区 ──
      if (!isReadOnly.value) {
        // 第一次进入只读：记录快照
        workStateSnapshot.value = {
          sessionId: currentSessionId.value,
          messages: messages.value.filter(m => !m.loading && !m.streamingTools?.length),
        }
      }
      isReadOnly.value = true
      await loadHistorySession(sessionId)
    } else if (!sessionId && !isHistory) {
      // ── 返回 /chat（无 id）：恢复工作区 ──
      isReadOnly.value = false
      if (workStateSnapshot.value) {
        // 从历史查看返回：恢复快照
        currentSessionId.value = workStateSnapshot.value.sessionId
        messages.value = workStateSnapshot.value.messages
        workStateSnapshot.value = null
        await scrollBottom()
      } else {
        // 正常初始化：尝试从 sessionStorage 恢复
        const cached = loadWorkState()
        if (cached && cached.messages.length > 0) {
          currentSessionId.value = cached.sessionId
          messages.value = cached.messages
          await scrollBottom()
        }
        // 否则保持空白欢迎屏
      }
    } else if (sessionId && !isHistory) {
      // ── /chat/:id（发完消息后 replace 的正常路由）──
      // 此时消息已在界面，只需同步 sessionId，不重新加载
      if (currentSessionId.value !== sessionId) {
        currentSessionId.value = sessionId
      }
      isReadOnly.value = false
    }
  },
  { immediate: true }
)

// ── 监听「新对话」事件（侧边栏「新对话」按钮触发）────────────
function handleNewChat() {
  currentSessionId.value = null
  messages.value = []
  isReadOnly.value = false
  workStateSnapshot.value = null
  clearWorkState()
  inputText.value = ''
  inputRows.value = 1
  if (route.path !== '/chat' || route.params.sessionId) {
    router.push('/chat')
  }
}

onMounted(() => {
  window.addEventListener('chatbi:new-chat', handleNewChat)
})

onUnmounted(() => {
  window.removeEventListener('chatbi:new-chat', handleNewChat)
})

// 加载历史会话（只读，不污染工作区 currentSessionId）
async function loadHistorySession(sessionId: string) {
  try {
    const detail = await getSessionDetail(sessionId)
    // 只更新显示内容和 currentSessionId（用于显示 shortId）
    currentSessionId.value = sessionId
    messages.value = detail.messages.map((m) => ({
      role: m.role as 'user' | 'assistant',
      content: m.content,
      toolCalls: m.tool_calls,
    }))
    await scrollBottom()
  } catch {
    // 加载失败则返回工作区
    restoreWorkState()
  }
}

function restoreWorkState() {
  isReadOnly.value = false
  if (workStateSnapshot.value) {
    currentSessionId.value = workStateSnapshot.value.sessionId
    messages.value = workStateSnapshot.value.messages
    workStateSnapshot.value = null
  }
  router.push('/chat')
}

function useSuggestion(text: string) {
  inputText.value = text
  inputEl.value?.focus()
}

function adjustRows() {
  const lines = inputText.value.split('\n').length
  inputRows.value = Math.min(Math.max(lines, 1), 6)
}

async function sendMessage() {
  const text = inputText.value.trim()
  if (!text || loading.value) return

  inputText.value = ''
  inputRows.value = 1
  loading.value = true

  messages.value.push({ role: 'user', content: text })

  const aiMsg: UiMessage = {
    role: 'assistant',
    content: '',
    loading: true,
    toolCalls: [],
    streamingTools: [],
  }
  messages.value.push(aiMsg)
  await scrollBottom()

  try {
    const newSessionId = await apiSendMessage(
      text,
      currentSessionId.value,
      (evt) => {
        if (evt.type === 'tool_start') {
          aiMsg.streamingTools = [...(aiMsg.streamingTools || []), evt.tool]
        } else if (evt.type === 'tool_result') {
          aiMsg.streamingTools = (aiMsg.streamingTools || []).filter((t) => t !== evt.tool)
          aiMsg.toolCalls = [
            ...(aiMsg.toolCalls || []),
            { tool_name: evt.tool, tool_args: {}, tool_result: evt.result },
          ]        } else if (evt.type === 'answer') {
          aiMsg.content = evt.content
          aiMsg.loading = false
          aiMsg.streamingTools = []
          scrollBottom()
        } else if (evt.type === 'done') {
          // 保存推荐问题
          if (evt.suggestions && evt.suggestions.length) {
            aiMsg.suggestions = evt.suggestions
          }
          if (!currentSessionId.value && evt.session_id) {
            currentSessionId.value = evt.session_id
            router.replace(`/chat/${evt.session_id}`)
          }
          // 对话完成后持久化工作区状态
          saveWorkState()
        } else if (evt.type === 'error') {
          aiMsg.content = `❌ 错误：${evt.message}`
          aiMsg.loading = false
        }
      }
    )

    if (!currentSessionId.value && newSessionId) {
      currentSessionId.value = newSessionId
      router.replace(`/chat/${newSessionId}`)
    }
  } catch (e: unknown) {
    const err = e instanceof Error ? e.message : String(e)
    aiMsg.content = `❌ 请求失败：${err}`
    aiMsg.loading = false
  } finally {
    loading.value = false
    scrollBottom()
  }
}

async function scrollBottom() {
  await nextTick()
  if (messagesEl.value) {
    messagesEl.value.scrollTop = messagesEl.value.scrollHeight
  }
}

function formatArgs(args: Record<string, unknown>): string {
  const entries = Object.entries(args)
  if (!entries.length) return ''
  return entries.map(([k, v]) => `${k}: ${String(v).slice(0, 60)}`).join('  |  ')
}
</script>

<style scoped>
.chat-layout {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: var(--color-bg);
}

/* 顶栏 */
.chat-header {
  display: flex;
  align-items: center;
  padding: 14px 24px;
  border-bottom: 1px solid var(--color-border);
  background: var(--color-sidebar);
  flex-shrink: 0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.chat-header h2 {
  font-size: 1rem;
  font-weight: 600;
  color: var(--color-text);
}

.session-badge {
  font-size: 0.75rem;
  background: rgba(210, 180, 140, 0.2);
  color: var(--color-primary-hover);
  padding: 2px 8px;
  border-radius: 20px;
  border: 1px solid rgba(210, 180, 140, 0.4);
}

/* 消息区 */
.messages-area {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* 欢迎屏 */
.welcome {
  margin: auto;
  text-align: center;
  max-width: 480px;
  padding: 40px 0;
}

.welcome-icon {
  margin-bottom: 16px;
}

.welcome h3 {
  font-size: 1.4rem;
  font-weight: 600;
  margin-bottom: 8px;
}

.welcome p {
  color: var(--color-text-muted);
  margin-bottom: 24px;
}

.suggestions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: center;
}

.suggestion {
  padding: 8px 16px;
  background: var(--color-panel);
  border: 1px solid var(--color-border);
  border-radius: 20px;
  color: var(--color-text);
  cursor: pointer;
  font-size: 0.875rem;
  transition: all 0.15s;
}

.suggestion:hover {
  border-color: var(--color-primary);
  color: var(--color-primary-hover);
  background: rgba(210, 180, 140, 0.15);
}

/* 消息行 */
.msg-row {
  display: flex;
  gap: 12px;
  max-width: 820px;
}

.msg-row.user {
  flex-direction: row-reverse;
  margin-left: auto;
}

.msg-row.ai {
  margin-right: auto;
  width: 100%;
}

/* 头像 */
.avatar {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.75rem;
  font-weight: 700;
  flex-shrink: 0;
  line-height: 1;
}

.user-avatar {
  background: var(--color-user-bubble);
  color: #fff;
}

.ai-avatar {
  background: linear-gradient(135deg, #238636, #3fb950);
  color: #fff;
}

/* 气泡 */
.bubble {
  padding: 12px 16px;
  border-radius: 12px;
  max-width: 680px;
  word-break: break-word;
  line-height: 1.65;
}

.user-bubble {
  background: var(--color-user-bubble);
  color: #fff;
  border-bottom-right-radius: 4px;
}

.bubble-wrap {
  display: flex;
  flex-direction: column;
  gap: 6px;
  flex: 1;
  min-width: 0;
}

.ai-bubble {
  position: relative;
  background: var(--color-ai-bubble);
  border: 1px solid var(--color-border);
  border-bottom-left-radius: 4px;
}

/* 导出PDF按钮 */
.export-pdf-btn {
  position: absolute;
  bottom: 8px;
  right: 8px;
  width: 28px;
  height: 28px;
  border-radius: 6px;
  background: transparent;
  border: 1px solid transparent;
  color: #8b7355;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 1;
  transition: all 0.2s;
}

.export-pdf-btn:hover {
  background: #f5ede4;
  border-color: #d4c4b0;
  color: #4a3728;
}

/* 推荐问题 */
.suggestions-box {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
}

.suggestion-btn {
  padding: 8px 14px;
  background: #faf8f5;
  border: 1px solid #d4c4b0;
  border-radius: 16px;
  color: #4a3728;
  font-size: 0.85rem;
  cursor: pointer;
  transition: all 0.2s;
}

.suggestion-btn:hover {
  background: #f5ede4;
  border-color: #a07040;
  transform: translateY(-1px);
}

/* 工具调用面板（合并展示） */
.tools-panel {
  border: 1px solid var(--color-border);
  border-left: 3px solid #a0752d;
  border-radius: 8px;
  overflow: hidden;
  background: #faf6ef;
  font-size: 0.82rem;
}

.tools-panel.streaming {
  border-left-color: #c0782a;
  animation: pulse-border 1.5s ease-in-out infinite;
}

@keyframes pulse-border {

  0%,
  100% {
    border-left-color: #c0782a;
  }

  50% {
    border-left-color: #e8934a;
  }
}

.tools-panel-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  width: 100%;
  background: none;
  border: none;
  color: inherit;
  cursor: pointer;
  text-align: left;
  transition: background 0.12s;
  font-size: inherit;
}

/* 非按钮的 header（流式状态） */
div.tools-panel-header {
  cursor: default;
}

button.tools-panel-header:hover {
  background: #f0e8da;
}

.tools-icon {
  color: #a0752d;
  flex-shrink: 0;
}

.tools-spin {
  color: #c0782a;
  font-size: 1rem;
}

.tools-label {
  color: #7b4f1a;
  font-weight: 600;
  white-space: nowrap;
}

.tools-names {
  color: var(--color-text-muted);
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.chevron {
  color: var(--color-text-muted);
  flex-shrink: 0;
  transition: transform 0.2s;
}

.chevron.rotated {
  transform: rotate(180deg);
}

/* 展开后的明细区域 */
.tools-panel-body {
  border-top: 1px solid #ddd0bc;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.tool-item-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.tool-badge {
  background: rgba(160, 117, 45, 0.12);
  color: #7b4f1a;
  border: 1px solid rgba(160, 117, 45, 0.3);
  border-radius: 4px;
  padding: 1px 7px;
  font-size: 0.78rem;
  font-weight: 600;
  white-space: nowrap;
}

.tool-args-text {
  color: var(--color-text-muted);
  font-size: 0.78rem;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.tool-result-pre {
  background: #f5f0e8;
  border: 1px solid #ddd0bc;
  border-radius: 6px;
  padding: 8px 10px;
  white-space: pre-wrap;
  word-break: break-all;
  color: #5a4030;
  font-size: 0.8rem;
  max-height: 180px;
  overflow-y: auto;
  margin: 0;
  font-family: 'Fira Code', 'Consolas', monospace;
}

/* 打字动画 */
.typing-dots {
  display: inline-flex;
  gap: 4px;
  align-items: center;
  height: 20px;
}

.typing-dots span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--color-text-muted);
  animation: blink 1.2s infinite;
}

.typing-dots span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-dots span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes blink {

  0%,
  80%,
  100% {
    opacity: 0.2;
    transform: scale(0.8);
  }

  40% {
    opacity: 1;
    transform: scale(1);
  }
}

/* 旋转动画 */
.spin {
  display: inline-block;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* 输入区 */
.input-area {
  flex-shrink: 0;
  padding: 16px 24px 12px;
  background: var(--color-sidebar);
  border-top: 1px solid var(--color-border);
}

.input-box {
  display: flex;
  align-items: flex-end;
  gap: 10px;
  background: var(--color-panel);
  border: 1px solid var(--color-border);
  border-radius: 12px;
  padding: 10px 12px;
  transition: border-color 0.15s;
}

.input-box:focus-within {
  border-color: var(--color-primary);
}

textarea {
  flex: 1;
  background: none;
  border: none;
  outline: none;
  color: var(--color-text);
  font-size: 0.925rem;
  line-height: 1.6;
  resize: none;
  font-family: inherit;
  max-height: 140px;
}

textarea::placeholder {
  color: var(--color-text-muted);
}

textarea:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.send-btn {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  background: var(--color-primary);
  border: none;
  color: #fff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: background 0.15s, opacity 0.15s;
  font-size: 1.1rem;
}

.send-btn:hover:not(:disabled) {
  background: var(--color-primary-hover);
}

.send-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.input-hint {
  text-align: center;
  font-size: 0.75rem;
  color: var(--color-text-muted);
  margin-top: 8px;
}

/* 只读模式底部提示栏 */
.readonly-hint {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  padding: 12px 24px;
  background: var(--color-sidebar);
  border-top: 1px solid var(--color-border);
  font-size: 0.85rem;
  color: var(--color-text-muted);
}

.btn-goto-new {
  padding: 6px 16px;
  background: var(--color-primary);
  border: none;
  border-radius: 8px;
  color: #fff;
  cursor: pointer;
  font-size: 0.875rem;
  font-weight: 600;
  transition: background 0.15s;
}

.btn-goto-new:hover {
  background: var(--color-primary-hover);
}
</style>