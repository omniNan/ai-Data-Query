<template>
  <div class="model-selector">
    <button class="selector-trigger" @click="showDropdown = !showDropdown">
      <span class="model-icon">{{ currentModel?.icon || '🤖' }}</span>
      <span class="model-name">{{ currentModel?.name || '选择模型' }}</span>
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
          v-for="model in models"
          :key="model.id"
          class="model-option"
          :class="{ active: model.id === currentModelId }"
          @click="selectModel(model.id)"
        >
          <span class="option-icon">{{ model.icon }}</span>
          <div class="option-content">
            <div class="option-name">{{ model.name }}</div>
            <div class="option-desc">{{ model.description }}</div>
          </div>
          <svg
            v-if="model.id === currentModelId"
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

interface Model {
  id: string
  name: string
  description: string
  icon: string
}

const models = ref<Model[]>([])
const currentModelId = ref<string>('')
const showDropdown = ref(false)
const loading = ref(false)

const currentModel = computed(() => {
  return models.value.find((m) => m.id === currentModelId.value)
})

// 获取模型列表
async function fetchModels() {
  try {
    const res = await fetch('/api/models')
    if (res.ok) {
      const json = await res.json()
      models.value = json.data.models
      currentModelId.value = json.data.current
    }
  } catch (error) {
    console.error('获取模型列表失败:', error)
  }
}

// 切换模型
async function selectModel(modelId: string) {
  if (modelId === currentModelId.value || loading.value) return

  loading.value = true
  showDropdown.value = false

  try {
    const res = await fetch('/api/models/switch', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model_id: modelId }),
    })

    if (res.ok) {
      currentModelId.value = modelId
      // 通知父组件模型已切换
      window.dispatchEvent(new CustomEvent('model-switched', { detail: { modelId } }))
    } else {
      console.error('切换模型失败')
    }
  } catch (error) {
    console.error('切换模型失败:', error)
  } finally {
    loading.value = false
  }
}

// 点击外部关闭下拉菜单
function handleClickOutside(event: MouseEvent) {
  const target = event.target as HTMLElement
  if (!target.closest('.model-selector')) {
    showDropdown.value = false
  }
}

onMounted(() => {
  fetchModels()
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
.model-selector {
  position: relative;
}

.selector-trigger {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: #ffffff;
  border: 1.5px solid #d4c4b0;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  font-family: inherit;
  font-size: 0.95rem;
  color: #4a3728;
}

.selector-trigger:hover {
  border-color: #a07040;
  background: #faf8f5;
}

.model-icon {
  font-size: 1.2rem;
  line-height: 1;
}

.model-name {
  font-weight: 600;
  white-space: nowrap;
}

.dropdown-arrow {
  transition: transform 0.2s;
  color: #8b7355;
}

.dropdown-arrow.open {
  transform: rotate(180deg);
}

.dropdown-menu {
  position: absolute;
  top: calc(100% + 8px);
  left: 0;
  min-width: 320px;
  background: #ffffff;
  border: 1.5px solid #d4c4b0;
  border-radius: 12px;
  box-shadow: 0 8px 24px rgba(74, 55, 40, 0.12);
  overflow: hidden;
  z-index: 1000;
}

.model-option {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  cursor: pointer;
  transition: background 0.15s;
  border-bottom: 1px solid #f0e8dc;
}

.model-option:last-child {
  border-bottom: none;
}

.model-option:hover {
  background: #faf8f5;
}

.model-option.active {
  background: #f5ede4;
}

.option-icon {
  font-size: 1.5rem;
  line-height: 1;
  flex-shrink: 0;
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

/* 下拉动画 */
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
