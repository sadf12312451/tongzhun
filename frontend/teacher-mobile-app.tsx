import React, { useState } from 'react';
import { Home, Users, FileText, User, Plus, Search, Bell, TrendingUp, Clock, Calendar, Brain, Sparkles, CheckCircle, AlertCircle, ArrowRight, Camera, Mic } from 'lucide-react';

export default function TeacherMobileApp() {
  const [activeTab, setActiveTab] = useState('home');
  const [todayTasks] = useState([
    { id: 1, child: '小明', task: '完成健康评估', time: '今天 14:00', status: 'pending' },
    { id: 2, child: '小红', task: '记录观察日志', time: '今天 15:30', status: 'pending' },
    { id: 3, child: '小刚', task: '家长沟通反馈', time: '今天 16:00', status: 'completed' }
  ]);

  const [recentChildren] = useState([
    { id: 1, name: '小明', avatar: '明', status: 'attention', lastUpdate: '2小时前' },
    { id: 2, name: '小红', avatar: '红', status: 'excellent', lastUpdate: '1天前' },
    { id: 3, name: '小刚', avatar: '刚', status: 'normal', lastUpdate: '3天前' },
    { id: 4, name: '小丽', avatar: '丽', status: 'excellent', lastUpdate: '5天前' }
  ]);

  const [quickActions] = useState([
    { id: 1, icon: Camera, label: '拍照记录', color: 'from-blue-400 to-blue-600' },
    { id: 2, icon: Mic, label: '语音评估', color: 'from-purple-400 to-purple-600' },
    { id: 3, icon: FileText, label: '快速评分', color: 'from-green-400 to-green-600' },
    { id: 4, icon: Brain, label: 'AI分析', color: 'from-orange-400 to-orange-600' }
  ]);

  const getStatusColor = (status) => {
    switch(status) {
      case 'excellent': return 'bg-green-100 text-green-600';
      case 'normal': return 'bg-blue-100 text-blue-600';
      case 'attention': return 'bg-orange-100 text-orange-600';
      default: return 'bg-gray-100 text-gray-600';
    }
  };

  const getStatusDot = (status) => {
    switch(status) {
      case 'excellent': return 'bg-green-500';
      case 'normal': return 'bg-blue-500';
      case 'attention': return 'bg-orange-500';
      default: return 'bg-gray-500';
    }
  };

  // 首页内容
  const renderHome = () => (
    <div className="pb-20">
      {/* 顶部个人信息 */}
      <div className="bg-gradient-to-br from-purple-500 to-pink-500 px-4 pt-12 pb-6 text-white">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-3">
            <div className="w-12 h-12 bg-white/30 backdrop-blur-sm rounded-full flex items-center justify-center text-white font-bold text-lg">
              王
            </div>
            <div>
              <p className="font-semibold text-lg">王老师</p>
              <p className="text-sm text-purple-100">大班-1班 · 28名幼儿</p>
            </div>
          </div>
          <button className="relative">
            <Bell className="w-6 h-6" />
            <span className="absolute -top-1 -right-1 w-3 h-3 bg-red-500 rounded-full border-2 border-purple-500"></span>
          </button>
        </div>

        {/* 今日概览卡片 */}
        <div className="bg-white/20 backdrop-blur-md rounded-2xl p-4">
          <div className="flex items-center justify-between mb-3">
            <p className="text-sm text-purple-100">今日任务</p>
            <p className="text-xs text-purple-200">2025年11月8日</p>
          </div>
          <div className="grid grid-cols-3 gap-4">
            <div className="text-center">
              <p className="text-2xl font-bold">5</p>
              <p className="text-xs text-purple-100 mt-1">待评估</p>
            </div>
            <div className="text-center border-l border-r border-white/30">
              <p className="text-2xl font-bold">12</p>
              <p className="text-xs text-purple-100 mt-1">已完成</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold">3</p>
              <p className="text-xs text-purple-100 mt-1">需关注</p>
            </div>
          </div>
        </div>
      </div>

      {/* 快捷操作 */}
      <div className="px-4 -mt-6 mb-6">
        <div className="bg-white rounded-2xl shadow-lg p-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-3 flex items-center">
            <Sparkles className="w-4 h-4 mr-1 text-purple-500" />
            快捷操作
          </h3>
          <div className="grid grid-cols-4 gap-3">
            {quickActions.map(action => {
              const Icon = action.icon;
              return (
                <button key={action.id} className="flex flex-col items-center">
                  <div className={`w-14 h-14 bg-gradient-to-br ${action.color} rounded-2xl flex items-center justify-center text-white mb-2 shadow-md active:scale-95 transition-transform`}>
                    <Icon className="w-7 h-7" />
                  </div>
                  <span className="text-xs text-gray-600">{action.label}</span>
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* 今日待办 */}
      <div className="px-4 mb-6">
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-base font-bold text-gray-900 flex items-center">
            <Clock className="w-5 h-5 mr-2 text-blue-500" />
            今日待办
          </h3>
          <button className="text-sm text-purple-600">查看全部</button>
        </div>
        <div className="space-y-3">
          {todayTasks.map(task => (
            <div key={task.id} className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 active:bg-gray-50 transition-colors">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-2 mb-1">
                    <span className="text-sm font-semibold text-gray-900">{task.child}</span>
                    <span className="text-xs text-gray-500">·</span>
                    <span className="text-xs text-gray-500">{task.time}</span>
                  </div>
                  <p className="text-sm text-gray-600">{task.task}</p>
                </div>
                {task.status === 'completed' ? (
                  <CheckCircle className="w-5 h-5 text-green-500 flex-shrink-0 ml-3" />
                ) : (
                  <div className="w-5 h-5 border-2 border-gray-300 rounded-full flex-shrink-0 ml-3"></div>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* 需要关注 */}
      <div className="px-4">
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-base font-bold text-gray-900 flex items-center">
            <AlertCircle className="w-5 h-5 mr-2 text-orange-500" />
            需要关注
          </h3>
          <button className="text-sm text-purple-600">查看详情</button>
        </div>
        <div className="bg-gradient-to-br from-orange-50 to-red-50 rounded-xl p-4 border border-orange-100">
          <div className="flex items-center space-x-3">
            <div className="w-12 h-12 bg-gradient-to-br from-orange-400 to-red-400 rounded-full flex items-center justify-center text-white font-semibold">
              明
            </div>
            <div className="flex-1">
              <p className="font-semibold text-gray-900">小明</p>
              <p className="text-sm text-gray-600">社会能力评分偏低，建议加强关注</p>
            </div>
            <ArrowRight className="w-5 h-5 text-gray-400" />
          </div>
        </div>
      </div>
    </div>
  );

  // 幼儿列表内容
  const renderChildren = () => (
    <div className="pb-20">
      {/* 搜索栏 */}
      <div className="sticky top-0 bg-white border-b border-gray-200 px-4 py-3 z-10">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
          <input
            type="text"
            placeholder="搜索幼儿姓名..."
            className="w-full pl-10 pr-4 py-2 bg-gray-50 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-purple-500"
          />
        </div>
      </div>

      {/* 统计卡片 */}
      <div className="px-4 py-4 bg-gray-50">
        <div className="grid grid-cols-3 gap-3">
          <div className="bg-white rounded-lg p-3 text-center">
            <p className="text-2xl font-bold text-gray-900">28</p>
            <p className="text-xs text-gray-500 mt-1">总人数</p>
          </div>
          <div className="bg-white rounded-lg p-3 text-center">
            <p className="text-2xl font-bold text-green-600">20</p>
            <p className="text-xs text-gray-500 mt-1">优秀/正常</p>
          </div>
          <div className="bg-white rounded-lg p-3 text-center">
            <p className="text-2xl font-bold text-orange-600">3</p>
            <p className="text-xs text-gray-500 mt-1">需关注</p>
          </div>
        </div>
      </div>

      {/* 幼儿列表 */}
      <div className="px-4 py-4">
        <div className="space-y-3">
          {recentChildren.map(child => (
            <div key={child.id} className="bg-white rounded-xl p-4 shadow-sm border border-gray-100 active:bg-gray-50 transition-colors">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <div className="relative">
                    <div className="w-12 h-12 bg-gradient-to-br from-blue-400 to-purple-400 rounded-full flex items-center justify-center text-white font-semibold">
                      {child.avatar}
                    </div>
                    <div className={`absolute -bottom-1 -right-1 w-4 h-4 ${getStatusDot(child.status)} rounded-full border-2 border-white`}></div>
                  </div>
                  <div>
                    <p className="font-semibold text-gray-900">{child.name}</p>
                    <p className="text-xs text-gray-500">更新于 {child.lastUpdate}</p>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <span className={`text-xs px-2 py-1 rounded-full ${getStatusColor(child.status)}`}>
                    {child.status === 'excellent' ? '优秀' : child.status === 'normal' ? '正常' : '关注'}
                  </span>
                  <ArrowRight className="w-5 h-5 text-gray-400" />
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );

  // 报告内容
  const renderReports = () => (
    <div className="pb-20 bg-gray-50 min-h-screen">
      <div className="px-4 py-4">
        <h2 className="text-xl font-bold text-gray-900 mb-4">评估报告</h2>
        
        {/* AI生成报告卡片 */}
        <div className="bg-gradient-to-br from-purple-500 to-pink-500 rounded-2xl p-6 text-white mb-4 shadow-lg">
          <div className="flex items-center space-x-3 mb-4">
            <div className="w-12 h-12 bg-white/30 backdrop-blur-sm rounded-xl flex items-center justify-center">
              <Brain className="w-7 h-7" />
            </div>
            <div>
              <p className="font-bold text-lg">AI 智能报告</p>
              <p className="text-sm text-purple-100">一键生成专业评估报告</p>
            </div>
          </div>
          <button className="w-full bg-white text-purple-600 py-3 rounded-xl font-semibold active:scale-95 transition-transform">
            立即生成报告
          </button>
        </div>

        {/* 报告列表 */}
        <div className="space-y-3">
          <div className="bg-white rounded-xl p-4 shadow-sm">
            <div className="flex items-start justify-between mb-3">
              <div>
                <p className="font-semibold text-gray-900">小明 - 月度评估报告</p>
                <p className="text-xs text-gray-500 mt-1">生成于 2025-11-01</p>
              </div>
              <span className="text-xs bg-green-100 text-green-700 px-2 py-1 rounded-full">已完成</span>
            </div>
            <div className="flex items-center space-x-2 text-sm text-gray-600">
              <FileText className="w-4 h-4" />
              <span>包含5大领域评估 + AI分析</span>
            </div>
            <button className="w-full mt-3 py-2 bg-purple-50 text-purple-600 rounded-lg text-sm font-medium">
              查看报告
            </button>
          </div>

          <div className="bg-white rounded-xl p-4 shadow-sm">
            <div className="flex items-start justify-between mb-3">
              <div>
                <p className="font-semibold text-gray-900">小红 - 学期总结报告</p>
                <p className="text-xs text-gray-500 mt-1">生成于 2025-10-28</p>
              </div>
              <span className="text-xs bg-green-100 text-green-700 px-2 py-1 rounded-full">已完成</span>
            </div>
            <div className="flex items-center space-x-2 text-sm text-gray-600">
              <FileText className="w-4 h-4" />
              <span>包含发展趋势 + 预测分析</span>
            </div>
            <button className="w-full mt-3 py-2 bg-purple-50 text-purple-600 rounded-lg text-sm font-medium">
              查看报告
            </button>
          </div>
        </div>
      </div>
    </div>
  );

  // 我的内容
  const renderProfile = () => (
    <div className="pb-20 bg-gray-50 min-h-screen">
      {/* 个人信息卡片 */}
      <div className="bg-gradient-to-br from-purple-500 to-pink-500 px-4 pt-8 pb-12">
        <div className="flex items-center space-x-4 mb-6">
          <div className="w-20 h-20 bg-white/30 backdrop-blur-sm rounded-2xl flex items-center justify-center text-white font-bold text-2xl">
            王
          </div>
          <div className="text-white">
            <p className="text-xl font-bold">王老师</p>
            <p className="text-sm text-purple-100 mt-1">大班-1班</p>
            <p className="text-xs text-purple-200 mt-1">工号: T20250101</p>
          </div>
        </div>
      </div>

      {/* 功能列表 */}
      <div className="px-4 -mt-6">
        <div className="bg-white rounded-2xl shadow-lg divide-y divide-gray-100">
          <button className="w-full px-4 py-4 flex items-center justify-between active:bg-gray-50">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-blue-100 rounded-xl flex items-center justify-center">
                <Users className="w-5 h-5 text-blue-600" />
              </div>
              <span className="font-medium text-gray-900">我的班级</span>
            </div>
            <ArrowRight className="w-5 h-5 text-gray-400" />
          </button>
          
          <button className="w-full px-4 py-4 flex items-center justify-between active:bg-gray-50">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-purple-100 rounded-xl flex items-center justify-center">
                <FileText className="w-5 h-5 text-purple-600" />
              </div>
              <span className="font-medium text-gray-900">评估记录</span>
            </div>
            <ArrowRight className="w-5 h-5 text-gray-400" />
          </button>

          <button className="w-full px-4 py-4 flex items-center justify-between active:bg-gray-50">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-green-100 rounded-xl flex items-center justify-center">
                <Calendar className="w-5 h-5 text-green-600" />
              </div>
              <span className="font-medium text-gray-900">工作日历</span>
            </div>
            <ArrowRight className="w-5 h-5 text-gray-400" />
          </button>
        </div>

        <div className="bg-white rounded-2xl shadow-lg mt-4 divide-y divide-gray-100">
          <button className="w-full px-4 py-4 flex items-center justify-between active:bg-gray-50">
            <span className="font-medium text-gray-900">设置</span>
            <ArrowRight className="w-5 h-5 text-gray-400" />
          </button>
          
          <button className="w-full px-4 py-4 flex items-center justify-between active:bg-gray-50">
            <span className="font-medium text-gray-900">帮助与反馈</span>
            <ArrowRight className="w-5 h-5 text-gray-400" />
          </button>

          <button className="w-full px-4 py-4 flex items-center justify-between active:bg-gray-50">
            <span className="font-medium text-red-600">退出登录</span>
            <ArrowRight className="w-5 h-5 text-gray-400" />
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <div className="max-w-md mx-auto bg-white min-h-screen relative">
      {/* 主内容区域 */}
      <div className="min-h-screen">
        {activeTab === 'home' && renderHome()}
        {activeTab === 'children' && renderChildren()}
        {activeTab === 'reports' && renderReports()}
        {activeTab === 'profile' && renderProfile()}
      </div>

      {/* 底部导航栏 */}
      <div className="fixed bottom-0 left-0 right-0 max-w-md mx-auto bg-white border-t border-gray-200 shadow-lg">
        <div className="grid grid-cols-4 h-16">
          <button
            onClick={() => setActiveTab('home')}
            className={`flex flex-col items-center justify-center space-y-1 transition-colors ${
              activeTab === 'home' ? 'text-purple-600' : 'text-gray-400'
            }`}
          >
            <Home className="w-6 h-6" />
            <span className="text-xs font-medium">首页</span>
          </button>

          <button
            onClick={() => setActiveTab('children')}
            className={`flex flex-col items-center justify-center space-y-1 transition-colors ${
              activeTab === 'children' ? 'text-purple-600' : 'text-gray-400'
            }`}
          >
            <Users className="w-6 h-6" />
            <span className="text-xs font-medium">幼儿</span>
          </button>

          <button
            onClick={() => setActiveTab('reports')}
            className={`flex flex-col items-center justify-center space-y-1 transition-colors ${
              activeTab === 'reports' ? 'text-purple-600' : 'text-gray-400'
            }`}
          >
            <FileText className="w-6 h-6" />
            <span className="text-xs font-medium">报告</span>
          </button>

          <button
            onClick={() => setActiveTab('profile')}
            className={`flex flex-col items-center justify-center space-y-1 transition-colors ${
              activeTab === 'profile' ? 'text-purple-600' : 'text-gray-400'
            }`}
          >
            <User className="w-6 h-6" />
            <span className="text-xs font-medium">我的</span>
          </button>
        </div>
      </div>

      {/* 悬浮添加按钮 */}
      {activeTab === 'home' && (
        <button className="fixed bottom-20 right-4 w-14 h-14 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full shadow-lg flex items-center justify-center text-white active:scale-95 transition-transform">
          <Plus className="w-7 h-7" />
        </button>
      )}
    </div>
  );
}