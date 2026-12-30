# individual-project-research-toolkit

> AI 辅助社会科学研究（AI4S）个人科研工具栈仓库（对应 Week 08 GitHub 基础实验）。

## 1. 项目简介
本仓库用于沉淀课程期间自研与整合的科研辅助工具，覆盖文献检索核验、LangGraph 假设生成与方法学批评、Zotero MCP 证据检索及社会仿真实验，遵循「每次调用留痕、密钥不入库、环境可复现」原则。

## 2. 目录结构
- `tools/langgraph-hypothesis/`：基于 LangGraph StateGraph 的「生成 → 批评 → 修订」科研假设精炼工具（对应 W8 实验 1）
- `tools/polarization-sim/`：基于 Mesa 3.x + NetworkX + Streamlit 的舆论极化与跨群干预仿真工具（对应 W8 实验 5）
- `requirements.txt`：第三方 Python 依赖清单
- `.gitignore`：严格屏蔽 `.env`、`.venv/`、`__pycache__/` 等敏感或缓存文件

## 3. 快速运行
```powershell
# 1) 创建并激活虚拟环境
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2) 安装依赖
python -m pip install -r requirements.txt

# 3) 配置环境变量（仅本地，严禁提交到 Git）
# 在本地新建 .env 并填入 LLM_BASE_URL / LLM_MODEL / LLM_API_KEY

# 4) 运行示例
python tools/polarization-sim/src/run_experiments.py
```
