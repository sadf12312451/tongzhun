<template>
  <Transition name="preview">
    <div v-if="visible" class="image-preview-overlay" @click.self="close">
      <!-- 顶部工具栏 -->
      <div class="preview-toolbar">
        <div class="toolbar-left">
          <span class="image-counter">{{ currentIndex + 1 }} / {{ images.length }}</span>
        </div>
        <div class="toolbar-right">
          <button @click="zoomOut" class="tool-btn" :disabled="scale <= 0.5">
            <Minus class="w-5 h-5" />
          </button>
          <span class="zoom-level">{{ Math.round(scale * 100) }}%</span>
          <button @click="zoomIn" class="tool-btn" :disabled="scale >= 3">
            <Plus class="w-5 h-5" />
          </button>
          <button @click="resetZoom" class="tool-btn">
            <Maximize2 class="w-5 h-5" />
          </button>
          <button @click="downloadImage" class="tool-btn">
            <Download class="w-5 h-5" />
          </button>
          <button @click="close" class="tool-btn">
            <X class="w-6 h-6" />
          </button>
        </div>
      </div>

      <!-- 图片容器 -->
      <div class="preview-container" @wheel="handleWheel">
        <div
          class="image-wrapper"
          :style="{
            transform: `translate(${translateX}px, ${translateY}px) scale(${scale})`,
            transition: isDragging ? 'none' : 'transform 0.3s ease'
          }"
          @mousedown="startDrag"
          @mousemove="onDrag"
          @mouseup="endDrag"
          @mouseleave="endDrag"
          @touchstart="handleTouchStart"
          @touchmove="handleTouchMove"
          @touchend="handleTouchEnd"
        >
          <img
            :src="currentImage"
            :alt="`预览图片 ${currentIndex + 1}`"
            class="preview-image"
            @dragstart.prevent
          />
        </div>

        <!-- 左右切换按钮 -->
        <button
          v-if="images.length > 1 && currentIndex > 0"
          @click="prevImage"
          class="nav-btn nav-prev"
        >
          <ChevronLeft class="w-8 h-8" />
        </button>
        <button
          v-if="images.length > 1 && currentIndex < images.length - 1"
          @click="nextImage"
          class="nav-btn nav-next"
        >
          <ChevronRight class="w-8 h-8" />
        </button>
      </div>

      <!-- 缩略图列表 -->
      <div v-if="images.length > 1" class="thumbnail-list">
        <div
          v-for="(image, index) in images"
          :key="index"
          @click="currentIndex = index"
          :class="['thumbnail-item', { active: currentIndex === index }]"
        >
          <img :src="image" :alt="`缩略图 ${index + 1}`" />
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import {
  X, Plus, Minus, Maximize2, Download,
  ChevronLeft, ChevronRight
} from 'lucide-vue-next'

const props = defineProps({
  visible: {
    type: Boolean,
    default: false
  },
  images: {
    type: Array,
    default: () => []
  },
  initialIndex: {
    type: Number,
    default: 0
  }
})

const emit = defineEmits(['close', 'change'])

// 状态
const currentIndex = ref(0)
const scale = ref(1)
const translateX = ref(0)
const translateY = ref(0)
const isDragging = ref(false)
const startX = ref(0)
const startY = ref(0)
const lastX = ref(0)
const lastY = ref(0)

// 触摸相关
const touchStartDistance = ref(0)
const touchStartScale = ref(1)

// 计算属性
const currentImage = computed(() => {
  return props.images[currentIndex.value] || ''
})

// 监听属性变化
watch(() => props.visible, (newVal) => {
  if (newVal) {
    currentIndex.value = props.initialIndex
    resetZoom()
    document.body.style.overflow = 'hidden'
  } else {
    document.body.style.overflow = ''
  }
})

watch(() => props.initialIndex, (newVal) => {
  currentIndex.value = newVal
})

// 方法
const close = () => {
  emit('close')
}

const zoomIn = () => {
  if (scale.value < 3) {
    scale.value = Math.min(scale.value + 0.25, 3)
  }
}

const zoomOut = () => {
  if (scale.value > 0.5) {
    scale.value = Math.max(scale.value - 0.25, 0.5)
  }
}

const resetZoom = () => {
  scale.value = 1
  translateX.value = 0
  translateY.value = 0
}

const prevImage = () => {
  if (currentIndex.value > 0) {
    currentIndex.value--
    resetZoom()
    emit('change', currentIndex.value)
  }
}

const nextImage = () => {
  if (currentIndex.value < props.images.length - 1) {
    currentIndex.value++
    resetZoom()
    emit('change', currentIndex.value)
  }
}

// 鼠标滚轮缩放
const handleWheel = (e) => {
  e.preventDefault()
  const delta = e.deltaY > 0 ? -0.1 : 0.1
  const newScale = Math.max(0.5, Math.min(3, scale.value + delta))
  scale.value = newScale
}

// 拖动功能
const startDrag = (e) => {
  if (scale.value <= 1) return
  isDragging.value = true
  startX.value = e.clientX - translateX.value
  startY.value = e.clientY - translateY.value
  e.preventDefault()
}

const onDrag = (e) => {
  if (!isDragging.value) return
  translateX.value = e.clientX - startX.value
  translateY.value = e.clientY - startY.value
}

const endDrag = () => {
  isDragging.value = false
}

