<template>
  <div class="datasource-selector">
    <button class="selector-trigger" @click="showDropdown = !showDropdown">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <ellipse cx="12" cy="5" rx="9" ry="3" />
        <path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5" />
        <path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3" />
      </svg>
      <span class="datasource-name">{{ currentDataSource?.name || '选择数据源' }}</span>
      <svg
        class="dropdown-arrow"
        :class="{ open: showDropdown }"
        width="16"
        height="16"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
      >
        <polyline points="6 9 12 15 18 9" />
      </svg>
    </button>

    <transition name="dropdown">
      <div v-if="showDropdown" class="dropdown-menu">
        <div
          v-for="ds in dataSources"
          :key="ds.filename"
          class="datasource-option"
          :class="{ active: ds.filename === currentFilename }"
          @click="selectDataSource(ds.filename)"
        >
          <div class="option-content">
            <div class="option-name">{{ ds.name }}</div>
            <div class="option-desc">{{ ds.filename }}</div>
          </div>
          <svg
            v-if="ds.filename === currentFilename"
            class="check-icon"
            width="18"
            height="18"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2.5"
          >
            <polyline points="20 6 9 17 4 12" />
          </svg>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'

interface DataSource {
  filename: string
  name: string
}

const dataSources = ref<DataSource[]>([])
const currentFilename = ref<string>('')
const showDropdown = ref(false)
const loading = ref(false)

const currentDataSource = computed(() => {
  return dataSources.value.find((ds) => ds.filename === currentFilename.value)
})

// 获取数据源列表
async function fetchDataSources() {
  try {
    const res = await fetch('/api/datasources')
    if (res.ok) {
      const json = await res.json()
      dataSources.value = json.data.datasources
      currentFilename.value = json.data.current
    }
  } catch (error) {
    console.error('获取数据源列表失败:', error)
  }
}

// 切换数据源
async function selectDataSource(filename: string) {
  if (filename === currentFilename.value || loading.value) return

  loading.value = true
  showDropdown.value = false

  try {
    const res = await fetch('/api/datasources/switch', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ filename }),
    })

    if (res.ok) {
      currentFilename.value = filename
      window.dispatchEvent(new CustomEvent('datasource-switched', { detail: { filename } }))
    } else {
      console.error('切换数据源失败')
    }
  } catch (error) {
    console.error('切换数据源失败:', error)
  } finally {
    loading.value = false
  }
}

// 点击外部关闭下拉菜单
function handleClickOutside(event: MouseEvent) {
  const target = event.target as HTMLElement
  if (!target.closest('.datasource-selector')) {
    showDropdown.value = false
  }
}

onMounted(() => {
  fetchDataSources()
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
.datasource-selector {
  position: relative;
}

.selector-trigger {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: #ffffff;
  border: 1.5px solid #d4c4b0;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  font-family: inherit;
  font-size: 0.95rem;
  color: #4a3728;
  width: 100%;
}

.selector-trigger:hover {
  border-color: #a07040;
  background: #faf8f5;
}

.datasource-name {
  flex: 1;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  text-align: left;
}

.dropdown-arrow {
  transition: transform 0.2s;
  color: #8b7355;
  flex-shrink: 0;
}

.dropdown-arrow.open {
  transform: rotate(180deg);
}

.dropdown-menu {
  position: absolute;
  top: calc(100% + 8px);
  left: 0;
  right: 0;
  background: #ffffff;
  border: 1.5px solid #d4c4b0;
  border-radius: 12px;
  box-shadow: 0 8px 24px rgba(74, 55, 40, 0.12);
  overflow: hidden;
  z-index: 1000;
  max-height: 300px;
  overflow-y: auto;
}

.datasource-option {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  cursor: pointer;
  transition: background 0.15s;
  border-bottom: 1px solid #f0e8dc;
}

.datasource-option:last-child {
  border-bottom: none;
}

.datasource-option:hover {
  background: #faf8f5;
}

.datasource-option.active {
  background: #f5ede4;
}

.option-content {
  flex: 1;
  min-width: 0;
}

.option-name {
  font-weight: 600;
  font-size: 0.95rem;
  color: #4a3728;
  margin-bottom: 2px;
}

.option-desc {
  font-size: 0.8rem;
  color: #8b7355;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.check-icon {
  color: #7d4e2e;
  flex-shrink: 0;
}

.dropdown-enter-active,
.dropdown-leave-active {
  transition: all 0.2s ease;
}

.dropdown-enter-from {
  opacity: 0;
  transform: translateY(-8px);
}

.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}
</style>
