import { createRouter, createWebHistory } from 'vue-router'
import ChatView from '@/views/ChatView.vue'
import HistoryView from '@/views/HistoryView.vue'
import RecordView from '@/views/RecordView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', redirect: '/chat' },
    { path: '/chat', name: 'chat', component: ChatView },
    { path: '/chat/:sessionId', name: 'chat-session', component: ChatView },
    { path: '/history', name: 'history', component: HistoryView },
    { path: '/record', name: 'record', component: RecordView },
  ],
})

export default router