// 触摸手势支持
const handleTouchStart = (e) => {
  if (e.touches.length === 2) {
    // 双指缩放
    const touch1 = e.touches[0]
    const touch2 = e.touches[1]
    touchStartDistance.value = Math.hypot(
      touch2.clientX - touch1.clientX,
      touch2.clientY - touch1.clientY
    )
    touchStartScale.value = scale.value
  } else if (e.touches.length === 1 && scale.value > 1) {
    // 单指拖动
    isDragging.value = true
    startX.value = e.touches[0].clientX - translateX.value
    startY.value = e.touches[0].clientY - translateY.value
  }
}

const handleTouchMove = (e) => {
  if (e.touches.length === 2) {
    // 双指缩放
    const touch1 = e.touches[0]
    const touch2 = e.touches[1]
    const currentDistance = Math.hypot(
      touch2.clientX - touch1.clientX,
      touch2.clientY - touch1.clientY
    )
    const scaleChange = currentDistance / touchStartDistance.value
    scale.value = Math.max(0.5, Math.min(3, touchStartScale.value * scaleChange))
  } else if (e.touches.length === 1 && isDragging.value) {
    // 单指拖动
    translateX.value = e.touches[0].clientX - startX.value
    translateY.value = e.touches[0].clientY - startY.value
  }
}

const handleTouchEnd = () => {
  isDragging.value = false
}

// 下载图片
const downloadImage = () => {
  const link = document.createElement('a')
  link.href = currentImage.value
  link.download = `image_${currentIndex.value + 1}.jpg`
  link.click()
}

// 键盘事件
const handleKeydown = (e) => {
  if (!props.visible) return

  switch (e.key) {
    case 'Escape':
      close()
      break
    case 'ArrowLeft':
      prevImage()
      break
    case 'ArrowRight':
      nextImage()
      break
    case '+':
    case '=':
      zoomIn()
      break
    case '-':
    case '_':
      zoomOut()
      break
    case '0':
      resetZoom()
      break
  }
}

// 生命周期
onMounted(() => {
  window.addEventListener('keydown', handleKeydown)
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown)
  document.body.style.overflow = ''
})
</script>

<style scoped>
.image-preview-overlay {
  @apply fixed inset-0 bg-black/95 z-50;
  @apply flex flex-col;
}

/* 顶部工具栏 */
.preview-toolbar {
  @apply flex items-center justify-between;
  @apply px-4 py-3 bg-black/50;
  @apply backdrop-blur-sm;
}

.toolbar-left {
  @apply flex items-center gap-4;
}

.image-counter {
  @apply text-white text-sm font-medium;
}

.toolbar-right {
  @apply flex items-center gap-2;
}

.tool-btn {
  @apply p-2 text-white hover:bg-white/20 rounded-lg;
  @apply transition-colors disabled:opacity-50 disabled:cursor-not-allowed;
}

.zoom-level {
  @apply text-white text-sm px-2 min-w-[60px] text-center;
}

/* 图片容器 */
.preview-container {
  @apply flex-1 relative overflow-hidden;
  @apply flex items-center justify-center;
}

.image-wrapper {
  @apply relative cursor-move;
  transform-origin: center center;
}

.preview-image {
  @apply max-w-[90vw] max-h-[75vh] object-contain;
  @apply select-none pointer-events-none;
}

/* 导航按钮 */
.nav-btn {
  @apply absolute top-1/2 -translate-y-1/2;
  @apply p-3 bg-black/50 text-white rounded-full;
  @apply hover:bg-black/70 transition-colors;
  @apply backdrop-blur-sm;
}

.nav-prev {
  @apply left-4;
}

.nav-next {
  @apply right-4;
}

/* 缩略图列表 */
.thumbnail-list {
  @apply flex gap-2 p-4 bg-black/50;
  @apply overflow-x-auto justify-center;
  @apply backdrop-blur-sm;
}

.thumbnail-item {
  @apply w-16 h-16 rounded-lg overflow-hidden cursor-pointer;
  @apply border-2 border-transparent transition-all;
  @apply hover:border-white/50 flex-shrink-0;
}

.thumbnail-item.active {
  @apply border-white;
}

.thumbnail-item img {
  @apply w-full h-full object-cover;
}

/* 过渡动画 */
.preview-enter-active,
.preview-leave-active {
  transition: opacity 0.3s ease;
}

.preview-enter-from,
.preview-leave-to {
  opacity: 0;
}

.preview-enter-active .preview-container,
.preview-leave-active .preview-container {
  transition: transform 0.3s ease;
}

.preview-enter-from .preview-container {
  transform: scale(0.9);
}

.preview-leave-to .preview-container {
  transform: scale(0.9);
}

/* 移动端优化 */
@media (max-width: 640px) {
  .preview-toolbar {
    @apply px-2 py-2;
  }

  .tool-btn {
    @apply p-1.5;
  }

  .nav-btn {
    @apply p-2;
  }

  .thumbnail-list {
    @apply p-2 gap-1;
  }

  .thumbnail-item {
    @apply w-12 h-12;
  }

  .preview-image {
    @apply max-w-[100vw] max-h-[80vh];
  }
}

/* 手势提示 */
.image-wrapper[data-scale="1"] {
  cursor: default;
}

.image-wrapper[data-scale]:not([data-scale="1"]) {
  cursor: move;
}

/* 隐藏滚动条 */
.thumbnail-list::-webkit-scrollbar {
  height: 4px;
}

.thumbnail-list::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
}

.thumbnail-list::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.3);
  border-radius: 2px;
}
</style>