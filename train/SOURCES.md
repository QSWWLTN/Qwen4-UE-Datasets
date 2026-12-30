# 数据来源与使用范围

[返回训练集](README.md) · [查看评测集](../evaluation/README.md)

## 训练材料

V4.0 使用 UE 5.5.4 作为接口参考。沿用 V3 的 51,200 条记录，新增 48,628 条。这两部分按原版顺序混排，保留每条训练对话、词元 ID 和监督索引。`origin` 用于区分两种来源。

| 来源标记 | 训练条数 | 材料与检查方式 |
|---|---:|---|
| `constructed` | 82,368 | 按题内规则生成场景、日志和输入，使用计算程序、解释器、编译器或模拟对象核对参考输出 |
| `ue554-derived` | 17,460 | 根据 C++ 接口声明和定义、导出符号和模块索引、蓝图编译和向量结果等工程记录整理 |

UE 参考修订为 `ca012d0ae0730fab9dc26f3864b0ba934dd3813c`。数据中有工程接口片段、符号、引擎相对路径和相关示例。评测也含 UE 接口与模块题。请根据自己的授权范围核对 [Unreal Engine 许可协议](https://www.unrealengine.com/eula/unreal)，尤其是第 5 节关于引擎代码分发的条款。

UnLua 题的接口形式参考 [Tencent/UnLua](https://github.com/Tencent/UnLua) 修订 `3f112e868940` 和 Actor 生命周期。脚本里约定的项目回调需要在实际工程中实现。保留 [UnLua 许可](licenses/UnLua-LICENSE.txt)。接口核对可参考 [EditorAssetSubsystem](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/EditorAssetSubsystem?application_version=5.5)、[UE 模块](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-modules?application_version=5.5) 和 [Lua 5.4 手册](https://www.lua.org/manual/5.4/manual.html)。

预编码使用 [Qwen/Qwen4-35B-A3B 固定修订](https://huggingface.co/Qwen/Qwen4-35B-A3B/tree/c93e56b88723044caa5fb44d752795e41f7a0cc8)。保留[原仓库许可](licenses/Qwen-LICENSE.txt)，这里不附带模型权重和分词器。

## 评测来源

评测主卷沿用工程验证题。专项从另行留出的 4,224 条记录中选取 160 个来源组，十类各 16 道。训练与留出分区按样本 ID、来源组和规范化首问检查。原卷的题面顺序、两种选项排列及重复题号均保留。历史成绩来自同一轮 V4.0 实验的汇总记录。

各来源保留原有权利和约定。上述第三方许可分别适用于对应材料，未对整套混合数据声明统一的再分发许可。
