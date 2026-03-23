<template>
  <div class="settings-panel">
    <button class="settings-trigger" @click="showDropdown = !showDropdown">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/>
        <circle cx="12" cy="12" r="3"/>
      </svg>
      <span>设置</span>
      <svg
        class="dropdown-arrow"
        :class="{ open: showDropdown }"
        width="14"
        height="14"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
      >
        <polyline points="18 15 12 9 6 15" />
      </svg>
    </button>

    <transition name="dropdown">
      <div v-if="showDropdown" class="dropdown-menu">
        <div
          class="menu-item"
          :class="{ active: activePanel === 'model' }"
          @mouseenter="activePanel = 'model'"
        >
          <span>模型切换</span>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="9 18 15 12 9 6" />
          </svg>

          <transition name="panel">
            <div v-if="activePanel === 'model'" class="side-panel model-panel">
              <ModelList />
            </div>
          </transition>
        </div>

        <div
          class="menu-item"
          :class="{ active: activePanel === 'mcp' }"
          @mouseenter="selectMCP"
        >
          <span>MCP 配置</span>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="9 18 15 12 9 6" />
          </svg>

          <transition name="panel">
            <div v-if="activePanel === 'mcp'" class="side-panel mcp-panel">
              <div v-for="service in mcpServices" :key="service.name" class="mcp-item">
                <div class="mcp-status" :class="{ online: service.connected }"></div>
                <span class="mcp-name">{{ service.name }}</span>
                <span class="mcp-badge" :class="{ success: service.connected }">
                  {{ service.connected ? '已连接' : '未连接' }}
                </span>
              </div>
            </div>
          </transition>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import ModelList from './ModelList.vue'

interface MCPService {
  name: string
  connected: boolean
}

const showDropdown = ref(false)
const activePanel = ref<'model' | 'mcp' | null>(null)
const mcpServices = ref<MCPService[]>([])

function selectMCP() {
  activePanel.value = 'mcp'
  fetchMCPStatus()
}

async function fetchMCPStatus() {
  try {
    const res = await fetch('/api/mcp/status')
    if (res.ok) {
      const json = await res.json()
      mcpServices.value = json.data.services
    }
  } catch (error) {
    console.error('获取 MCP 状态失败:', error)
  }
}

function handleClickOutside(event: MouseEvent) {
  const target = event.target as HTMLElement
  if (!target.closest('.settings-panel')) {
    showDropdown.value = false
  }
  if (!target.closest('.settings-panel') && !target.closest('.side-panel')) {
    activePanel.value = null
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
.settings-panel {
  position: relative;
}

.settings-trigger {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  width: 100%;
  height: 40px;
  padding: 0 12px;
  background: #ffffff;
  border: 1.5px solid #d4c4b0;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  color: #4a3728;
  font-size: 0.95rem;
  font-weight: 600;
}

.settings-trigger:hover {
  border-color: #a07040;
  background: #faf8f5;
}

.dropdown-arrow {
  transition: transform 0.2s;
  color: #8b7355;
  margin-left: auto;
}

.dropdown-arrow.open {
  transform: rotate(180deg);
}

.dropdown-menu {
  position: absolute;
  bottom: calc(100% + 8px);
  left: 0;
  right: 0;
  background: #ffffff;
  border: 1.5px solid #d4c4b0;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  overflow: visible;
  z-index: 1000;
}

.menu-item {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 14px;
  cursor: pointer;
  font-size: 0.9rem;
  color: #4a3728;
  font-weight: 500;
  transition: background 0.15s;
  border-bottom: 1px solid #f0e8dc;
}

.menu-item:last-child {
  border-bottom: none;
}

.menu-item:hover {
  background: #faf8f5;
}

.menu-item.active {
  background: #f5ede4;
  color: #7d4e2e;
}

.side-panel {
  position: absolute;
  top: 0;
  left: calc(100% + 8px);
  min-width: 380px;
  background: #ffffff;
  border: 1.5px solid #d4c4b0;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  padding: 0;
  z-index: 1001;
  overflow: hidden;
}

.mcp-panel {
  min-width: 320px;
  max-height: 300px;
  overflow-y: auto;
  padding: 8px;
}

.mcp-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: 6px;
  transition: background 0.15s;
}

.mcp-item:hover {
  background: #faf8f5;
}

.mcp-status {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #e74c3c;
  flex-shrink: 0;
}

.mcp-status.online {
  background: #27ae60;
}

.mcp-name {
  flex: 1;
  font-size: 0.9rem;
  color: #4a3728;
  font-weight: 500;
}

.mcp-badge {
  font-size: 0.75rem;
  padding: 2px 8px;
  border-radius: 4px;
  background: #f5e5e5;
  color: #c0392b;
  font-weight: 600;
}

.mcp-badge.success {
  background: #e8f5e9;
  color: #27ae60;
}

.dropdown-enter-active,
.dropdown-leave-active,
.panel-enter-active,
.panel-leave-active {
  transition: all 0.2s ease;
}

.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(8px);
}

.panel-enter-from,
.panel-leave-to {
  opacity: 0;
  transform: translateX(-12px);
}
</style>
