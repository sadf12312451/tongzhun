<template>
  <div class="ai-chat-container">
    <!-- 顶部标题栏 -->
    <div class="chat-header">
      <div class="header-content">
        <div class="ai-avatar">
          <Brain class="w-6 h-6 text-white" />
        </div>
        <div class="header-info">
          <h2 class="header-title">AI 智能助手</h2>
          <p class="header-desc">基于国家幼儿发展标准，为您提供专业解答</p>
        </div>
      </div>
      <div class="header-stats">
        <div class="stat-item">
          <span class="stat-value">97.4%</span>
          <span class="stat-label">准确率</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">5-30秒</span>
          <span class="stat-label">响应速度</span>
        </div>
      </div>
    </div>

    <!-- 快速问题建议 -->
    <div class="quick-questions" v-if="messages.length === 0">
      <h3 class="quick-title">您可以问我：</h3>
      <div class="questions-grid">
        <button
          v-for="question in quickQuestions"
          :key="question.id"
          @click="sendQuickQuestion(question.text)"
          class="question-card"
        >
          <component :is="question.icon" class="question-icon" />
          <span class="question-text">{{ question.text }}</span>
        </button>
      </div>
    </div>

    <!-- 对话区域 -->
    <div class="chat-messages" ref="messagesContainer">
      <div
        v-for="(message, index) in messages"
        :key="index"
        :class="['message', message.role]"
      >
        <div class="message-avatar">
          <User v-if="message.role === 'user'" class="w-5 h-5" />
          <Brain v-else class="w-5 h-5" />
        </div>
        <div class="message-content">
          <div class="message-header">
            <span class="message-name">
              {{ message.role === 'user' ? userName : 'AI助手' }}
            </span>
            <span class="message-time">{{ message.time }}</span>
          </div>
          <div class="message-text" :class="{ error: message.isError }" v-html="formatMessage(message.text)"></div>

          <!-- AI消息的额外功能 -->
          <div v-if="message.role === 'assistant'" class="message-actions">
            <button @click="copyMessage(message.text)" class="action-btn">
              <Copy class="w-4 h-4" />
              复制
            </button>
            <button @click="likeMessage(index)" class="action-btn" :class="{ liked: message.liked }">
              <ThumbsUp class="w-4 h-4" />
              有用
            </button>
            <button @click="regenerateMessage(index)" class="action-btn">
              <RefreshCw class="w-4 h-4" />
              重新生成
            </button>
          </div>

          <!-- 相关资源 -->
          <div v-if="message.resources" class="message-resources">
            <h4 class="resources-title">📚 相关资源</h4>
            <div class="resources-list">
              <a
                v-for="resource in message.resources"
                :key="resource.id"
                :href="resource.link"
                target="_blank"
                class="resource-item"
              >
                <FileText class="w-4 h-4" />
                {{ resource.title }}
              </a>
            </div>
          </div>
        </div>
      </div>

      <!-- 输入中提示 -->
      <div v-if="isTyping" class="message assistant typing">
        <div class="message-avatar">
          <Brain class="w-5 h-5" />
        </div>
        <div class="message-content">
          <div class="typing-indicator">
            <span></span>
            <span></span>
            <span></span>
          </div>
        </div>
      </div>
    </div>

    <!-- 输入区域 -->
    <div class="chat-input-area">
      <div class="input-container">
        <button @click="attachFile" class="attach-btn">
          <Paperclip class="w-5 h-5" />
        </button>
        <textarea
          v-model="inputText"
          @keydown.enter.prevent="handleEnter"
          placeholder="输入您的问题，例如：4岁儿童语言发展标准是什么？"
          class="chat-input"
          rows="1"
        ></textarea>
        <button
          @click="sendMessage"
          :disabled="!inputText.trim() || isLoading"
          class="send-btn"
        >
          <Send v-if="!isLoading" class="w-5 h-5" />
          <Loader v-else class="w-5 h-5 animate-spin" />
        </button>
      </div>
      <div class="input-tips">
        <span class="tip-item">
          <Zap class="w-3 h-3" />
          支持语音输入
        </span>
        <span class="tip-item">
          <Shield class="w-3 h-3" />
          数据安全加密
        </span>
        <span class="tip-item">
          <BookOpen class="w-3 h-3" />
          基于国家标准
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, computed } from 'vue'
import {
  Brain, User, Send, Paperclip, Copy, ThumbsUp, RefreshCw,
  FileText, Zap, Shield, BookOpen, Loader,
  Baby, Heart, MessageSquare, Puzzle, Palette, Users
} from 'lucide-vue-next'
import { chatAPI } from '@/api/chat'

