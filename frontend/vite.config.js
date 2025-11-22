import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue({
      // 添加HMR配置，防止自动刷新
      template: {
        compilerOptions: {
          isCustomElement: (tag) => false
        }
      }
    })
  ],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    port: 5173,
    host: true,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
      },
    },
    hmr: {
      overlay: false,  // 禁用错误覆盖层，防止触发刷新
      // 增加WebSocket连接超时，防止频繁断开
      timeout: 120000,  // 增加到 2 分钟
      // 增加WebSocket重连配置
      clientPort: 5173,
      protocol: 'wss',  // 使用安全的 WebSocket 协议（CloudStudio 需要）
    },
    watch: {
      // 使用轮询模式，解决网络驱动器的文件监听问题
      usePolling: true,
      interval: 3000,  // 增加轮询间隔到 3 秒，减少文件系统压力
      // 忽略更多文件，减少不必要的监听
      ignored: [
        '**/node_modules/**',
        '**/.git/**',
        '**/dist/**',
        '**/.vite/**',
        '**/.idea/**',
        '**/.vscode/**',
        '**/coverage/**',
        '**/*.log',
        '**/temp/**',
        '**/tmp/**'
      ]
    },
    // 禁用文件系统严格模式，提高容错性
    fs: {
      strict: false,
      allow: ['..']
    }
  },
  // 优化依赖预构建
  optimizeDeps: {
    exclude: [],
    include: ['vue', 'vue-router']
  },
  // 禁用完整刷新
  clearScreen: false
})