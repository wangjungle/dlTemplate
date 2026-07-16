# dl-template

深度学习代码框架，提供注册器、任务管理、数据集划分、日志等通用基础设施。

## 快速开始

```bash
git clone <repo> && cd <project-name>
uv sync             # 安装依赖
uv run init         # 创建 data/ models/ report/ log/
```

## 模块

### 1. `common` — 通用工具

| 文件 | 用途 |
|---|---|
| `logging_utils.py` | 基于 colorlog 的彩色日志初始化 |
| `convert.py` | 通用注册器模式（Registry），管理模型/数据集/优化器等 |
| `cli.py` | CLI 工具：`uv run init` 创建项目目录结构 |

```python
from common.logging_utils import setup_logger
logger = setup_logger("my_module")
logger.info("hello")      # 绿色
logger.warning("warn")    # 黄色
logger.error("err")       # 红色

from common.convert import MODELS, DATASETS

@MODELS.register()
class ResNet:
    def __init__(self, depth=50):
        self.depth = depth

model = MODELS.build("ResNet", depth=101)
```

### 2. `data_convert` — 数据转换与划分

| 文件 | 用途 |
|---|---|
| `register.py` | 数据转换函数注册器 |
| `split.py` | 数据集划分（train/val/test） |

```python
from data_convert.register import register, convert

@register("coco_to_train")
def coco_to_train(src_dir):
    # 处理 COCO 格式 → 统一训练格式
    return samples

result = convert.convert("coco_to_train", "/path/to/coco")
```

```python
from data_convert.split import split_dataset

data = list(range(100))
splits = split_dataset(data, train=0.7, val=0.15, test=0.15)
# → {"train": [...], "val": [...], "test": [...]}
```

支持 CSV 文件划分（`split_csv`）、路径列表划分（`split_paths`），默认值可通过 `.env` 配置：

```env
SPLIT_TRAIN=0.7
SPLIT_VAL=0.15
SPLIT_TEST=0.15
SPLIT_SHUFFLE=true
SPLIT_SEED=42
```

### 3. `task` — 任务管理

| 文件 | 用途 |
|---|---|
| `register.py` | 任务注册 + 执行计时 + 报告输出 + 后台运行 |

```python
from task.register import register

@register("train", daemon=True)
def train():
    # 训练逻辑...
    return {"best_acc": 0.95}
```

**特性**

| 参数 | 作用 |
|---|---|
| `daemon=False` | 同步执行，卡住前台 |
| `daemon=True` | 后台运行，立即返回 CLI，日志写入 `log/<task>.log` |

每次执行会在 `report/` 生成 `.md` 报告：

```markdown
# Task Report: train

- **Status**: SUCCESS
- **Start**: 2026-07-16 23:14:57
- **End**:   2026-07-16 23:14:58
- **Elapsed**: 1.50s

## Output

{'best_acc': 0.95}
```

### 4. CLI 入口

| 命令 | 说明 |
|---|---|
| `uv run init` | 创建 data/ models/ report/ log/ 目录 |
| `uv run train` | 运行训练任务（无参，后台执行） |

可通过 `pyproject.toml` 的 `[project.scripts]` 自定义更多入口。

## 环境变量

参考 `.env.example`，支持：

| 变量 | 用途 |
|---|---|
| `EMAIL_*` | 邮件通知（预留，当前未启用） |
| `SPLIT_*` | 数据集划分默认参数 |

## 目录结构

```
.
├── .env.example          # 环境变量模板
├── pyproject.toml        # 项目配置 + CLI 入口
├── data/                 # 数据集（gitignore）
├── models/               # 模型权重（gitignore）
├── report/               # 任务报告（gitignore）
├── log/                  # 任务日志（gitignore）
└── src/
    ├── common/           # 通用工具
    ├── data_convert/     # 数据转换与划分
    ├── task/             # 任务管理
    ├── train/            # 训练入口
    └── pridect/          # 推理（预留）
```
