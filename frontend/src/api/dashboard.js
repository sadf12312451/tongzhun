import request from '@/utils/request'

// 获取首页仪表盘数据
export function getDashboardOverview() {
  return request({
    url: '/api/v1/dashboard/overview',
    method: 'get'
  })
}

// 获取快速统计数据
export function getQuickStats() {
  return request({
    url: '/api/v1/dashboard/quick-stats',
    method: 'get'
  })
}

// 获取通知
export function getNotifications(limit = 5) {
  return request({
    url: '/api/v1/dashboard/notifications',
    method: 'get',
    params: { limit }
  })
}

// 获取日历事件
export function getCalendarEvents() {
  return request({
    url: '/api/v1/dashboard/calendar-events',
    method: 'get'
  })
}