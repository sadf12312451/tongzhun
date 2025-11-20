# AI评估分析功能配置指南

## 🚀 快速开始

### 1. 获取DeepSeek API密钥

1. 访问 [DeepSeek官网](https://platform.deepseek.com/)
2. 注册账号并登录
3. 在控制台获取API密钥

### 2. 配置环境变量

```bash
cd /workspace/backend

# 复制环境变量示例文件
cp .env.example .env

# 编辑.env文件，添加您的API密钥
# DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
```

### 3. 重启后端服务

```bash
# 停止当前服务（Ctrl+C）
# 重新启动
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📊 功能说明

### 支持两种AI分析模式

#### 1. **使用DeepSeek API（推荐）**
- 更智能的分析结果
- 基于大语言模型的专业评估
- 符合教育标准的建议
- 需要配置API密钥

#### 2. **本地简单分析（备用）**
- 基于关键词匹配
- 不需要API密钥
- 适合测试和演示
- 准确度较低

### API调用说明

#### 单维度分析
```python
POST /api/ai/analyze-dimension
{
    "child_id": 1,
    "dimension": "health",
    "content": "今天户外活动时表现很好，能够独立完成跳绳20下",
    "age_months": 48
}
```

#### 基于日常记录的整体分析
```python
POST /api/ai/analyze-from-records
{
    "child_id": 1,
    "period": "1month"  # 可选: 1week, 1month, 3months
}
```

## 🔧 高级配置

### 使用其他LLM服务

如果您想使用其他AI服务（如OpenAI、Azure OpenAI等），可以修改 `deepseek_service.py`：

```python
# 修改API端点
self.api_base = "https://api.openai.com/v1"  # OpenAI
self.model = "gpt-3.5-turbo"  # 或 gpt-4
```

### 自定义提示词

编辑 `deepseek_service.py` 中的 `_build_dimension_prompt` 和 `_build_overall_prompt` 方法来自定义AI提示词。

## 💰 成本控制

- DeepSeek API按token计费
- 单次评估分析约消耗500-800 tokens
- 建议设置每日调用限额
- 可以在没有API密钥时使用本地分析

## 🛡️ 安全建议

1. **不要在代码中硬编码API密钥**
2. **使用环境变量管理密钥**
3. **定期轮换API密钥**
4. **监控API使用量**

## 📝 测试

```bash
# 测试AI分析功能
python test_ai_analysis.py
```

## ❓ 常见问题

### Q: 没有API密钥能使用吗？
A: 可以，系统会自动降级到本地简单分析模式。

### Q: API调用失败怎么办？
A: 系统会自动使用本地分析作为备用，不会影响功能使用。

### Q: 如何查看API调用日志？
A: 查看 `/workspace/backend/logs/` 目录下的日志文件。

### Q: 支持哪些语言模型？
A: 目前支持DeepSeek，可以轻松扩展支持OpenAI、Claude、文心一言等。

## 📞 技术支持

如有问题，请查看：
- 项目文档：`/workspace/CLAUDE.md`
- API文档：http://localhost:8000/docs
- 日志文件：检查错误信息

## 🎯 最佳实践

1. **定期更新提示词**：根据实际使用反馈优化AI提示词
2. **缓存AI结果**：避免重复调用，节省成本
3. **监控准确率**：对比AI建议和专家评估
4. **用户反馈**：收集老师对AI建议的反馈，持续改进

---

💡 **提示**：即使没有配置API密钥，系统也能正常工作，只是会使用简单的关键词分析替代AI分析。