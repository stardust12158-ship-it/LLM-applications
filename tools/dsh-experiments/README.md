# W7　独裁者游戏与轨迹核验

配合[课程第七周](https://haichaozheng.github.io/ai4s-showcase/weekly.html#w7)使用。个人脚本负责独立请求、断点续跑和单轮轨迹统计。DeepSeek Harness、谢林工具和工作台来自第三方或课堂。课堂使用桌面版 0.3.0-rc.4。

## 本地试跑

~~~powershell
py -3.12 tools/dsh-experiments/dictator_sampler.py --summary
~~~

只读取已有采样状态。新目录返回 not_started 和 0 次调用，无需密钥。实际调用要在本机设置 DEEPSEEK_API_KEY，确认模型和费用后再运行 `py -3.12 tools/dsh-experiments/dictator_sampler.py --max-new 1`。会向服务发送游戏提示，并保存本地响应。不要公开密钥、原始响应或会话日志。

轨迹核验可用支持 Zstandard 的 Node.js 读取本人授权的桌面会话日志。把路径和轮次替换为真实值：

~~~powershell
node tools/dsh-experiments/trajectory_auditor.js "session.v4.jsonl" --turn 17
~~~

公开版保留单轮读取与可选的 --write-json，移除了针对本地报告的等待和回填功能。模型时间、工具时间可能重叠，缓存读取也不等于现金开销。

## 两次容易误判的比较

1. 独裁者游戏的标准 A 首次只得到一个 50。追加引导 A′ 才得到 30 个 50。独立请求 B 中 28 个 0、2 个 50，均值 3.33。A′ 不能代替标准 A，独立请求也不代表独立人类样本。
2. 谢林实验 E1 基线细步收敛用了 437 步。E2 固定阈值变密度，E3 固定密度变阈值。E4 满格棋盘没有空位，36 人不满意，加大步数也不能搬迁。E5 固定网格、阈值与种子，全体一轮和细步终局隔离指数分别为 85.1% 和 86.4%。对照工作台与工具时还需统一 moveMode。

[返回工具目录](../../README.md) · [查看完整研究流程](../../docs/workflow.md)
