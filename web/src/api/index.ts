/** API 基础地址（开发时由 vite proxy 转发） */
const BASE = '/api'

export interface ToolCallInfo {
  tool_name: string
  tool_args: Record<string, unknown>
  tool_result: string
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  timestamp: string
  tool_calls?: ToolCallInfo[]
}

export interface SessionSummary {
  session_id: string
  title: string
  created_at: string
  updated_at: string
  message_count: number
}

export interface SessionDetail {
  session_id: string
  title: string
  created_at: string
  updated_at: string
  messages: ChatMessage[]
}

/** SSE 事件类型 */
export type SseEvent =
  | { type: 'tool_start'; tool: string; args: Record<string, unknown> }
  | { type: 'tool_result'; tool: string; result: string }
  | { type: 'answer'; content: string }
  | { type: 'done'; session_id: string }
  | { type: 'error'; message: string }

/**
 * 发送消息，以 SSE 流式方式接收返回。
 * onEvent 每次收到服务器事件时回调。
 */
export async function sendMessage(
  message: string,
  sessionId: string | null,
  onEvent: (event: SseEvent) => void,
): Promise<string> {
  const res = await fetch(`${BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, session_id: sessionId }),
  })

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || '请求失败')
  }

  // 从响应头获取 session_id（新建会话时由后端写入）
  const headerSessionId = res.headers.get('X-Session-Id') || ''

  const reader = res.body!.getReader()
  const decoder = new TextDecoder()
  let buf = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buf += decoder.decode(value, { stream: true })
    const lines = buf.split('\n')
    buf = lines.pop()! // 最后一段可能不完整，留到下次

    for (const line of lines) {
      if (!line.startsWith('data: ')) continue
      const raw = line.slice(6).trim()
      if (!raw) continue
      try {
        const evt = JSON.parse(raw) as SseEvent
        onEvent(evt)
      } catch {
        // 忽略解析错误
      }
    }
  }

  return headerSessionId
}

/** 获取所有会话列表 */
export async function getHistory(): Promise<SessionSummary[]> {
  const res = await fetch(`${BASE}/history`)
  const json = await res.json()
  return json.data as SessionSummary[]
}

/** 获取单个会话详情 */
export async function getSessionDetail(sessionId: string): Promise<SessionDetail> {
  const res = await fetch(`${BASE}/history/${sessionId}`)
  const json = await res.json()
  return json.data as SessionDetail
}

/** 删除会话 */
export async function deleteSession(sessionId: string): Promise<void> {
  const res = await fetch(`${BASE}/history/${sessionId}`, { method: 'DELETE' })
  if (!res.ok) {
    throw new Error('删除失败')
  }
}

// ══════════════════════════════════════════════════
// 记录查询 API
// ══════════════════════════════════════════════════

export interface ContactItem {
  id: string
  name: string
  app: string
  msg_count: number
  last_time: string
  first_time: string
}

export interface GroupItem {
  id: string
  name: string
  msg_count: number
  last_time: string
  first_time: string
}

export interface TypeStat {
  content_type: string
  label: string
  count: number
}

export interface RecordMessage {
  direction: 'in' | 'out' | 'system'
  sender: string
  content: string
  content_type: string
  send_time: string
  deleted: boolean
}

export interface MessagesResult {
  total: number
  page: number
  page_size: number
  messages: RecordMessage[]
  type_stats: TypeStat[]
}

/** 已解析的结构化消息分类数据（AI 返回） */
export interface ParsedMessages {
  type: 'messages'
  contact_name: string
  contact_id: string
  chat_type: 'private' | 'group'
  total: number
  query_desc: string
  categories: {
    label: string
    content_type: string
    count: number
    messages: RecordMessage[]
  }[]
}

export type RecordSseEvent =
  | { type: 'tool_start'; tool: string; args: Record<string, unknown> }
  | { type: 'tool_result'; tool: string; result: string }
  | { type: 'answer'; content: string; parsed: ParsedMessages | null }
  | { type: 'done' }
  | { type: 'error'; message: string }

/** 获取私聊联系人列表 */
export async function getContacts(limit = 50): Promise<ContactItem[]> {
  const res = await fetch(`${BASE}/record/contacts?limit=${limit}`)
  const json = await res.json()
  return json.data as ContactItem[]
}

/** 获取群聊列表 */
export async function getGroups(limit = 50): Promise<GroupItem[]> {
  const res = await fetch(`${BASE}/record/groups?limit=${limit}`)
  const json = await res.json()
  return json.data as GroupItem[]
}

/** 获取消息（分页，不经 LLM） */
export async function getMessages(params: {
  chatId: string
  chatType?: 'private' | 'group'
  contentType?: string
  page?: number
  pageSize?: number
  keyword?: string
}): Promise<MessagesResult> {
  const q = new URLSearchParams({
    chat_id: params.chatId,
    chat_type: params.chatType ?? 'private',
    content_type: params.contentType ?? '',
    page: String(params.page ?? 1),
    page_size: String(params.pageSize ?? 50),
    keyword: params.keyword ?? '',
  })
  const res = await fetch(`${BASE}/record/messages?${q}`)
  const json = await res.json()
  return json.data as MessagesResult
}

/** AI 查询聊天记录（SSE） */
export async function recordChat(
  message: string,
  history: { role: string; content: string }[],
  onEvent: (event: RecordSseEvent) => void,
): Promise<void> {
  const res = await fetch(`${BASE}/record/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, history }),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || '请求失败')
  }
  const reader = res.body!.getReader()
  const decoder = new TextDecoder()
  let buf = ''
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buf += decoder.decode(value, { stream: true })
    const lines = buf.split('\n')
    buf = lines.pop()!
    for (const line of lines) {
      if (!line.startsWith('data: ')) continue
      const raw = line.slice(6).trim()
      if (!raw) continue
      try { onEvent(JSON.parse(raw) as RecordSseEvent) } catch { /* ignore */ }
    }
  }
}
