# UE 工程与脚本训练集 · V4.0 全量版

**99,828 条中文训练对话，105,272 个助手轮次，25 个主题代码。** 其中 51,200 条沿用 V3，48,628 条在 V4.0 新增。这里保留原始样本 ID、顺序、多轮对话、工具调用、过程示范和最终答案。

[按主题统计](topics.csv) · [172 项任务明细](tasks.csv) · [分片清单](manifest.json) · [来源与使用范围](SOURCES.md) · [评测集](../evaluation/README.md)

## 一道向量题

以下取自第 1 片第 1,645 行，样本 ID 为 `d9b152b9e46c8d3d8a553b2447cc0188`。这里展示首问和最终答案，完整记录还包含过程示范。

> 回放相机偏移节点链。初值 V=[4.375,-2.375,0.375]，参考向量 B=[-1.25,4.5,-0.75]，固定单位轴 N=[0,0,-1]。每一步都更新 V，B 和 N 不随之变化。中间计算保留精度。
>
> 1. 把当前点投影到经过 B、法线为 N 的平面
> 2. 用 B 减去当前值
> 3. 当前向量叉乘 B
>
> 给出最后 V 的三个分量 [X,Y,Z]，每个数的绝对误差不超过 0.00002。
> 只给 JSON 数值数组。

```json
[-5.15625,-4.21875,-16.71875]
```

只想取出 10,240 条向量与运动题时，按 `topic == "motion"` 筛选。该类含三分量输出、单个分量、长度平方和点积等 7 种任务。

## 直接读取对话

每个文件按 UTF-8 编码，每行一条完整的 JSON 记录。以下示例从仓库根目录运行，使用 Python 3.10 以上版本。将 `records("motion")` 改为 `records()` 即可读取全部训练题。

```python
import json
from pathlib import Path

def records(topic=None):
    for shard in sorted(Path("train/data").glob("train-*.jsonl")):
        with shard.open(encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                if topic is None or row["topic"] == topic:
                    yield row

sample = next(records("motion"))
print(sample["messages"][0]["content"])
print(sample["messages"][-1]["content"])
```

| 字段 | 怎样使用 |
|---|---|
| `id`、`split` | 样本唯一编号和分区。这里的分区都为 `train` |
| `topic`、`task`、`style` | 主题、具体任务和回答形式。可按其中任一字段抽样 |
| `origin`、`group` | `constructed` 表示规则构造，`ue554-derived` 表示 UE 工程记录衍生。自行拆分验证集时按来源组隔离 |
| `messages` | 按顺序保留 `user`、`assistant` 和可能出现的 `tool` 消息 |
| `reasoning_content`、`content` | 助手消息内的过程示范和交付内容。中间工具调用轮的 `content` 可以为空 |
| `tools`、`tool_calls` | 前者是记录顶层的工具定义，后者位于助手消息内。用 `tool_call_id` 对齐结果 |
| `enable_thinking`、`reasoning_effort`、`preserve_thinking` | 原始编码选项分别为 `true`、`"xhigh"`、`true` |

全量中有 94,384 条单轮对话、3,908 条双轮用户对话和 1,536 条工具交互。加载其他底模时使用目标模型的对话模板和分词器，按其支持情况映射过程示范和工具消息。不要将工具返回值当作需要模型生成的答案。

## 训练分布

每条记录只按主主题计一次。列中的 C++ 和模块主题各合并两个代码，便于阅读。`revision` 等任务也可能涉及向量或渲染。

| 主主题 | `topic` | 条数 |
|---|---|---:|
| 向量与运动 | `motion` | 10,240 |
| 渲染调度与资源生存期 | `queue` | 10,240 |
| UE C++ 成员接口 | `cpp`、`cpp_plus` | 9,216 |
| Lua 游戏逻辑 | `lua` | 8,192 |
| 蓝图资源操作 | `bp_asset` | 7,168 |
| UE 模块和依赖 | `module`、`modules_plus` | 6,144 |
| 纹理、分块与显存 | `texture` | 5,120 |
| 像素与滤波 | `pixel` | 5,120 |
| 异步回调与状态恢复 | `callback` | 4,608 |
| 特效图与参数流 | `graph` | 3,072 |
| Gameplay 玩法系统 | `gameplay` | 3,072 |
| GAS 技能系统 | `gas` | 3,072 |
| 网络同步 | `network` | 3,072 |
| AI 行为树 | `bt` | 3,072 |
| C++ 编译错误修复 | `compile` | 3,072 |
| 崩溃分析与修复 | `crash` | 2,560 |
| 性能分析与优化 | `perf` | 2,560 |
| 计算派发与帧预算 | `pipeline` | 2,560 |
| TypeScript 实现与回归 | `script` | 2,048 |
| UnLua 接管蓝图行为 | `unlua` | 2,048 |
| 只读工具与证据 | `tools` | 1,536 |
| 多轮修改与重算 | `revision` | 1,536 |
| 蓝图逻辑及连线 | `bp_graph` | 500 |
| **合计** | **25 个主题代码** | **99,828** |

