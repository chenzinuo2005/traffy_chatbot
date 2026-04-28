<template>
  <div class="input-wrapper">
    <!-- 新建对话按钮 -->
    <button class="new-chat-btn" @click="handleNewChat">
      <span class="btn-icon">New</span>
      <span class="btn-text">新建对话</span>
    </button>

    <!-- 输入区域 -->
    <div class="input-row">
      <!-- 图片预览 -->
      <div v-if="previewUrl" class="image-preview">
        <img :src="previewUrl" class="preview-img" />
        <span class="remove-btn" @click="removeImage">×</span>
      </div>

      <!-- 输入框 -->
      <textarea
        ref="textareaRef"
        v-model="inputText"
        class="text-input"
        placeholder="和塔菲聊聊吧~"
        :disabled="disabled"
        @keydown.enter.exact.prevent="handleSend"
        @input="autoResize"
        rows="1"
      />
      <input
        type="file"
        ref="fileInputRef"
        accept="image/*"
        class="hidden-input"
        @change="handleFileChange"
      />

      <!-- 图片按钮 -->
      <button class="action-btn image-btn" @click="triggerFileInput" :disabled="disabled">
        <span class="btn-icon-text">Img</span>
      </button>

      <!-- 发送按钮 -->
      <button
        class="action-btn send-btn"
        @click="handleSend"
        :disabled="disabled || !canSend"
        :class="{ 'ready': canSend }"
      >
        <span class="btn-icon-text">Send</span>
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick } from 'vue'

const props = defineProps<{
  disabled?: boolean
}>()

const emit = defineEmits<{
  send: [text: string, file?: File]
  newChat: []
}>()

const inputText = ref('')
const selectedFile = ref<File | undefined>()
const previewUrl = ref('')
const fileInputRef = ref<HTMLInputElement | null>(null)
const textareaRef = ref<HTMLTextAreaElement | null>(null)

const canSend = computed(() => inputText.value.trim() || selectedFile.value)

const autoResize = () => {
  nextTick(() => {
    const textarea = textareaRef.value
    if (textarea) {
      textarea.style.height = 'auto'
      textarea.style.height = Math.min(textarea.scrollHeight, 160) + 'px'
    }
  })
}

const handleSend = () => {
  if (props.disabled || !canSend.value) return
  emit('send', inputText.value.trim(), selectedFile.value)
  inputText.value = ''
  nextTick(() => {
    if (textareaRef.value) {
      textareaRef.value.style.height = 'auto'
    }
  })
  removeImage()
}

const handleNewChat = () => {
  emit('newChat')
}

const triggerFileInput = () => {
  if (props.disabled) return
  fileInputRef.value?.click()
}

const handleFileChange = (e: Event) => {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (file && file.type.startsWith('image/')) {
    selectedFile.value = file
    previewUrl.value = URL.createObjectURL(file)
  }
  input.value = ''
}

const removeImage = () => {
  if (previewUrl.value) {
    URL.revokeObjectURL(previewUrl.value)
  }
  selectedFile.value = undefined
  previewUrl.value = ''
}
</script>

<style lang="scss" scoped>
.input-wrapper {
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.98), rgba(255, 250, 253, 0.98));
  backdrop-filter: blur(12px);
  border-top: 1px solid rgba(252, 231, 243, 0.8);
  padding: 16px 0;
}

