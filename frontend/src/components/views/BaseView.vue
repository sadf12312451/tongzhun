<template>
  <div class="view-container">
    <h1 class="view-title">{{ title }}</h1>
    <p class="view-description">{{ description }}</p>

    <!-- 内容区域 -->
    <div class="content-area">
      <slot>
        <div class="placeholder-card">
          <component :is="icon" class="w-16 h-16 text-gray-300 mx-auto mb-4" />
          <p class="text-gray-500">{{ placeholderText }}</p>
        </div>
      </slot>
    </div>
  </div>
</template>

<script setup>
import { Users } from 'lucide-vue-next'

defineProps({
  title: {
    type: String,
    default: '页面标题'
  },
  description: {
    type: String,
    default: '页面描述'
  },
  icon: {
    type: Object,
    default: () => Users
  },
  placeholderText: {
    type: String,
    default: '内容开发中...'
  }
})
</script>

<style scoped>
.view-container {
  @apply p-4 lg:p-6 max-w-7xl mx-auto;
}

.view-title {
  @apply text-2xl font-bold text-gray-900 mb-2;
}

.view-description {
  @apply text-gray-600 mb-6;
}

.content-area {
  @apply bg-white rounded-xl shadow-sm p-6;
}

.placeholder-card {
  @apply text-center py-12;
}
</style>