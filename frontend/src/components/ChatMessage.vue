<template>
  <div class="message-wrapper" :class="{ 'is-user': isUser }">
    <!-- 头像 -->
    <div class="avatar" :class="{ 'user-avatar': isUser }" v-if="false">
      <img v-if="!isUser && !message.streaming" :src="traffyAvatar" class="avatar-img" />
      <div v-else-if="message.streaming" class="thinking-dots">
        <span class="dot"></span>
        <span class="dot"></span>
        <span class="dot"></span>
      </div>
      <span v-else class="user-avatar-icon">U</span>
    </div>

    <div class="message-bubble" :class="{ 'user-bubble': isUser, 'ai-bubble': !isUser, 'error-bubble': message.hasError }">
      <!-- 用户图片 -->
      <img v-if="message.imageUrl && isUser" :src="message.imageUrl" class="message-image" />

      <!-- AI消息 -->
      <div v-if="!isUser" class="markdown-content" v-html="renderedContent"></div>

      <!-- 用户消息 -->
      <p v-else class="message-text">{{ message.content }}</p>

      <!-- 思考中 -->
      <div v-if="message.streaming && !message.content" class="thinking-text">
        塔菲正在思考...
      </div>

      <!-- 错误状态 -->
      <div v-if="message.hasError && !message.streaming" class="error-actions" @click="handleRetry">
        <span class="retry-btn">Retry</span>
      </div>
    </div>

    <!-- 时间戳 -->
    <div class="timestamp">{{ formatTime(message.timestamp) }}</div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { marked } from 'marked'
import type { Message } from '@/types'
import traffyAvatar from '@/assets/traffy.png'

const props = defineProps<{
  message: Message
}>()

const emit = defineEmits<{
  retry: [messageId: string]
}>()

const isUser = computed(() => props.message.role === 'user')

const renderedContent = computed(() => {
  if (isUser.value) return ''
  const content = props.message.content || ''
  try {
    return marked.parse(content) as string
  } catch (e) {
    return content
  }
})

