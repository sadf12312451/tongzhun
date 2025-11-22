# DeepSeek 智能模型切换机制

## 概述

系统已经实现了智能模型切换机制，根据不同的使用场景自动在 **DeepSeek-V3（快速模型）** 和 **DeepSeek-R1（推理模型）** 之间切换，平衡速度和分析深度。

## 模型对比

| 特性 | DeepSeek-V3 (快速模型) | DeepSeek-R1 (推理模型) |
|------|----------------------|---------------------|
| **速度** | 快速（5-15秒） | 较慢（15-30秒） |
| **推理能力** | 基础 | 深度推理，显示思考过程 |
| **适用场景** | 日常评估、简单查询 | 复杂分析、异常检测、报告生成 |
| **成本** | 低 | 中等 |
| **模型ID** | `deepseek-chat` | `deepseek-reasoner` |

## 智能切换规则

### 🚀 使用快速模型（V3）的场景

1. **日常单维度评估**
   - 普通观察记录分析
   - 没有异常关键词
   - 记录内容简单

2. **整体评估（记录数 < 5条）**
   - 少量记录的综合分析
   - 快速反馈需求

3. **简单查询**
   - "是什么"类问题
   - 标准查询
   - 定义说明

**示例：**
```python
# 自动使用快速模型
result = await deepseek_service.analyze_dimension(
    dimension="health",
    content="今天孩子很活跃，跑跳都很好",
    age_months=48
)
# 模型: deepseek-chat
```

### 🧠 使用推理模型（R1）的场景

1. **异常检测**
   - 内容包含：困难、异常、延迟、障碍、不能、拒绝、退步
   - 发展问题
   - 行为异常

2. **整体评估（记录数 ≥ 5条）**
   - 多条记录的深度分析
   - 需要综合推理

3. **报告生成**
   - 正式评估报告
   - 需要详细分析和建议

4. **复杂问题**
   - "为什么"、"怎么办"、"如何解决"
   - 需要深入分析的问题
   - 长问题（>100字）

5. **强制推理模式**
   - 手动指定 `force_reasoning=True`

**示例：**
```python
# 自动检测异常，使用推理模型
result = await deepseek_service.analyze_dimension(
    dimension="health",
    content="孩子运动时出现困难，需要帮助",
    age_months=48
)
# 模型: deepseek-reasoner

# 强制使用推理模型
result = await deepseek_service.analyze_dimension(
    dimension="language",
    content="语言表达正常",
    age_months=48,
    force_reasoning=True  # 强制使用推理模型
)
# 模型: deepseek-reasoner
```

## 代码示例

### 1. 单维度分析

```python
from app.services.deepseek_service import deepseek_service

# 场景1：普通评估 -> 自动使用快速模型
result1 = await deepseek_service.analyze_dimension(
    dimension="social",
    content="与小朋友相处愉快，愿意分享玩具",
    age_months=42,
    child_name="小明"
)
print(f"使用模型: {result1.get('model_used')}")  # deepseek-chat

# 场景2：发现异常 -> 自动使用推理模型
result2 = await deepseek_service.analyze_dimension(
    dimension="social",
    content="孩子不愿意和其他小朋友玩，有社交障碍",
    age_months=42,
    child_name="小明"
)
print(f"使用模型: {result2.get('model_used')}")  # deepseek-reasoner
```

### 2. 整体分析

```python
# 场景1：少量记录 -> 快速模型
result1 = await deepseek_service.analyze_from_records(
    records=observation_records[:3],  # 3条记录
    age_months=48,
    child_name="小红"
)
print(f"使用模型: {result1.get('model_used')}")  # deepseek-chat

# 场景2：多条记录 -> 推理模型
result2 = await deepseek_service.analyze_from_records(
    records=observation_records[:8],  # 8条记录
    age_months=48,
    child_name="小红"
)
print(f"使用模型: {result2.get('model_used')}")  # deepseek-reasoner
```

### 3. AI 聊天

```python
# 在 chat API 中，会根据问题复杂度自动选择模型

# 简单问题 -> 快速模型
# 用户: "3岁儿童身高标准是多少？"
# 模型: deepseek-chat

# 复杂问题 -> 推理模型
# 用户: "孩子注意力不集中怎么办？需要详细分析"
# 模型: deepseek-reasoner
```

## 配置参数

可以在 `DeepSeekService` 类中调整以下参数：

```python
class DeepSeekService:
    # 模型配置
    MODEL_FAST = "deepseek-chat"  # V3 快速模型
    MODEL_REASONING = "deepseek-reasoner"  # R1 推理模型

    def __init__(self):
        # 智能切换阈值配置
        self.anomaly_score_threshold = 2.5  # 低于此分数认为异常
        self.deep_analysis_record_count = 5  # 超过此记录数使用深度分析
```

**调整建议：**
- `anomaly_score_threshold`: 异常检测阈值（1.0-5.0，默认2.5）
- `deep_analysis_record_count`: 触发深度分析的记录数量（默认5条）

## 监控和日志

系统会在日志中记录模型选择过程：

```
INFO: ⚡ 日常评估场景 -> 使用快速模型 (V3)
INFO: 🧠 检测到异常关键词 -> 使用深度推理模型 (R1)
INFO: 📚 整体评估(8条记录) -> 使用深度推理模型 (R1)
INFO: 📊 报告生成场景 -> 使用深度推理模型 (R1)
```

## 性能优化

1. **API密钥轮询**
   - 系统配置了5个API密钥
   - 自动轮询使用，避免单个密钥限流

2. **超时配置**
   - 快速模型：30秒超时
   - 推理模型：60秒超时（聊天场景）

3. **降级策略**
   - API调用失败时自动降级到本地简单分析
   - 保证系统可用性

## 成本优化

通过智能切换机制，可以显著降低API调用成本：

- **日常评估**（~70%的请求）：使用快速模型，成本低
- **重点分析**（~30%的请求）：使用推理模型，质量高

**估算：**
- 全部使用推理模型：100%成本
- 智能切换：~55%成本（节省45%）

## 测试

运行测试脚本验证功能：

```bash
cd /workspace/backend
python test_model_switching_simple.py
```

## 最佳实践

1. **日常使用**
   - 让系统自动选择模型，无需手动干预
   - 系统会根据内容智能判断

2. **重点案例**
   - 使用 `force_reasoning=True` 强制深度分析
   - 适用于需要详细推理过程的场景

3. **批量处理**
   - 日常批量评估使用快速模型
   - 异常案例会自动触发推理模型

4. **监控调优**
   - 定期查看日志，了解模型使用分布
   - 根据实际情况调整阈值参数

## 常见问题

### Q: 如何查看使用了哪个模型？
A: 返回结果中包含 `model_used` 字段，或查看日志。

### Q: 能否手动指定模型？
A: 使用 `force_reasoning=True` 强制使用推理模型。

### Q: 推理模型太慢怎么办？
A: 可以调高 `deep_analysis_record_count` 阈值，减少推理模型使用频率。

### Q: 如何临时切换为全快速模型？
A: 修改代码，让 `_select_model` 始终返回 `MODEL_FAST`。

## 更新日志

- **2025-11-21**: 实现智能模型切换机制
  - 支持 V3（快速）和 R1（推理）双模型
  - 自动根据场景选择模型
  - 添加异常检测关键词
  - 支持强制推理模式

---

**总结：** 智能模型切换机制让系统在保证响应速度的同时，确保复杂场景的分析质量，是速度与质量的最佳平衡。
