<template>
  <div class="md-body" v-html="rendered"></div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { marked } from 'marked'

const props = defineProps<{ content: string }>()

// 配置 marked
marked.setOptions({ breaks: true, gfm: true } as never)

const rendered = computed(() => {
  const result = marked.parse(props.content || '')
  // marked 可能返回 Promise（当使用 async renderer 时），这里确保同步
  return typeof result === 'string' ? result : ''
})
</script>