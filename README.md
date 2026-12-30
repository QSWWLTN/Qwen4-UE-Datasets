# Unreal Engine 工程训练集与评测集 · V4.0

这套中文数据用来训练和检验 UE 开发助手。训练集有 **99,828 条对话**，涵盖向量计算、GPU 渲染、C++、蓝图、特效、Lua、UnLua 和 TypeScript。评测集保留 **1,552 个题号**，其中 420 道选择题会交换选项再问一次，共发送 **1,972 次独立请求**。

| 入口 | 内容 | 首先打开 |
|---|---|---|
| [训练集](train/README.md) | 20 份 JSONL，原始对话、参考答案和过程示范。另附 Qwen4 词元、监督区间和校验脚本 | [分类统计](train/topics.csv) · [向量样例](train/README.md#一道向量题) |
| [评测集](evaluation/README.md) | 主卷和十类 UE 专项的题面、配对索引、空白答卷和历史汇总成绩 | [查看题目](evaluation/preview/01-短答.md) · [读取 JSONL](evaluation/prompts.jsonl) |

## 选对数据版本

| 版本 | 训练样本 | 包含的主题 |
|---|---:|---|
| **V4.0 · 本仓库** | **99,828** | 完整 25 个主题代码，包括 10,240 道向量与运动题 |
| V4.1 · [已发布模型](https://huggingface.co/qwfasf/Qwen4-35B-A3B-UnrealEngine) | 61,940 | 在 V4.0 的训练分区移除六个主题，其他样本的相对顺序保留 |

V4.1 移除了 `motion`、`queue`、`texture`、`pixel`、`callback` 和 `pipeline` 共 37,888 条训练样本。公开模型使用 V4.1 的 0.125× LoRA 合并权重。本仓库的训练材料和随附的历史成绩对应 **V4.0**，不要把两个版本的成绩混用。

## 快速检查

在仓库根目录使用 Python 3.10 或以上版本，只需标准库。下面两条命令不加载模型，也不发送网络请求。

```bash
python train/prepare.py
python evaluation/verify.py
```

训练只读 `train/data/train-*.jsonl`，或按[训练说明](train/README.md)还原预编码文件。评测只发送 `evaluation/prompts.jsonl` 中的 `messages`。两套数据的首条用户消息按 Unicode NFKC、大小写折叠和去空白处理后没有交集，同类任务仍可能使用相似规则。

原项目另有 4,224 条带参考答案的留出样本，其中 160 条用于专项评测。这里不提供留出答案、私有评分键和模型原始答卷。请将评测题排除在训练、检索和示范数据之外。

## 来源与适用范围

训练数据包括 82,368 条按规则构造的样本和 17,460 条由 UE 5.5.4 工程记录衍生的样本。评测也包含工程接口题。代码和接口示例受各自来源条款约束。详见[来源与使用范围](train/SOURCES.md)。这里没有为整套混合数据授予统一开源许可。
