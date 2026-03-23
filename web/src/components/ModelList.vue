<template>
  <div class="model-list">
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
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

interface Model {
  id: string
  name: string
  description: string
  icon: string
}

const models = ref<Model[]>([])
const currentModelId = ref<string>('')
const loading = ref(false)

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

async function selectModel(modelId: string) {
  if (modelId === currentModelId.value || loading.value) return

  loading.value = true

  try {
    const res = await fetch('/api/models/switch', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model_id: modelId }),
    })

    if (res.ok) {
      currentModelId.value = modelId
      window.dispatchEvent(new CustomEvent('model-switched', { detail: { modelId } }))
    }
  } catch (error) {
    console.error('切换模型失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchModels()
})
</script>

<style scoped>
.model-list {
  display: flex;
  flex-direction: column;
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
</style>
