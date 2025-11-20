<template>
  <div class="quick-action-bar" :class="{ visible: visible }">
    <!-- 背景遮罩 -->
    <div v-if="visible" class="action-overlay" @click="close"></div>

    <!-- 操作栏面板 -->
    <Transition name="slide-up">
      <div v-if="visible" class="action-panel">
        <!-- 标题栏 -->
        <div class="action-header">
          <div class="action-title">
            <div class="child-info">
              <span class="child-avatar">{{ child?.name?.slice(0, 1) }}</span>
              <div>
                <h3 class="child-name">{{ child?.name }}</h3>
                <p class="child-meta">{{ child?.age }} · {{ child?.className || '未分班' }}</p>
              </div>
            </div>
          </div>
          <button @click="close" class="close-btn">
            <X class="w-5 h-5" />
          </button>
        </div>

        <!-- 主要操作按钮 -->
        <div class="primary-actions">
          <button @click="handleAction('assess')" class="primary-btn assess-btn">
            <ClipboardCheck class="w-5 h-5" />
            <span>快速评估</span>
          </button>
          <button @click="handleAction('report')" class="primary-btn report-btn">
            <FileText class="w-5 h-5" />
            <span>生成报告</span>
          </button>
          <button @click="handleAction('view')" class="primary-btn view-btn">
            <Eye class="w-5 h-5" />
            <span>查看详情</span>
          </button>
        </div>

        <!-- 分割线 -->
        <div class="action-divider"></div>

        <!-- 次要操作列表 -->
        <div class="secondary-actions">
          <button @click="handleAction('edit')" class="secondary-btn">
            <Edit3 class="w-4 h-4" />
            <span>编辑档案</span>
            <ChevronRight class="w-4 h-4 ml-auto text-gray-400" />
          </button>
          <button @click="handleAction('history')" class="secondary-btn">
            <History class="w-4 h-4" />
            <span>历史评估</span>
            <ChevronRight class="w-4 h-4 ml-auto text-gray-400" />
          </button>
          <button @click="handleAction('export')" class="secondary-btn">
            <Download class="w-4 h-4" />
            <span>导出数据</span>
            <ChevronRight class="w-4 h-4 ml-auto text-gray-400" />
          </button>

          <!-- 删除操作（所有用户可见，但后端会验证权限） -->
          <div class="action-divider"></div>
          <button @click="handleAction('soft-delete')" class="secondary-btn warning-btn">
            <LogOut class="w-4 h-4" />
            <span>标记离园</span>
            <ChevronRight class="w-4 h-4 ml-auto text-gray-400" />
          </button>
          <button @click="handleAction('delete')" class="secondary-btn danger-btn">
            <Trash2 class="w-4 h-4" />
            <span>永久删除</span>
            <ChevronRight class="w-4 h-4 ml-auto text-gray-400" />
          </button>
        </div>

        <!-- 取消按钮 -->
        <div class="action-footer">
          <button @click="close" class="cancel-btn">取消</button>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import {
  X, ClipboardCheck, FileText, Eye, Edit3, History,
  Download, LogOut, Trash2, ChevronRight
} from 'lucide-vue-next'

// Props
const props = defineProps({
  visible: {
    type: Boolean,
    required: true
  },
  child: {
    type: Object,
    required: true
  }
})

// Emits
const emit = defineEmits(['close', 'action'])

// 不再需要检查用户角色
// const userRole = computed(() => {
//   return localStorage.getItem('userRole') || 'teacher'
// })

// Methods
const close = () => {
  emit('close')
}

const handleAction = (action) => {
  emit('action', action)
  close()
}
</script>

<style scoped>
/* 主容器 */
.quick-action-bar {
  position: fixed;
  inset: 0;
  z-index: 9999;
  pointer-events: none;
}

.quick-action-bar.visible {
  pointer-events: auto;
}

/* 背景遮罩 */
.action-overlay {
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  backdrop-filter: blur(2px);
}

/* 操作面板 */
.action-panel {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: white;
  border-radius: 24px 24px 0 0;
  box-shadow: 0 -4px 24px rgba(0, 0, 0, 0.15);
  max-height: 85vh;
  overflow-y: auto;
}

/* 标题栏 */
.action-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px;
  border-bottom: 1px solid #f3f4f6;
}

.child-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.child-avatar {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 18px;
}

.child-name {
  font-size: 18px;
  font-weight: 600;
  color: #111827;
  margin: 0;
}

.child-meta {
  font-size: 14px;
  color: #6b7280;
  margin: 2px 0 0;
}

.close-btn {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #f3f4f6;
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #6b7280;
  cursor: pointer;
  transition: all 0.2s;
}

.close-btn:hover {
  background: #e5e7eb;
}

/* 主要操作按钮 */
.primary-actions {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  padding: 20px;
}

.primary-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 16px;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  background: white;
  color: #111827;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.primary-btn:hover {
  background: #f9fafb;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.assess-btn:hover {
  border-color: #60a5fa;
  color: #2563eb;
}

.report-btn:hover {
  border-color: #a78bfa;
  color: #7c3aed;
}

.view-btn:hover {
  border-color: #34d399;
  color: #059669;
}

/* 分割线 */
.action-divider {
  height: 8px;
  background: #f9fafb;
  margin: 0;
}

/* 次要操作列表 */
.secondary-actions {
  padding: 8px 0;
}

.secondary-btn {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  background: white;
  border: none;
  color: #374151;
  font-size: 15px;
  cursor: pointer;
  transition: background 0.2s;
}

.secondary-btn:hover {
  background: #f9fafb;
}

.warning-btn {
  color: #ea580c;
}

.danger-btn {
  color: #dc2626;
}

/* 底部按钮 */
.action-footer {
  padding: 12px 20px 20px;
  background: white;
}

.cancel-btn {
  width: 100%;
  padding: 14px;
  background: #f3f4f6;
  color: #374151;
  border: none;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
}

.cancel-btn:hover {
  background: #e5e7eb;
}

/* 动画 */
.slide-up-enter-active,
.slide-up-leave-active {
  transition: transform 0.3s ease, opacity 0.3s ease;
}

.slide-up-enter-from {
  transform: translateY(100%);
  opacity: 0;
}

.slide-up-leave-to {
  transform: translateY(100%);
  opacity: 0;
}

/* 平板和桌面适配 */
@media (min-width: 768px) {
  .action-panel {
    left: 50%;
    transform: translateX(-50%);
    max-width: 500px;
    border-radius: 24px;
    margin-bottom: 20px;
  }

  .slide-up-enter-from,
  .slide-up-leave-to {
    transform: translateX(-50%) translateY(100%);
  }
}
</style>