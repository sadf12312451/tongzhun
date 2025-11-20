# 训练架构说明

本文档说明项目中两种训练方式的设计和用途。

## 架构概览

```
backend/
├── train_models.py              # 应用层：完整训练脚本
├── example_modular_training.py  # 示例：模块化组件用法
└── app/ml/training/             # 框架层：可复用训练组件
    ├── trainer.py               # 基础训练器
    ├── transfer_learning.py     # 迁移学习
    └── few_shot.py             # Few-Shot学习
```

---

## 两种方式对比

### 方式1：`train_models.py` - 应用脚本（推荐用于生产训练）

**用途：** 一键完成整个系统的模型训练

**特点：**
- ✅ 开箱即用，直接运行
- ✅ 包含完整业务逻辑
- ✅ 专为幼教评估系统定制
- ✅ 已验证成功（0.5秒训练4个模型）

**使用场景：**
```bash
# 训练所有模型
python train_models.py

# 输出：
# - predictor_v1.0.pkl
# - detector_v1.0.pkl
# - clustering_v1.0.pkl
# - recommender_v1.0.pkl
```

**包含功能：**
1. 生成1500条基于政策的预训练数据
2. 加载218条真实幼儿数据
3. 预训练所有模型（使用生成数据）
4. 微调模型（使用真实数据）
5. 保存模型到 `app/ml/saved_models/`
6. 生成评估报告

---

### 方式2：`app/ml/training/` - 模块化框架（用于扩展开发）

**用途：** 提供可复用的训练组件，支持灵活组合

**特点：**
- ✅ 解耦设计，独立使用
- ✅ 支持多种训练策略
- ✅ 可被其他项目导入
- ✅ 便于单元测试

**组件列表：**

#### 1. `trainer.py` - 基础训练器
```python
from app.ml.training import SupervisedTrainer, UnsupervisedTrainer

# 监督学习
trainer = SupervisedTrainer(predictor)
trainer.train(X, y)

# 无监督学习
trainer = UnsupervisedTrainer(detector)
trainer.train(X)
```

#### 2. `transfer_learning.py` - 迁移学习
```python
from app.ml.training import TransferLearner

learner = TransferLearner(model)
learner.pretrain(X_large, y_large)       # 预训练
learner.finetune(X_small, y_small)       # 微调
```

#### 3. `few_shot.py` - Few-Shot学习
```python
from app.ml.training import FewShotLearner

few_shot = FewShotLearner(model)
few_shot.train_with_few_shot(
    X_small,
    use_augmentation=True,    # 数据增强
    use_pretrained=True       # 使用预训练
)
```

---

## 设计理念

### 为什么保留两种方式？

**应用脚本（train_models.py）：**
- 专注于"做什么"（业务逻辑）
- 快速迭代，直接修改
- 适合项目特定需求

**模块化框架（training/）：**
- 专注于"怎么做"（训练方法）
- 通用组件，可复用
- 适合长期维护和扩展

### 实际应用场景

| 场景 | 使用方式 |
|------|---------|
| 日常模型训练 | `train_models.py` |
| 快速实验新模型 | `train_models.py` |
| API接口调用训练 | `app/ml/training/` |
| 新项目复用代码 | `app/ml/training/` |
| 单元测试训练逻辑 | `app/ml/training/` |

---

## 示例代码

### 示例1：使用应用脚本（最简单）
```bash
python train_models.py
```

### 示例2：使用模块化组件（灵活）
```python
from app.ml.training import TransferLearner, FewShotLearner
from app.ml.models.predictor import DevelopmentPredictor

# 创建模型
predictor = DevelopmentPredictor()

# 方案A：迁移学习
learner = TransferLearner(predictor)
learner.train_with_transfer_learning(
    X_pretrain, y_pretrain,
    X_finetune, y_finetune
)

# 方案B：Few-Shot学习
few_shot = FewShotLearner(predictor)
few_shot.train_with_few_shot(
    X_real, y_real,
    use_augmentation=True
)

# 保存模型
learner.save_model('models/predictor_custom.pkl')
```

### 示例3：组合使用
```python
# 参考 example_modular_training.py
# 包含5个完整示例：
# 1. 基础训练
# 2. 迁移学习
# 3. Few-Shot学习
# 4. 零样本学习
# 5. 元学习

python example_modular_training.py
```

---

## 未来扩展方向

使用模块化框架可以轻松实现：

1. **API训练接口**
```python
# FastAPI端点
@app.post("/api/train/few-shot")
async def train_few_shot(data: TrainingData):
    learner = FewShotLearner(model)
    result = learner.train_with_few_shot(data.X, data.y)
    return result
```

2. **自动化训练流水线**
```python
# 定期重训练
from app.ml.training import TransferLearner

def retrain_pipeline():
    # 加载新数据
    new_data = load_new_data()

    # 增量微调
    learner = TransferLearner(model)
    learner.finetune(new_data.X, new_data.y)
```

3. **多任务学习**
```python
# 同时训练多个相关任务
from app.ml.training import MetaLearner

meta = MetaLearner(base_model)
meta.learn_task(task1_data, "健康评估")
meta.learn_task(task2_data, "语言评估")
meta.adapt_to_new_task(new_task_data, n_shots=10)
```

---

## 文件清单

| 文件 | 类型 | 用途 | 状态 |
|------|------|------|------|
| `train_models.py` | 应用脚本 | 生产训练 | ✅ 正常工作 |
| `train_models_backup.py` | 备份 | 原始版本 | ✅ 已备份 |
| `example_modular_training.py` | 示例 | 学习参考 | ✅ 已创建 |
| `app/ml/training/trainer.py` | 框架组件 | 基础训练器 | ✅ 已实现 |
| `app/ml/training/transfer_learning.py` | 框架组件 | 迁移学习 | ✅ 已实现 |
| `app/ml/training/few_shot.py` | 框架组件 | Few-Shot学习 | ✅ 已实现 |

---

## 总结

- **现在训练模型：** 运行 `train_models.py`
- **学习新组件：** 查看 `example_modular_training.py`
- **未来扩展：** 使用 `app/ml/training/` 模块

两种方式互补，既保证了当前的可用性，又为未来的扩展性打下基础。
