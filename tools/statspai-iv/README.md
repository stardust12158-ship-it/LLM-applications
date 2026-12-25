# W6　StatsPAI 的 IV 估计和独立复核

使用 [StatsPAI](https://pypi.org/project/statspai/) 1.53.0、linearmodels 7.1 及 NumPy、pandas。原课程脚本通过 MCP 发送请求。发布版使用启动脚本的 Python 解释器，避免硬编码学生机器路径。建议单独虚拟环境。

~~~powershell
py -3.12 -m venv .venv-statspai
$st = '.\.venv-statspai\Scripts\python.exe'
& $st -m pip install statspai==1.53.0 linearmodels==7.1 numpy pandas
$dir = 'tools/statspai-iv/scripts'
& $st "$dir/card1995_flow.py"
& $st "$dir/verify_independent.py"
~~~

第一步生成 mcp/02-card1995.json。第二步用投影公式、两阶段拟合及 linearmodels 比较教育变量系数，目标约 0.1323。相同设定下的数值一致性不能证明工具变量满足排除限制。

~~~powershell
& $st "$dir/audit_flow.py"
& $st "$dir/make_demo_data.py"
& $st "$dir/personal_flow.py"
~~~

审计实验包含 Anderson–Rubin 检查。个人入口生成 2,160 行模拟面板，再调用 detect_design 和 recommend。脚本输出会复用固定文件名，请在独立副本试跑。可用 export_regtable.py 在同一进程重新拟合并导表，避免把 MCP 返回的 result_id 当作 Python 结果对象。

[返回工具目录](../../README.md) · [查看完整研究流程](../../docs/workflow.md)