.new-chat-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 18px;
  background: linear-gradient(135deg, #fff5f8, #fff0f5);
  border: 1px solid #fce7f3;
  border-radius: 22px;
  margin-bottom: 14px;
  box-shadow: 0 2px 12px rgba(253, 165, 213, 0.15);
  cursor: pointer;
  transition: all 0.25s ease;

  &:hover {
    background: linear-gradient(135deg, #fda5d5, #ff8fcf);
    border-color: transparent;
    transform: translateY(-1px);
    box-shadow: 0 4px 16px rgba(253, 165, 213, 0.3);

    .btn-icon, .btn-text {
      color: #fff;
    }
  }

  &:active {
    transform: translateY(0);
  }

  .btn-icon {
    font-size: 14px;
    color: #fda5d5;
    transition: color 0.25s ease;
  }

  .btn-text {
    font-size: 13px;
    color: #d4608a;
    font-weight: 500;
    transition: color 0.25s ease;
  }
}

.input-row {
  display: flex;
  align-items: center;
  gap: 12px;
  background: linear-gradient(145deg, #ffffff, #fefcfd);
  border: 1px solid #fce7f3;
  border-radius: 28px;
  padding: 8px 12px;
  box-shadow:
    0 4px 20px rgba(253, 165, 213, 0.1),
    inset 0 1px 2px rgba(255, 255, 255, 0.8);
  transition: all 0.25s ease;

  &:focus-within {
    border-color: #fda5d5;
    box-shadow:
      0 4px 20px rgba(253, 165, 213, 0.2),
      0 0 0 3px rgba(253, 165, 213, 0.1),
      inset 0 1px 2px rgba(255, 255, 255, 0.8);
  }
}

.image-preview {
  position: relative;
  flex-shrink: 0;

  .preview-img {
    width: 52px;
    height: 52px;
    border-radius: 12px;
    object-fit: cover;
    border: 2px solid #fce7f3;
    box-shadow: 0 2px 8px rgba(253, 165, 213, 0.2);
  }

  .remove-btn {
    position: absolute;
    top: -8px;
    right: -8px;
    width: 22px;
    height: 22px;
    border-radius: 50%;
    background: linear-gradient(135deg, #ff6b6b, #ff8585);
    color: #fff;
    font-size: 14px;
    font-weight: bold;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    box-shadow: 0 2px 8px rgba(255, 107, 107, 0.4);
    transition: transform 0.2s ease;

    &:hover {
      transform: scale(1.1);
    }
  }
}

.text-input {
  flex: 1;
  min-height: 40px;
  max-height: 140px;
  padding: 8px 16px;
  font-size: 14px;
  line-height: 1.5;
  background: linear-gradient(135deg, #fffcfd, #fff5f8);
  border: 1px solid #fce7f3;
  border-radius: 20px;
  outline: none;
  resize: none;
  overflow-y: hidden;
  font-family: inherit;
  color: #4a3f4a;
  transition: all 0.25s ease;

  &::placeholder {
    color: #c9a0b8;
  }

  &:focus {
    background: #fff;
    border-color: #fda5d5;
    box-shadow: 0 0 0 3px rgba(253, 165, 213, 0.12);
  }

  &:disabled {
    background-color: #fafafa;
    color: #bbb;
  }
}

.hidden-input {
  display: none;
}

.action-btn {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: all 0.25s ease;
  border: none;
  cursor: pointer;

  &.image-btn {
    background: linear-gradient(135deg, #fff5f8, #fff0f5);
    border: 1px solid #fce7f3;

    &:hover:not(:disabled) {
      background: linear-gradient(135deg, #fce7f3, #f5d5e3);
      transform: scale(1.05);
    }

    &:disabled {
      opacity: 0.5;
      cursor: not-allowed;
    }
  }

  &.send-btn {
    background: linear-gradient(135deg, #f0e0e8, #e8d0dc);
    box-shadow: 0 2px 8px rgba(253, 165, 213, 0.15);

    &.ready {
      background: linear-gradient(135deg, #fda5d5, #ff8fcf);
      box-shadow: 0 4px 16px rgba(253, 165, 213, 0.4);

      &:hover {
        transform: scale(1.08);
        box-shadow: 0 6px 20px rgba(253, 165, 213, 0.5);
      }
    }

    &:active:not(:disabled) {
      transform: scale(0.95);
    }

    &:disabled {
      background: linear-gradient(135deg, #e8e8e8, #f0f0f0);
      box-shadow: none;
      cursor: not-allowed;
    }
  }

  .btn-icon-text {
    font-size: 18px;
  }
}
</style>