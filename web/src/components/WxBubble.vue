<template>
  <!-- 系统消息：居中灰色 -->
  <div v-if="msg.direction === 'system'" class="bubble-system">
    <span>{{ displayContent }}</span>
  </div>

  <!-- 普通消息：左(in) 或 右(out) -->
  <div v-else class="bubble-row" :class="msg.direction">
    <!-- 头像 -->
    <div class="wx-avatar" :class="msg.direction">
      {{ avatarChar }}
    </div>

    <div class="bubble-main">
      <!-- 发送者昵称（仅 in 方向显示） -->
      <div v-if="msg.direction === 'in'" class="bubble-sender">{{ msg.sender }}</div>

      <!-- 气泡正文 -->
      <div class="bubble-body" :class="[msg.direction, typeClass]">
        <!-- 通话类型 -->
        <template v-if="msg.content_type === '06'">
          <span class="type-icon">📞</span>
          <span>{{ callContent }}</span>
        </template>
        <!-- 图片类型 -->
        <template v-else-if="msg.content_type === '02'">
          <span class="type-icon">🖼️</span><span class="type-label">图片</span>
        </template>
        <!-- 语音类型 -->
        <template v-else-if="msg.content_type === '03'">
          <span class="type-icon">🎤</span><span class="type-label">语音消息</span>
        </template>
        <!-- 位置类型 -->
        <template v-else-if="msg.content_type === '10'">
          <span class="type-icon">📍</span><span class="type-label">{{ displayContent }}</span>
        </template>
        <!-- 红包/转账 -->
        <template v-else-if="msg.content_type === '08'">
          <span class="type-icon">🧧</span><span class="type-label">红包/转账</span>
        </template>
        <!-- 小程序 -->
        <template v-else-if="msg.content_type === '09'">
          <span class="type-icon">📱</span><span class="type-label">小程序</span>
        </template>
        <!-- 文件 -->
        <template v-else-if="msg.content_type === '07'">
          <span class="type-icon">📄</span><span class="type-label">{{ displayContent }}</span>
        </template>
        <!-- 链接/文章 -->
        <template v-else-if="msg.content_type === '05'">
          <span class="type-icon">🔗</span><span class="type-label">{{ displayContent }}</span>
        </template>
        <!-- 名片 -->
        <template v-else-if="msg.content_type === '04'">
          <span class="type-icon">👤</span><span class="type-label">名片</span>
        </template>
        <!-- 默认：文本 -->
        <template v-else>
          <span class="text-content">{{ displayContent }}</span>
        </template>

        <!-- 已删除标记 -->
        <span v-if="msg.deleted" class="deleted-tag">已删除</span>
      </div>

      <!-- 时间 -->
      <div class="bubble-time" :class="msg.direction">{{ msg.send_time }}</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { RecordMessage } from '@/api'

const props = defineProps<{ msg: RecordMessage }>()

const avatarChar = computed(() => {
  const name = props.msg.sender || '?'
  return name.slice(-1)
})

const displayContent = computed(() => {
  const c = props.msg.content || ''
  // 超长截断
  return c.length > 200 ? c.slice(0, 200) + '…' : c
})

const callContent = computed(() => {
  const c = props.msg.content || ''
  if (c.includes('voip_content_voice')) return '语音通话'
  if (c.includes('voip_content_video')) return '视频通话'
  return '通话记录'
})

const typeClass = computed(() => {
  const t = props.msg.content_type
  if (t === '08') return 'type-hongbao'
  if (t === '06') return 'type-call'
  if (['02', '03', '07', '09', '05', '04', '10'].includes(t)) return 'type-media'
  return ''
})
</script>

<style scoped>
.bubble-row {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin: 6px 16px;
}

.bubble-row.out {
  flex-direction: row-reverse;
}

/* 头像 */
.wx-avatar {
  width: 36px;
  height: 36px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.8rem;
  font-weight: 700;
  flex-shrink: 0;
  color: #fff;
}

.wx-avatar.in {
  background: #8c9fc0;
}

.wx-avatar.out {
  background: #6aab6a;
}

.bubble-main {
  display: flex;
  flex-direction: column;
  max-width: 65%;
}

.bubble-sender {
  font-size: 0.72rem;
  color: #999;
  margin-bottom: 3px;
  padding-left: 2px;
}

/* 气泡正文 */
.bubble-body {
  display: inline-flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 4px;
  padding: 9px 12px;
  border-radius: 8px;
  font-size: 0.9rem;
  line-height: 1.55;
  word-break: break-all;
  position: relative;
}

.bubble-body.in {
  background: #ffffff;
  border: 1px solid #e5e5e5;
  border-top-left-radius: 2px;
}

.bubble-body.out {
  background: #9eea6a;
  border-top-right-radius: 2px;
}

.bubble-body.type-hongbao {
  background: #f99f3e;
  color: #fff;
}

.bubble-body.type-call {
  background: #f0f0f0;
  color: #666;
  font-style: italic;
}

.bubble-body.type-media {
  background: #f5f5f5;
  border: 1px solid #e0e0e0;
  color: #555;
}

.text-content {
  white-space: pre-wrap;
}

.type-icon {
  font-size: 1rem;
}

.type-label {
  color: #555;
}

.deleted-tag {
  font-size: 0.7rem;
  color: #e53935;
  margin-left: 6px;
  border: 1px solid #e53935;
  border-radius: 3px;
  padding: 0 4px;
}

/* 时间 */
.bubble-time {
  font-size: 0.7rem;
  color: #bbb;
  margin-top: 3px;
}

.bubble-time.in {
  text-align: left;
  padding-left: 2px;
}

.bubble-time.out {
  text-align: right;
  padding-right: 2px;
}

/* 系统消息 */
.bubble-system {
  text-align: center;
  margin: 8px 24px;
}

.bubble-system span {
  display: inline-block;
  font-size: 0.75rem;
  color: #aaa;
  background: #f0f0f0;
  border-radius: 10px;
  padding: 2px 12px;
}
</style>