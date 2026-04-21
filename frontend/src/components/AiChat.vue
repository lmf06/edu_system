<template>
  <div class="chat-container">
    <div class="chat-messages" ref="messagesRef">
      <div v-if="!messages.length" class="chat-empty">
        <el-icon size="48" color="#c0c4cc"><ChatLineRound /></el-icon>
        <p>你好！我是AI教学助手，有任何学习问题都可以问我 😊</p>
      </div>
      <div
        v-for="(msg, idx) in messages"
        :key="idx"
        class="message-item"
        :class="msg.role"
      >
        <el-avatar v-if="msg.role === 'assistant'" class="avatar" :size="32">
          <el-icon><Robot /></el-icon>
        </el-avatar>
        <div class="bubble">{{ msg.content }}</div>
        <el-avatar v-if="msg.role === 'user'" class="avatar" :size="32">我</el-avatar>
      </div>
      <div v-if="loading" class="message-item assistant">
        <el-avatar class="avatar" :size="32"><el-icon><Robot /></el-icon></el-avatar>
        <div class="bubble loading-bubble">
          <span class="dot"></span><span class="dot"></span><span class="dot"></span>
        </div>
      </div>
    </div>

    <div class="chat-input-area">
      <el-input
        v-model="inputText"
        type="textarea"
        :rows="2"
        placeholder="输入你的问题... (Ctrl+Enter 发送)"
        @keydown.ctrl.enter="sendMessage"
        resize="none"
      />
      <el-button
        type="primary"
        :loading="loading"
        :disabled="!inputText.trim()"
        @click="sendMessage"
        class="send-btn"
      >
        发送
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { ChatLineRound } from '@element-plus/icons-vue'
import { aiApi } from '@/api/ai'

const messages   = ref([])
const inputText  = ref('')
const loading    = ref(false)
const messagesRef = ref()

async function sendMessage() {
  const text = inputText.value.trim()
  if (!text || loading.value) return

  messages.value.push({ role: 'user', content: text })
  inputText.value = ''
  loading.value = true
  await scrollToBottom()

  try {
    // 构造多轮对话格式
    const apiMessages = messages.value.map(m => ({
      role:    m.role,
      content: m.content,
    }))
    const res = await aiApi.chat({ messages: apiMessages })
    messages.value.push({ role: 'assistant', content: res.data.answer })
  } catch {
    messages.value.push({ role: 'assistant', content: '抱歉，服务暂时不可用，请稍后再试。' })
  } finally {
    loading.value = false
    await scrollToBottom()
  }
}

async function scrollToBottom() {
  await nextTick()
  if (messagesRef.value) {
    messagesRef.value.scrollTop = messagesRef.value.scrollHeight
  }
}
</script>

<style scoped>
.chat-container { display: flex; flex-direction: column; height: 100%; }
.chat-messages  { flex: 1; overflow-y: auto; padding: 12px; }
.chat-empty { text-align: center; color: #c0c4cc; padding: 40px 20px; }
.chat-empty p { margin-top: 12px; font-size: 13px; }
.message-item { display: flex; align-items: flex-start; gap: 10px; margin-bottom: 16px; }
.message-item.user { flex-direction: row-reverse; }
.avatar { flex-shrink: 0; }
.bubble {
  max-width: 75%;
  padding: 10px 14px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.6;
  background: #f0f2f5;
  color: #303133;
  white-space: pre-wrap;
}
.user .bubble { background: #409eff; color: white; border-radius: 12px 2px 12px 12px; }
.assistant .bubble { border-radius: 2px 12px 12px 12px; }
.loading-bubble { display: flex; align-items: center; gap: 5px; padding: 14px; }
.dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: #909399;
  animation: bounce 1.2s infinite;
}
.dot:nth-child(2) { animation-delay: 0.2s; }
.dot:nth-child(3) { animation-delay: 0.4s; }
@keyframes bounce { 0%,80%,100%{transform:translateY(0)} 40%{transform:translateY(-8px)} }
.chat-input-area { padding: 12px; border-top: 1px solid #f0f0f0; display: flex; gap: 8px; }
.chat-input-area .el-textarea { flex: 1; }
.send-btn { height: 56px; }
</style>