const props = defineProps({
  userRole: {
    type: String,
    default: 'teacher'
  }
})

// 用户信息
const userName = computed(() => props.userRole === 'teacher' ? '王老师' : '李妈妈')

// 聊天状态
const messages = ref([])
const inputText = ref('')
const isTyping = ref(false)
const isLoading = ref(false)
const messagesContainer = ref(null)
const sessionId = ref(null)  // 会话ID

// 快速问题
const quickQuestions = ref([
  {
    id: 1,
    icon: Baby,
    text: '3-4岁幼儿语言发展标准是什么？'
  },
  {
    id: 2,
    icon: Heart,
    text: '如何培养孩子的社交能力？'
  },
  {
    id: 3,
    icon: MessageSquare,
    text: '孩子注意力不集中怎么办？'
  },
  {
    id: 4,
    icon: Puzzle,
    text: '如何设计符合年龄的游戏活动？'
  },
  {
    id: 5,
    icon: Palette,
    text: '艺术教育对幼儿发展的重要性'
  },
  {
    id: 6,
    icon: Users,
    text: '如何处理幼儿之间的冲突？'
  }
])

// 加载快速问题
const loadQuickQuestions = async () => {
  try {
    const response = await chatAPI.getQuickQuestions()
    if (response.data?.questions?.length > 0) {
      // 映射图标
      const iconMap = {
        'message': MessageSquare,
        'users': Users,
        'brain': Brain,
        'heart': Heart,
        'puzzle': Puzzle,
        'home': Baby,
        'alert': Heart
      }

      quickQuestions.value = response.data.questions.map(q => ({
        id: q.id,
        icon: iconMap[q.icon] || MessageSquare,
        text: q.text,
        category: q.category
      }))
    }
  } catch (error) {
    console.error('加载快速问题失败:', error)
    // 使用默认问题
  }
}

// 发送消息
const sendMessage = async () => {
  if (!inputText.value.trim()) return

  const userMessage = {
    role: 'user',
    text: inputText.value,
    time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  }

  messages.value.push(userMessage)
  const question = inputText.value
  inputText.value = ''

  // 滚动到底部
  await nextTick()
  scrollToBottom()

  // 显示输入中状态
  isTyping.value = true
  isLoading.value = true

  // 添加一个提示，让用户知道可能需要等待
  const startTime = Date.now()
  let waitingTipTimer = setTimeout(() => {
    if (isTyping.value) {
      console.log('⏳ AI正在思考中，请耐心等待...')
      // 可以在界面上显示额外的等待提示
    }
  }, 10000) // 10秒后显示等待提示

  try {
    // 调用真实API（现在超时时间是120秒）
    const response = await chatAPI.sendMessage(question, sessionId.value)

    // 清除等待提示定时器
    clearTimeout(waitingTipTimer)

    const responseTime = Date.now() - startTime
    console.log(`✅ AI响应成功，用时：${(responseTime / 1000).toFixed(1)}秒`)

    if (response.data?.status === 'success' || response.data?.status === 'partial') {
      const aiMessage = {
        role: 'assistant',
        text: response.data.message,
        time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
        resources: response.data.sources?.map((s, idx) => ({
          id: idx + 1,
          title: s.title,
          content: s.content,
          link: '#'
        })) || [],
        suggestions: response.data.suggestions || [],
        confidence: response.data.confidence || 0.5,
        responseTime: responseTime // 记录响应时间
      }

      messages.value.push(aiMessage)

      // 如果有建议的后续问题，可以更新快速问题区域
      if (aiMessage.suggestions?.length > 0) {
        // 可以在界面上显示建议的后续问题
        console.log('建议的后续问题:', aiMessage.suggestions)
      }
    } else {
      // 显示错误消息
      messages.value.push({
        role: 'assistant',
        text: '抱歉，我遇到了一些问题。请稍后再试。',
        time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
      })
    }
  } catch (error) {
    // 清除等待提示定时器
    clearTimeout(waitingTipTimer)

    console.error('发送消息失败:', error)

    // 根据错误类型显示不同的提示
    let errorMessage = '网络连接出现问题，请检查网络后重试。'

    if (error.message?.includes('超时')) {
      errorMessage = `AI响应超时了（超过120秒）。这可能是因为：
1. 您的问题比较复杂，需要更多时间分析
2. 服务器负载较高
3. 网络连接不稳定

请稍后重试，或尝试将问题分解为更简单的部分。`
    } else if (error.response?.status === 500) {
      errorMessage = 'AI服务暂时不可用，请稍后再试。'
    } else if (error.response?.status === 429) {
      errorMessage = '请求过于频繁，请稍后再试。'
    }

    // 显示友好的错误提示
    messages.value.push({
      role: 'assistant',
      text: errorMessage,
      time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
      isError: true
    })
  } finally {
    isTyping.value = false
    isLoading.value = false
    scrollToBottom()
  }
}