题量与监督长度的分布有差异。例如渲染调度占约 10.26% 的样本，却占约 30.86% 的监督词元。调整配比时可以参照 [topics.csv](topics.csv) 同时查看两项统计。

## 还原原始文件

[数据目录](data/)共有 20 片。前 19 片各 5,000 行，最后一片 4,828 行。每片都在完整记录处分割。[预编码目录](qwen4/)中同编号的两个 gzip 文件保存对应的监督索引和词元。三者指向同一批样本，只训练一次。

在仓库根目录任选一种用法。输出目录须尚不存在。已有目录会被保留。

```bash
# 仅校验，不写入文件
python train/prepare.py

# 只需对话时，可仅下载 data、manifest.json 和 prepare.py
python train/prepare.py --text-only --out text-data

# 同时还原对话、索引和词元
python train/prepare.py --out restored
```

| 还原路径 | 字节 | 作用 |
|---|---:|---|
| `train.jsonl` | 266,542,626 | 原始对话，适合重新分词 |
| `plans/train.jsonl` | 70,424,632 | 每条记录的全局偏移、长度、监督区间、摘要和检查信息 |
| `packed/train.u32le` | 366,655,320 | 按原顺序连续保存的无符号 32 位小端词元 ID |

脚本会核对压缩分片、解压分片和合并文件的 SHA-256。完整对话文件应得到 `76d9ac485d9f7efdee6dfda92a5018982df74326beea9343819f51e829f59b24`。索引中的偏移相对于还原后的全局文件。直接读取某个分片时，需先减去该片的起始偏移。

## 使用 Qwen4 预编码数据

预编码使用 [Qwen/Qwen4-35B-A3B 固定修订](https://huggingface.co/Qwen/Qwen4-35B-A3B/tree/c93e56b88723044caa5fb44d752795e41f7a0cc8)。共 **91,663,830** 个词元，其中 **58,870,242** 个参与损失计算。完整序列长度的中位数为 679，P95 为 2,508，最长为 5,461。原配置使用 8,192 的上限，无截断。若降到 4,096，需要单独处理超长的 751 条。

下例读取还原后的第一条数据。`token_offset` 按词元计，文件偏移需乘 4。每个 `spans` 元素为 `[start, close_think, end_exclusive]`，使用从零开始的样本内位置。监督区间含过程示范、思考结束标记、交付内容或工具调用、轮次结束标记。用户与工具输入均被屏蔽。

```python
import json
import struct
from pathlib import Path

root = Path("restored")
with (root / "plans/train.jsonl").open(encoding="utf-8") as plan:
    rec = json.loads(next(plan))
n = rec["tokens"]
with (root / "packed/train.u32le").open("rb") as stream:
    stream.seek(4 * rec["token_offset"])
    ids = list(struct.unpack(f"<{n}I", stream.read(4 * n)))

labels = [-100] * n
for start, close_think, end in rec["spans"]:
    labels[start:end] = ids[start:end]
print(rec["id"], len(ids), sum(x != -100 for x in labels))
```

此处标签与输入保持同一位置。使用内部完成因果位移的损失函数时，不要再手动移动一次。`checks` 仅用于检查参考数据，不能作为模型输入。

## 数据边界

部分题按工程记录编写，部分按题内给定的项目规则计算。Lua 包含解释器测试，UnLua 和编辑器资源操作使用模拟环境，独立 C++17 片段的编译检查不能替代完整 UE 工程构建。真实项目仍要核实插件版本、资源路径、对象生命周期和网络配置。

单独留出的 4,224 条样本没有混入训练分区。请只把 `data/train-*.jsonl` 作为对话来源，避免递归读取评测题或监督索引。
