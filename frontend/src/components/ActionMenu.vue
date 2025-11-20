<template>
  <div class="action-menu" v-click-outside="closeMenu">
    <!-- 触发按钮 -->
    <button
      @click.stop="toggleMenu"
      class="menu-trigger"
      :class="{ active: visible }"
    >
      <slot name="trigger">
        <MoreVertical class="w-4 h-4" />
      </slot>
    </button>

    <!-- 下拉菜单 -->
    <Transition name="menu">
      <div v-if="visible" class="menu-dropdown" :class="[position]">
        <div class="menu-content">
          <div
            v-for="(item, index) in menuItems"
            :key="index"
            @click="handleAction(item)"
            :class="[
              'menu-item',
              {
                'menu-divider': item.divider,
                'menu-danger': item.danger,
                'menu-disabled': item.disabled
              }
            ]"
          >
            <template v-if="!item.divider">
              <component :is="item.icon" v-if="item.icon" class="menu-icon" />
              <span class="menu-label">{{ item.label }}</span>
              <span v-if="item.badge" class="menu-badge">{{ item.badge }}</span>
            </template>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { MoreVertical } from 'lucide-vue-next'

// Props
const props = defineProps({
  menuItems: {
    type: Array,
    required: true
    // 格式: [
    //   { icon: EditIcon, label: '编辑', action: 'edit' },
    //   { divider: true },
    //   { icon: TrashIcon, label: '删除', action: 'delete', danger: true }
    // ]
  },
  position: {
    type: String,
    default: 'bottom-right', // top-left, top-right, bottom-left, bottom-right
    validator: (value) => ['top-left', 'top-right', 'bottom-left', 'bottom-right'].includes(value)
  }
})

// Emits
const emit = defineEmits(['action'])

// State
const visible = ref(false)

// Methods
const toggleMenu = () => {
  visible.value = !visible.value
}

const closeMenu = () => {
  visible.value = false
}

const handleAction = (item) => {
  if (item.divider || item.disabled) return

  emit('action', item.action)
  closeMenu()
}

// Click outside directive implementation
const vClickOutside = {
  mounted(el, binding) {
    el.clickOutsideEvent = function(event) {
      if (!(el === event.target || el.contains(event.target))) {
        binding.value()
      }
    }
    document.addEventListener('click', el.clickOutsideEvent)
  },
  unmounted(el) {
    document.removeEventListener('click', el.clickOutsideEvent)
  }
}

// Keyboard handling
const handleKeyDown = (e) => {
  if (visible.value && e.key === 'Escape') {
    closeMenu()
  }
}

onMounted(() => {
  document.addEventListener('keydown', handleKeyDown)
})

onUnmounted(() => {
  document.removeEventListener('keydown', handleKeyDown)
})
</script>

<style scoped>
.action-menu {
  @apply relative inline-block;
}

/* 触发按钮 */
.menu-trigger {
  @apply p-1.5 sm:p-2 rounded-lg text-gray-600;
  @apply hover:bg-gray-100 active:scale-95 transition-all;
}

.menu-trigger.active {
  @apply bg-gray-100;
}

/* 菜单过渡动画 */
.menu-enter-active, .menu-leave-active {
  transition: all 0.2s ease;
}

.menu-enter-from, .menu-leave-to {
  opacity: 0;
  transform: scale(0.95);
}

/* 下拉菜单 */
.menu-dropdown {
  @apply absolute z-50 mt-1;
  @apply min-w-[180px] sm:min-w-[200px];
}

.menu-dropdown.bottom-right {
  @apply right-0 top-full;
  transform-origin: top right;
}

.menu-dropdown.bottom-left {
  @apply left-0 top-full;
  transform-origin: top left;
}

.menu-dropdown.top-right {
  @apply right-0 bottom-full mb-1;
  transform-origin: bottom right;
}

.menu-dropdown.top-left {
  @apply left-0 bottom-full mb-1;
  transform-origin: bottom left;
}

/* 菜单内容 */
.menu-content {
  @apply bg-white rounded-lg shadow-lg border border-gray-100;
  @apply py-1 overflow-hidden;
}

/* 菜单项 */
.menu-item {
  @apply px-3 sm:px-4 py-2 sm:py-2.5;
  @apply flex items-center space-x-2 sm:space-x-3;
  @apply text-sm text-gray-700 cursor-pointer;
  @apply hover:bg-gray-50 transition-colors;
}

.menu-item.menu-divider {
  @apply border-t border-gray-100 my-1 py-0 hover:bg-transparent cursor-default;
  @apply min-h-0 h-0;
}

.menu-item.menu-danger {
  @apply text-red-600;
}

.menu-item.menu-danger:hover {
  @apply bg-red-50;
}

.menu-item.menu-disabled {
  @apply text-gray-400 cursor-not-allowed;
  @apply hover:bg-transparent;
}

/* 图标 */
.menu-icon {
  @apply w-4 h-4 flex-shrink-0;
}

/* 标签 */
.menu-label {
  @apply flex-1;
}

/* 徽章 */
.menu-badge {
  @apply px-1.5 py-0.5 bg-red-100 text-red-600;
  @apply text-xs rounded-full font-medium;
}

/* 响应式优化 */
@media (max-width: 640px) {
  .menu-dropdown {
    @apply fixed right-4 left-4 top-auto;
    @apply max-w-[calc(100vw-2rem)];
  }

  .menu-dropdown.bottom-right,
  .menu-dropdown.bottom-left {
    @apply bottom-20;
  }
}
</style>