const formatTime = (timestamp: number) => {
  const date = new Date(timestamp)
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

const handleRetry = () => {
  emit('retry', props.message.id)
}
</script>

<style lang="scss" scoped>
.message-wrapper {
  display: flex;
  flex-direction: row;
  align-items: flex-start;
  margin-bottom: 20px;
  animation: fadeInUp 0.35s ease-out;

  &.is-user {
    flex-direction: row-reverse;

    .message-bubble {
      margin-left: 0;
      margin-right: 0;
    }

    .timestamp {
      margin-right: 0;
      margin-left: 0;
      text-align: right;
    }
  }
}

.avatar {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  overflow: hidden;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #fda5d5, #ff8fcf);
  box-shadow: 0 4px 12px rgba(253, 165, 213, 0.35);
  transition: transform 0.2s ease;

  &:hover {
    transform: scale(1.05);
  }

  &.user-avatar {
    background: linear-gradient(135deg, #a8d8ea, #aa96da);
  }

  .avatar-img {
    width: 100%;
    height: 100%;
  }

  .user-avatar-icon {
    font-size: 22px;
  }
}

.thinking-dots {
  display: flex;
  gap: 4px;
  align-items: center;

  .dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background-color: #fff;
    animation: bounce 1s ease-in-out infinite;

    &:nth-child(2) { animation-delay: 0.15s; }
    &:nth-child(3) { animation-delay: 0.3s; }
  }
}

.message-bubble {
  display: flex;
  flex-direction: column;
  max-width: 72%;
  padding: 14px 18px;
  border-radius: 20px;
  margin-left: 12px;
  position: relative;
}

.ai-bubble {
  background: linear-gradient(145deg, #fffcfd, #fff5f8);
  border: 1px solid #fce7f3;
  box-shadow: 0 4px 20px rgba(253, 165, 213, 0.15);
  border-bottom-left-radius: 6px;
}

.user-bubble {
  background: linear-gradient(145deg, #fda5d5, #ff8fcf);
  box-shadow: 0 4px 16px rgba(253, 165, 213, 0.3);
  border-bottom-right-radius: 6px;

  .message-text {
    color: #fff;
  }
}

.error-bubble {
  border: 2px solid #ff6b6b;
  background: linear-gradient(145deg, #fff5f5, #fff0f0);
}

.message-image {
  max-width: 200px;
  border-radius: 12px;
  margin-bottom: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.message-text {
  font-size: 14px;
  line-height: 1.65;
  color: #555;
  white-space: pre-wrap;
  word-break: break-word;
  margin: 0;
}

.thinking-text {
  font-size: 13px;
  color: #c9a0b8;
  font-style: italic;
}

.error-actions {
  margin-top: 10px;
  display: flex;
  justify-content: flex-end;

  .retry-btn {
    font-size: 12px;
    color: #ff6b6b;
    padding: 5px 12px;
    background: rgba(255, 107, 107, 0.08);
    border: 1px solid rgba(255, 107, 107, 0.2);
    border-radius: 12px;
    cursor: pointer;
    transition: all 0.2s ease;

    &:hover {
      background: rgba(255, 107, 107, 0.15);
    }
  }
}

.timestamp {
  font-size: 11px;
  color: #d4c0d0;
  margin-left: 60px;
  margin-top: 4px;
}

/* Markdown 样式 */
.markdown-content {
  font-size: 14px;
  line-height: 1.7;
  color: #4a3f4a;
  display: block;
  width: 100%;
  word-wrap: break-word;
  overflow-wrap: break-word;

  :deep(h1) {
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 10px;
    color: #d4608a;
  }

  :deep(h2) {
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 8px;
    color: #d4608a;
  }

  :deep(h3) {
    font-size: 15px;
    font-weight: 600;
    margin-bottom: 6px;
  }

  :deep(p) {
    margin-bottom: 10px;

    &:last-child { margin-bottom: 0; }
  }

  :deep(ul), :deep(ol) {
    margin-bottom: 10px;
    padding-left: 20px;
  }

  :deep(li) { margin-bottom: 5px; }

  :deep(code) {
    background: linear-gradient(135deg, #fff5f8, #fff0f5);
    border: 1px solid #fce7f3;
    padding: 2px 6px;
    border-radius: 6px;
    font-family: 'Fira Code', monospace;
    font-size: 13px;
  }

  :deep(pre) {
    background: linear-gradient(145deg, #fefcfd, #fef5f8);
    border: 1px solid #fce7f3;
    padding: 12px;
    border-radius: 12px;
    overflow-x: auto;
    margin-bottom: 10px;
    box-shadow: inset 0 2px 4px rgba(253, 165, 213, 0.1);

    code {
      background: none;
      border: none;
      padding: 0;
    }
  }

  :deep(blockquote) {
    border-left: 3px solid linear-gradient(180deg, #fda5d5, #ff8fcf);
    padding-left: 14px;
    color: #8a7a8a;
    font-style: italic;
    margin-bottom: 10px;
    background: linear-gradient(90deg, rgba(253, 165, 213, 0.08), transparent);
    padding: 8px 14px;
    border-radius: 0 8px 8px 0;
  }

  :deep(a) {
    color: #e0899a;
    text-decoration: none;
    border-bottom: 1px dashed #fda5d5;

    &:hover {
      border-bottom-style: solid;
    }
  }

  :deep(strong) { font-weight: 600; color: #d4608a; }
  :deep(em) { font-style: italic; color: #9a7080; }

  :deep(table) {
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 10px;
    border-radius: 8px;
    overflow: hidden;
  }

  :deep(th), :deep(td) {
    border: 1px solid #fce7f3;
    padding: 8px 12px;
    text-align: left;
  }

  :deep(th) {
    background: linear-gradient(135deg, #fff5f8, #fff0f5);
    font-weight: 600;
  }

  :deep(hr) {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, #fce7f3, transparent);
    margin: 16px 0;
  }

  :deep(img) {
    max-width: 100%;
    border-radius: 10px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  }
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(12px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-4px); }
}
</style>