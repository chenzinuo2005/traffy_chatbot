<template>
  <div class="chat-window">
    <!-- 背景装饰 -->
    <div class="bg-decoration">
      <div class="floating-shape shape-1"></div>
      <div class="floating-shape shape-2"></div>
      <div class="floating-shape shape-3"></div>
    </div>

    <!-- 聊天区域 -->
    <div class="chat-scroll" ref="scrollRef">
      <div class="chat-content">
        <!-- 空状态 -->
        <div v-if="messages.length === 0" class="empty-state">
          <div class="empty-icon">
            <img :src="traffyAvatar" class="taffy-avatar" />
            <div class="avatar-glow"></div>
          </div>
          <p class="empty-title">永雏塔菲喵~</p>
          <p class="empty-desc">我是王牌侦探发明家塔菲，有什么想问的吗？</p>
          <div class="empty-hints">
            <span class="hint-tag">Chat</span>
            <span class="hint-tag">Image</span>
            <span class="hint-tag">Search</span>
          </div>
        </div>

        <!-- 消息列表 -->
        <template v-else>
          <ChatMessage
            v-for="(msg, index) in messages"
            :key="msg.id"
            :message="msg"
            :style="{ animationDelay: `${index * 0.05}s` }"
            class="message-item"
            @retry="emit('retry', msg.id)"
          />

          <!-- 思考中状态 -->
          <div v-if="isProcessing" class="thinking-indicator">
            <div class="thinking-dots">
              <span class="dot"></span>
              <span class="dot"></span>
              <span class="dot"></span>
            </div>
            <span class="thinking-text">塔菲正在思考...</span>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'
import type { Message } from '@/types'
import traffyAvatar from '@/assets/traffy.png'
import ChatMessage from './ChatMessage.vue'

const props = defineProps<{
  messages: Message[]
  isProcessing?: boolean
}>()

const emit = defineEmits<{
  retry: [messageId: string]
}>()

const scrollRef = ref<HTMLElement | null>(null)

watch(() => props.messages.length, () => {
  nextTick(() => scrollToBottom())
})

watch(() => props.isProcessing, (processing) => {
  if (!processing) {
    nextTick(() => scrollToBottom())
  }
})

const scrollToBottom = () => {
  nextTick(() => {
    if (scrollRef.value) {
      scrollRef.value.scrollTop = scrollRef.value.scrollHeight
    }
  })
}
</script>

<style lang="scss" scoped>
.chat-window {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  min-height: 0;
  position: relative;
}

.bg-decoration {
  position: absolute;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
  z-index: 0;
}

.floating-shape {
  position: absolute;
  border-radius: 50%;
  opacity: 0.15;
  filter: blur(40px);

  &.shape-1 {
    width: 200px;
    height: 200px;
    background: linear-gradient(135deg, #fda5d5, #ffb6c1);
    top: 10%;
    left: -5%;
    animation: float1 8s ease-in-out infinite;
  }

  &.shape-2 {
    width: 150px;
    height: 150px;
    background: linear-gradient(135deg, #ffd6e7, #ffb6c1);
    bottom: 20%;
    right: -3%;
    animation: float2 10s ease-in-out infinite;
  }

  &.shape-3 {
    width: 100px;
    height: 100px;
    background: linear-gradient(135deg, #fff0f5, #fda5d5);
    top: 50%;
    right: 10%;
    animation: float3 12s ease-in-out infinite;
  }
}

@keyframes float1 {
  0%, 100% { transform: translate(0, 0); }
  50% { transform: translate(20px, 30px); }
}

@keyframes float2 {
  0%, 100% { transform: translate(0, 0); }
  50% { transform: translate(-15px, -20px); }
}

@keyframes float3 {
  0%, 100% { transform: translate(0, 0); }
  50% { transform: translate(10px, -15px); }
}

.chat-scroll {
  flex: 1;
  overflow-y: auto;
  scroll-behavior: smooth;
  min-height: 0;
  position: relative;
  z-index: 1;
}

.chat-content {
  padding: 24px;
  min-height: 0;
  display: flex;
  flex-direction: column;
  flex: 1;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding-top: 80px;
  animation: fadeInUp 0.6s ease-out;

  .empty-icon {
    position: relative;
    width: 96px;
    height: 96px;
    margin-bottom: 20px;

    .taffy-avatar {
      width: 100%;
      height: 100%;
      border-radius: 50%;
      position: relative;
      z-index: 1;
    }

    .avatar-glow {
      position: absolute;
      inset: -8px;
      border-radius: 50%;
      background: linear-gradient(135deg, #fda5d5, #ff8fcf);
      filter: blur(16px);
      opacity: 0.5;
      z-index: 0;
    }
  }

  .empty-title {
    font-size: 20px;
    font-weight: 600;
    background: linear-gradient(135deg, #fda5d5, #ff6b9d);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 10px;
    letter-spacing: 2px;
  }

  .empty-desc {
    font-size: 14px;
    color: #b8a0b0;
    margin-bottom: 24px;
  }

  .empty-hints {
    display: flex;
    gap: 12px;

    .hint-tag {
      padding: 6px 14px;
      background: linear-gradient(135deg, #fff5f8, #fff0f5);
      border: 1px solid #fce7f3;
      border-radius: 20px;
      font-size: 12px;
      color: #d4a0b8;
    }
  }
}

.message-item {
  animation: fadeInUp 0.4s ease-out backwards;
}

.thinking-indicator {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 20px;
  background: linear-gradient(135deg, #fffcfd, #fff5f8);
  border: 1px solid #fce7f3;
  border-radius: 20px;
  width: fit-content;
  margin-top: 16px;
  box-shadow: 0 4px 16px rgba(253, 165, 213, 0.15);

  .thinking-dots {
    display: flex;
    gap: 5px;

    .dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: linear-gradient(135deg, #fda5d5, #ff8fcf);

      &:nth-child(2) {
        animation-delay: 0.15s;
      }

      &:nth-child(3) {
        animation-delay: 0.3s;
      }
    }
  }

  .thinking-text {
    font-size: 13px;
    color: #c9a0b8;
    font-style: italic;
  }
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(16px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-6px); }
}
</style>