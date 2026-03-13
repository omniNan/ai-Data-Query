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
  await fetch(`${BASE}/history/${sessionId}`, { method: 'DELETE' })
}
