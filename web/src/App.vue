<template>
  <div class="layout">
    <!-- 侧边栏 -->
    <aside class="sidebar">
      <div class="sidebar-logo">
        <img src="/guyu.ico" alt="Logo" width="24" height="24" />
        <span>谷雨有数</span>
      </div>

      <!-- 数据源选择器 -->
      <div class="datasource-selector-wrapper">
        <DataSourceSelector />
      </div>

      <nav class="sidebar-nav">
        <!-- 数据分析：只切换视图，不新建对话 -->
        <RouterLink to="/chat" class="nav-item" :class="{ active: isChat }">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
            <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
          </svg>
          数据分析
        </RouterLink>

        <!-- 聊天记录查询 -->
        <RouterLink to="/record" class="nav-item" active-class="active">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
            <circle cx="11" cy="11" r="8" />
            <path d="m21 21-4.35-4.35" />
          </svg>
          记录查询
        </RouterLink>



        <RouterLink to="/history" class="nav-item" active-class="active">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
            <circle cx="12" cy="12" r="10" />
            <polyline points="12 6 12 12 16 14" />
          </svg>
          历史记录
        </RouterLink>

           <!-- 新建对话：清空当前对话，跳到空白聊天页 -->
        <button class="nav-item nav-new" @click="requestNewChat">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
            <line x1="12" y1="5" x2="12" y2="19" />
            <line x1="5" y1="12" x2="19" y2="12" />
          </svg>
          新对话
        </button>
      </nav>

      <div class="sidebar-bg"></div>

      <!-- 设置面板 -->
      <div class="settings-wrapper">
        <SettingsPanel />
      </div>
    </aside>

    <!-- 主内容区 -->
    <main class="main-content">
      <RouterView />
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { RouterLink, RouterView, useRouter, useRoute } from 'vue-router'
import DataSourceSelector from '@/components/DataSourceSelector.vue'
import SettingsPanel from '@/components/SettingsPanel.vue'

// connected: 后端在线  mcpReady: MCP 三服务均已连接
const connected = ref(false)
const mcpReady = ref(false)
const router = useRouter()
const route = useRoute()
let _pollTimer: ReturnType<typeof setTimeout> | null = null

// 当前是否在数据分析路由（含历史会话查看）
const isChat = computed(() => route.path === '/chat' || route.path.startsWith('/chat/'))

// 侧边栏状态文字
const statusText = computed(() => {
  if (!connected.value) return '连接中...'
  if (!mcpReady.value) return 'MCP 初始化中...'
  return 'MCP 已就绪'
})

// 新对话：通过事件总线通知 ChatView 清空，而不是靠路由跳转
// 使用一个全局标志 + 自定义事件实现跨组件通信
function requestNewChat() {
  // 先确保在聊天页
  if (!isChat.value) {
    router.push('/chat')
  }
  // 派发自定义事件，ChatView 监听后执行清空逻辑
  window.dispatchEvent(new CustomEvent('chatbi:new-chat'))
}

async function checkHealth() {
  try {
    const res = await fetch('/api/health')
    if (res.ok) {
      const json = await res.json()
      connected.value = true
      mcpReady.value = !!json.data?.mcp_ready
    }
  } catch {
    connected.value = false
    mcpReady.value = false
  }
}

onMounted(() => {
  checkHealth()
  // MCP 未就绪时每 2 秒轮询一次，就绪后停止
  _pollTimer = setInterval(async () => {
    await checkHealth()
    if (mcpReady.value && _pollTimer) {
      clearInterval(_pollTimer)
      _pollTimer = null
    }
  }, 2000)
})

onUnmounted(() => {
  if (_pollTimer) clearInterval(_pollTimer)
})
</script>

<style scoped>
.layout {
  display: flex;
  height: 100vh;
  overflow: hidden;
}

.sidebar {
  width: var(--sidebar-width);
  background: #ffffff;
  border-right: 1px solid var(--color-border);
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  padding: 16px 0;
}

.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 16px 20px;
  font-size: 1.35rem;
  font-weight: 800;
  color: var(--color-text);
  border-bottom: 1px solid var(--color-border);
  margin-bottom: 12px;
}

.sidebar-logo img {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  object-fit: cover;
}

.model-selector-wrapper {
  padding: 0 8px 12px;
  margin-bottom: 8px;
}

.settings-wrapper {
  padding: 0 8px 12px;
  display: flex;
  justify-content: center;
}

.datasource-selector-wrapper {
  padding: 0 8px 12px;
  border-bottom: 1px solid var(--color-border);
  margin-bottom: 12px;
}

.sidebar-nav {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 0 8px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: 8px;
  color: #6b5344;
  text-decoration: none;
  font-size: 1rem;
  font-weight: 600;
  transition: background 0.15s, color 0.15s;
  background: none;
  border: none;
  cursor: pointer;
  width: 100%;
  text-align: left;
  font-family: inherit;
}

.nav-item:hover {
  background: #f5ede4;
  color: #4a3728;
}

.nav-item.active {
  background: #e8d5c4;
  color: #7d4e2e;
}

/* 新对话按钮：虚线边框，与导航项区分 */
.nav-new {
  border: 1.5px dashed #c8a882 !important;
  color: #a07040;
  margin-top: 2px;
}

.nav-new:hover {
  background: #f0e4d0 !important;
  border-color: #a07040 !important;
  color: #7d4e2e;
}

.sidebar-footer {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px 4px;
  border-top: 1px solid var(--color-border);
  font-size: 0.8rem;
  color: var(--color-text-muted);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--color-danger);
  flex-shrink: 0;
}

.status-dot.online {
  background: var(--color-success);
  box-shadow: 0 0 6px var(--color-success);
}

/* MCP 后台初始化中：黄色脉冲 */
.status-dot.connecting {
  background: #e6a817;
  animation: pulse-dot 1.4s ease-in-out infinite;
}

@keyframes pulse-dot {

  0%,
  100% {
    opacity: 1;
    box-shadow: 0 0 0px #e6a817;
  }

  50% {
    opacity: 0.6;
    box-shadow: 0 0 6px #e6a817;
  }
}

.main-content {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.sidebar-bg {
  width: 100%;
  height: 150px;
  background-image: url('/xmu.jpg');
  background-size: contain;
  background-position: center;
  background-repeat: no-repeat;
  margin-top: 12px;
  transform: rotate(-12deg);
}
</style>