// 发送快速问题
const sendQuickQuestion = (question) => {
  inputText.value = question
  sendMessage()
}

// 处理回车键
const handleEnter = (e) => {
  if (!e.shiftKey) {
    sendMessage()
  }
}

// 格式化消息（支持markdown）
const formatMessage = (text) => {
  // 简单的markdown解析
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br>')
    .replace(/^\d\. /gm, '<br>• ')
}

// 复制消息
const copyMessage = (text) => {
  navigator.clipboard.writeText(text)
    .then(() => {
      // 可以显示一个toast提示
      console.log('已复制到剪贴板')
    })
    .catch(err => {
      console.error('复制失败:', err)
      alert('复制失败，请手动选择文本复制')
    })
}

// 点赞消息
const likeMessage = (index) => {
  messages.value[index].liked = !messages.value[index].liked
  // 可以将反馈发送到后端
  console.log('消息反馈:', messages.value[index].liked ? '有用' : '取消')
}

// 重新生成
const regenerateMessage = async (index) => {
  const lastUserMessage = messages.value
    .slice(0, index)
    .reverse()
    .find(m => m.role === 'user')

  if (lastUserMessage) {
    // 删除当前AI回复
    messages.value = messages.value.slice(0, index)
    // 重新发送消息
    inputText.value = lastUserMessage.text
    await sendMessage()
  }
}

// 附件
const attachFile = () => {
  alert('文件上传功能正在开发中，敬请期待...')
}

