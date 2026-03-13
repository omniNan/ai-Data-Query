<template>
  <div class="layout">
    <!-- 侧边栏 -->
    <aside class="sidebar">
      <div class="sidebar-logo">
        <!-- 从 public 目录直接引用，确保开发服务器和构建产物都能访问到图片 -->
        <img src="/guyu.ico" alt="Logo" width="24" height="24" />
        <span>AI问数</span>
      </div>

      <nav class="sidebar-nav">
        <button class="nav-item" :class="{ active: isChat }" @click="goNewChat">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
            <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
          </svg>
          数据分析
        </button>
        <RouterLink to="/history" class="nav-item" active-class="active">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
            <circle cx="12" cy="12" r="10" />
            <polyline points="12 6 12 12 16 14" />
          </svg>
          历史记录
        </RouterLink>
      </nav>

      <div class="sidebar-footer">
        <div class="status-dot" :class="{ online: connected }"></div>
        <span>{{ connected ? 'MCP 已连接' : '连接中...' }}</span>
      </div>
    </aside>

    <!-- 主内容区 -->
    <main class="main-content">
      <RouterView />
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { RouterLink, RouterView, useRouter, useRoute } from 'vue-router'

const connected = ref(false)
const router = useRouter()
const route = useRoute()

// 当前是否在数据分析路由
const isChat = computed(() => route.path === '/chat' || route.path.startsWith('/chat/'))

// 点击数据分析：强制跳转到新对话
function goNewChat() {
  router.push('/chat')
}

onMounted(async () => {
  try {
    const res = await fetch('/api/health')
    if (res.ok) connected.value = true
  } catch {
    connected.value = false
  }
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
}

.nav-item:hover {
  background: #f5ede4;
  color: #4a3728;
}

.nav-item.active {
  background: #e8d5c4;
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

.main-content {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
</style>