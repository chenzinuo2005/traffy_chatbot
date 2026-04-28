<template>
  <div class="app-container">
    <!-- 标题栏 -->
    <header class="header">
      <div class="header-content">
        <div class="header-left">
          <img :src="traffyAvatar" class="header-avatar" />
          <div class="header-info">
            <h1 class="header-title">永雏塔菲</h1>
          </div>
        </div>
      </div>
    </header>

    <!-- 聊天窗口 -->
    <div class="chat-area">
      <div class="content-wrapper">
        <ChatWindow
          :messages="messages"
          :is-processing="isProcessing"
          @retry="handleRetry"
        />
      </div>
    </div>

    <!-- 输入区域 -->
    <div class="input-area">
      <div class="content-wrapper">
        <ChatInput
          :disabled="isProcessing"
          @send="handleSend"
          @new-chat="handleNewChat"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import type { Message } from '@/types'
import { streamChat, uploadImageToOss, getChatHistory, clearChatHistory, generateUUID } from '@/api/traffy'
import ChatWindow from './components/ChatWindow.vue'
import ChatInput from './components/ChatInput.vue'
import traffyAvatar from '@/assets/traffy.png'

const messages = ref<Message[]>([])
const isProcessing = ref(false)
const threadId = ref('')
const messageIdCounter = ref(0)

const addMessage = (msg: Omit<Message, 'id' | 'timestamp'>): Message => {
  messageIdCounter.value++
  const newMsg: Message = {
    ...msg,
    id: `msg_${messageIdCounter.value}_${Date.now()}`,
    timestamp: Date.now()
  }
  messages.value.push(newMsg)
  return newMsg
}

const scrollToBottom = () => {
  nextTick(() => {
    const scrollView = document.querySelector('.chat-scroll') as HTMLElement
    if (scrollView) {
      scrollView.scrollTop = scrollView.scrollHeight
    }
  })
}

const loadHistory = async (id: string) => {
  try {
    const history = await getChatHistory(id)
    if (history && history.length > 0) {
      const loadedMessages: Message[] = history.map((msg, index) => {
        let content = ''
        let imageUrl: string | undefined

        if (typeof msg.content === 'string') {
          content = msg.content
        } else if (Array.isArray(msg.content)) {
          const parts = msg.content as { type: string; text?: string; url?: string }[]
          for (const part of parts) {
            if (part.type === 'text' && part.text) {
              content += part.text
            } else if (part.type === 'image' && part.url) {
              imageUrl = part.url
            }
          }
        }

        return {
          id: `history_${index}_${Date.now()}`,
          role: msg.role as 'user' | 'assistant',
          content,
          imageUrl,
          timestamp: Date.now() - (history.length - index) * 1000
        }
      })
      messages.value = loadedMessages
      messageIdCounter.value = loadedMessages.length
    }
  } catch (error) {
    console.error('加载历史消息失败:', error)
  }
}

const handleNewChat = async () => {
  if (threadId.value) {
    try {
      await clearChatHistory(threadId.value)
    } catch (error) {
      console.error('清空历史失败:', error)
    }
  }
  const newThreadId = generateUUID()
  localStorage.setItem('thread_id', newThreadId)
  threadId.value = newThreadId
  messages.value = []
  messageIdCounter.value = 0
}

const executeChat = async (text: string, imageUrl: string | undefined, assistantMsg: Message) => {
  return new Promise<void>((resolve, reject) => {
    streamChat(
      text,
      (chunk) => {
        const msgIndex = messages.value.findIndex(m => m.id === assistantMsg.id)
        if (msgIndex !== -1) {
          messages.value[msgIndex].content += chunk
          scrollToBottom()
        }
      },
      imageUrl,
      threadId.value
    )
      .then(() => resolve())
      .catch((error) => reject(error))
  })
}

