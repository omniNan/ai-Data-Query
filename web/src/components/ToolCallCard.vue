<template>
  <div class="tool-card">
    <div class="tool-header" @click="open = !open">
      <span class="tool-icon">⚙</span>
      <span class="tool-name">{{ toolName }}</span>
      <span class="tool-args">{{ argsPreview }}</span>
      <svg class="chevron" :class="{ rotated: open }" width="14" height="14" viewBox="0 0 24 24" fill="none"
        stroke="currentColor" stroke-width="2">
        <polyline points="6 9 12 15 18 9" />
      </svg>
    </div>
    <div v-if="open" class="tool-result">
      <pre>{{ result }}</pre>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'

const props = defineProps<{
  toolName: string
  toolArgs: Record<string, unknown>
  result?: string
}>()

const open = ref(false)

const argsPreview = computed(() => {
  const entries = Object.entries(props.toolArgs)
  if (!entries.length) return ''
  return `(${entries.map(([k, v]) => `${k}: ${String(v).slice(0, 40)}`).join(', ')})`
})
</script>

<style scoped>
.tool-card {
  background: #161b22;
  border: 1px solid #30363d;
  border-left: 3px solid var(--color-tool);
  border-radius: 8px;
  margin: 6px 0;
  overflow: hidden;
  font-size: 0.82rem;
}

.tool-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 7px 12px;
  cursor: pointer;
  user-select: none;
  transition: background 0.1s;
}

.tool-header:hover {
  background: #1c2128;
}

.tool-icon {
  color: var(--color-tool);
  font-size: 0.9em;
}

.tool-name {
  color: var(--color-tool);
  font-weight: 600;
}

.tool-args {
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

.tool-result {
  padding: 8px 12px;
  border-top: 1px solid #30363d;
}

.tool-result pre {
  white-space: pre-wrap;
  word-break: break-all;
  color: var(--color-text-muted);
  font-size: 0.85em;
  max-height: 200px;
  overflow-y: auto;
}
</style>