// 滚动到底部
const scrollToBottom = () => {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

// 加载聊天历史
const loadChatHistory = async () => {
  try {
    const response = await chatAPI.getHistory(sessionId.value)
    if (response.data?.messages?.length > 0) {
      messages.value = response.data.messages.map(msg => ({
        role: msg.role,
        text: msg.content,
        time: new Date(msg.timestamp).toLocaleTimeString('zh-CN', {
          hour: '2-digit',
          minute: '2-digit'
        })
      }))
    }
  } catch (error) {
    console.error('加载聊天历史失败:', error)
  }
}

// 清除会话
const clearChat = async () => {
  if (confirm('确定要清除所有聊天记录吗？')) {
    try {
      await chatAPI.clearSession(sessionId.value)
      messages.value = []
      // 重新显示欢迎消息
      showWelcomeMessage()
    } catch (error) {
      console.error('清除会话失败:', error)
    }
  }
}

// 显示欢迎消息
const showWelcomeMessage = () => {
  messages.value.push({
    role: 'assistant',
    text: `您好${userName.value}！我是您的AI教育助手，可以为您解答关于幼儿发展、教育方法、课程设计等方面的问题。

我基于国家《3-6岁儿童学习与发展指南》和最新的教育研究，结合先进的AI技术和RAG知识检索系统，为您提供专业、科学的建议。

请问有什么可以帮助您的吗？`,
    time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
    confidence: 1.0
  })
}

// 初始化
onMounted(() => {
  // 生成会话ID
  sessionId.value = `session_${Date.now()}`

  // 加载快速问题
  loadQuickQuestions()

  // 尝试加载聊天历史
  // loadChatHistory()  // 如果需要持久化，可以启用

  // 显示欢迎消息
  showWelcomeMessage()
})
</script>

<style scoped>
.ai-chat-container {
  @apply h-full flex flex-col bg-gray-50;
}

/* 顶部标题栏 */
.chat-header {
  @apply bg-gradient-to-r from-purple-600 to-pink-600 text-white;
  @apply px-6 py-4 shadow-lg;
}

.header-content {
  @apply flex items-center gap-4 mb-3;
}

.ai-avatar {
  @apply w-12 h-12 bg-white/20 backdrop-blur rounded-xl;
  @apply flex items-center justify-center;
}

.header-title {
  @apply text-xl font-bold;
}

.header-desc {
  @apply text-sm text-purple-100;
}

.header-stats {
  @apply flex gap-6;
}

.stat-item {
  @apply flex items-center gap-2;
}

.stat-value {
  @apply font-bold;
}

.stat-label {
  @apply text-xs text-purple-200;
}

/* 快速问题 */
.quick-questions {
  @apply p-6;
}

.quick-title {
  @apply text-lg font-semibold text-gray-800 mb-4;
}

.questions-grid {
  @apply grid grid-cols-2 lg:grid-cols-3 gap-3;
}

.question-card {
  @apply bg-white p-4 rounded-xl border border-gray-200;
  @apply hover:border-purple-300 hover:shadow-md transition-all;
  @apply text-left flex items-start gap-3;
}

.question-icon {
  @apply w-5 h-5 text-purple-600 flex-shrink-0 mt-0.5;
}

.question-text {
  @apply text-sm text-gray-700 leading-relaxed;
}

/* 对话区域 */
.chat-messages {
  @apply flex-1 overflow-y-auto p-6 space-y-4;
}

.message {
  @apply flex gap-3;
}

.message.user {
  @apply flex-row-reverse;
}

.message-avatar {
  @apply w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0;
}

.message.user .message-avatar {
  @apply bg-purple-100 text-purple-600;
}

.message.assistant .message-avatar {
  @apply bg-gradient-to-br from-purple-500 to-pink-500 text-white;
}

.message-content {
  @apply max-w-2xl;
}

.message-header {
  @apply flex items-center gap-2 mb-1;
}

.message-name {
  @apply font-medium text-gray-900 text-sm;
}

.message-time {
  @apply text-xs text-gray-500;
}

.message-text {
  @apply bg-white p-4 rounded-xl shadow-sm;
  @apply text-gray-700 leading-relaxed;
}

.message.user .message-text {
  @apply bg-purple-50;
}

.message-text strong {
  @apply font-semibold text-gray-900;
}

/* 错误消息样式 */
.message.assistant .message-text.error {
  @apply bg-red-50 border border-red-200 text-red-700;
}

/* 消息操作 */
.message-actions {
  @apply flex gap-2 mt-2;
}

.action-btn {
  @apply px-3 py-1 text-xs text-gray-500 hover:text-gray-700;
  @apply hover:bg-gray-100 rounded-lg transition-colors;
  @apply flex items-center gap-1;
}

.action-btn.liked {
  @apply text-purple-600 bg-purple-50;
}

/* 相关资源 */
.message-resources {
  @apply mt-3 p-3 bg-gray-50 rounded-lg;
}

.resources-title {
  @apply text-sm font-medium text-gray-700 mb-2;
}

.resources-list {
  @apply space-y-1;
}

.resource-item {
  @apply flex items-center gap-2 text-sm text-purple-600;
  @apply hover:text-purple-700 transition-colors;
}

/* 输入中提示 */
.typing-indicator {
  @apply flex gap-1 p-4;
}

.typing-indicator span {
  @apply w-2 h-2 bg-gray-400 rounded-full;
  @apply animate-pulse;
}

.typing-indicator span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-indicator span:nth-child(3) {
  animation-delay: 0.4s;
}

/* 输入区域 */
.chat-input-area {
  @apply bg-white border-t p-4;
}

.input-container {
  @apply flex items-end gap-3 mb-2;
}

.attach-btn {
  @apply p-2 text-gray-500 hover:text-gray-700;
  @apply hover:bg-gray-100 rounded-lg transition-colors;
}

.chat-input {
  @apply flex-1 p-3 border rounded-xl resize-none;
  @apply focus:outline-none focus:ring-2 focus:ring-purple-500;
  @apply min-h-[48px] max-h-32;
}

.send-btn {
  @apply p-3 bg-purple-600 text-white rounded-xl;
  @apply hover:bg-purple-700 disabled:bg-gray-300 disabled:cursor-not-allowed;
  @apply transition-colors;
}

.input-tips {
  @apply flex gap-4 text-xs text-gray-500;
}

.tip-item {
  @apply flex items-center gap-1;
}

/* 响应式 */
@media (max-width: 640px) {
  .questions-grid {
    @apply grid-cols-1;
  }

  .message-content {
    @apply max-w-full;
  }

  .header-stats {
    @apply hidden;
  }
}
</style>