const handleRetry = async (messageId: string) => {
  const msgIndex = messages.value.findIndex(m => m.id === messageId)
  if (msgIndex === -1) return

  const failedMsg = messages.value[msgIndex]
  if (failedMsg.role !== 'assistant' || !failedMsg.hasError) return

  if (msgIndex === 0) return
  const userMsg = messages.value[msgIndex - 1]
  if (userMsg.role !== 'user') return

  messages.value[msgIndex] = {
    ...failedMsg,
    content: '',
    streaming: true,
    hasError: false
  }
  isProcessing.value = true
  scrollToBottom()

  try {
    await executeChat(userMsg.content, userMsg.imageUrl, failedMsg)
  } catch (error) {
    const idx = messages.value.findIndex(m => m.id === messageId)
    if (idx !== -1) {
      messages.value[idx].hasError = true
      messages.value[idx].content += `\n[错误]: 请求失败，点击重试`
    }
  } finally {
    isProcessing.value = false
    const idx = messages.value.findIndex(m => m.id === messageId)
    if (idx !== -1) {
      messages.value[idx].streaming = false
    }
    scrollToBottom()
  }
}

const handleSend = async (text: string, file?: File) => {
  if (isProcessing.value) return

  let imageUrl: string | undefined

  if (file) {
    try {
      imageUrl = await uploadImageToOss(file)
    } catch (error) {
      console.error('图片上传失败:', error)
      addMessage({
        role: 'assistant',
        content: '图片上传失败，请稍后重试。'
      })
      return
    }
  }

  addMessage({
    role: 'user',
    content: text || '上传了一张图片',
    imageUrl
  })

  isProcessing.value = true
  scrollToBottom()

  const assistantMsg = addMessage({
    role: 'assistant',
    content: '',
    streaming: true
  })

  try {
    await executeChat(text || '这是我发的一张图片，帮我看看', imageUrl, assistantMsg)
  } catch (error) {
    const msgIndex = messages.value.findIndex(m => m.id === assistantMsg.id)
    if (msgIndex !== -1) {
      messages.value[msgIndex].hasError = true
      messages.value[msgIndex].content += `\n[错误]: 请求失败，点击重试`
    }
  } finally {
    isProcessing.value = false
    const msgIndex = messages.value.findIndex(m => m.id === assistantMsg.id)
    if (msgIndex !== -1) {
      messages.value[msgIndex].streaming = false
    }
    scrollToBottom()
  }
}

onMounted(() => {
  let storedThreadId = localStorage.getItem('thread_id')
  if (!storedThreadId) {
    storedThreadId = generateUUID()
    localStorage.setItem('thread_id', storedThreadId)
  }
  threadId.value = storedThreadId
  loadHistory(storedThreadId)
})
</script>

<style lang="scss" scoped>
.app-container {
  display: flex;
  flex-direction: column;
  width: 100%;
  height: 100vh;
  background: linear-gradient(180deg, #fffcfd, #fff5f8, #fff0f5);
}

.header {
  flex-shrink: 0;
  height: 60px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.98), rgba(255, 252, 253, 0.98));
  backdrop-filter: blur(12px);
  border-bottom: 1px solid rgba(252, 231, 243, 0.8);
  box-shadow: 0 4px 20px rgba(253, 165, 213, 0.08);

  .header-content {
    max-width: 100%;
    margin: 0 auto;
    padding: 0 24px;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .header-left {
    display: flex;
    align-items: center;
    gap: 14px;
  }

  .header-avatar {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: linear-gradient(135deg, #fda5d5, #ff8fcf);
    box-shadow: 0 4px 16px rgba(253, 165, 213, 0.35);
    padding: 2px;
  }

  .header-info {
    display: flex;
    flex-direction: column;

    .header-title {
      font-size: 17px;
      font-weight: 600;
      background: linear-gradient(135deg, #d4608a, #e0899a);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
      margin: 0;
      letter-spacing: 1px;
    }
  }
}

.chat-area {
  flex: 1;
  overflow: hidden;
  min-height: 0;
  display: flex;
  flex-direction: column;
}

.content-wrapper {
  max-width: 800px;
  margin: 0 auto;
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.input-area {
  flex-shrink: 0;
}
</style>