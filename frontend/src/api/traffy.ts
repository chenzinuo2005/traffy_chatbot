/**
 * API 调用封装
 */
const API_BASE = "http://localhost:8001"

/**
 * 获取 OSS 预签名上传 URL
 */
export async function getOssPresignUrl(filename: string): Promise<{
  uploadUrl: string
  accessUrl: string
  contentType: string
}> {
  const response = await fetch(`${API_BASE}/api/v1/oss/presign?filename=${filename}`)
  if (!response.ok) {
    throw new Error("获取上传 URL 失败")
  }
  const data = await response.json()
  return {
    uploadUrl: data.uploadUrl.trim().replace(/^["']|["']$/g, ''),
    accessUrl: data.accessUrl.trim().replace(/^["']|["']$/g, ''),
    contentType: data.contentType
  }
}

/**
 * 上传图片到 OSS
 */
export async function uploadImageToOss(file: File): Promise<string> {
  const ext = file.name.split(".").pop() || "jpg"
  const filename = `${Date.now()}.${ext}`

  const { uploadUrl, accessUrl, contentType } = await getOssPresignUrl(filename)

  const response = await fetch(uploadUrl, {
    method: "PUT",
    body: file,
    headers: {
      "Content-Type": contentType
    }
  })

  if (!response.ok) {
    throw new Error(`图片上传失败: ${response.status}`)
  }

  return accessUrl
}

/**
 * 流式聊天
 */
export async function streamChat(
  message: string,
  onChunk: (chunk: string) => void,
  image_url?: string,
  threadId?: string
): Promise<void> {
  const response = await fetch(`${API_BASE}/api/v1/chat/stream`, {
    method: "POST",
    body: JSON.stringify({
      message,
      image_url: image_url,
      thread_id: threadId
    }),
    headers: {
      "Content-Type": "application/json"
    }
  })

  if (!response.ok) {
    throw new Error("请求失败")
  }

  const reader = response.body?.getReader()
  if (!reader) {
    throw new Error("无法读取响应流")
  }

  const decoder = new TextDecoder()
  let buffer = ""

  while (true) {
    const { done, value } = await reader.read()
    if (done) {
      break
    }
    buffer += decoder.decode(value, { stream: true })

    // 处理 SSE 格式：按 \n\n 分割
    while (buffer.includes('\n\n')) {
      const msgEnd = buffer.indexOf('\n\n')
      const rawMsg = buffer.slice(0, msgEnd)
      buffer = buffer.slice(msgEnd + 2)

      // 处理多行 data: 情况（如 "data: line1\ndata: line2"）
      const lines = rawMsg.split('\n')
      for (const line of lines) {
        if (line.startsWith("data: ")) {
          const data = line.slice(6)
          if (data) {
            onChunk(data)
          }
        }
      }
    }
  }
}

/**
 * 获取聊天历史
 */
export async function getChatHistory(threadId: string): Promise<{ role: string; content: string }[]> {
  const response = await fetch(`${API_BASE}/api/v1/chat/messages?thread_id=${threadId}`)
  if (!response.ok) {
    throw new Error("获取历史消息失败")
  }
  const data = await response.json()
  return data.messages
}

/**
 * 清空聊天历史
 */
export async function clearChatHistory(threadId: string): Promise<void> {
  const response = await fetch(`${API_BASE}/api/v1/chat/messages?thread_id=${threadId}`, {
    method: "DELETE"
  })
  if (!response.ok) {
    throw new Error("清空历史消息失败")
  }
}

/**
 * 生成 UUID
 */
export function generateUUID(): string {
  return "10000000-1000-4000-8000-100000000000".replace(/[018]/g, (c) =>
    (parseInt(c) ^ (crypto.getRandomValues(new Uint8Array(1))[0] & (15 >> (parseInt(c) / 4)))).toString(16)
  )
}