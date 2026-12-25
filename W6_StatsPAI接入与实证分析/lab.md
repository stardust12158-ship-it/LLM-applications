# 第六周实验报告｜把 StatsPAI 接入 opencode：安装、注册 MCP、agent 实证分析

> 本报告对应 `人工智能大模型应用/week15/statspai-lab.md` 的交付要求。主估计由本机 StatsPAI **1.53.0**（Python 3.12.16，项目虚拟环境 `.venv-statspai`）实际跑出，MCP 调用参数与返回结果保存在 `mcp/` 下，可逐条复核。

## 0. 交付清单

| 交付项 | 文件 | 状态 |
|---|---|---|
| `opencode mcp list` 输出（连接成功） | [`mcp/01-mcp-list.txt`](mcp/01-mcp-list.txt) | ✅ `✓ statspai connected` |
| Card 1995 锚定验证对话（含对照基准值的核实） | [`mcp/02-card1995.json`](mcp/02-card1995.json) · 本报告 §2 | ✅ educ=0.1323 / F=16.72 / N=3010 |
| 审计链路对话（audit） | [`mcp/03-audit.json`](mcp/03-audit.json) · 本报告 §3 | ✅ weak-IV 通过 + Anderson-Rubin 补算 |
| 个人数据 detect/recommend 与 from_stata 对话 | [`mcp/04-personal.json`](mcp/04-personal.json) · 本报告 §4 | ✅ 3 条 Stata 命令 + 面板识别/推荐 |
| 出版级表格导出（路径 A） | [预览](outputs/card1995_regtable.md) · [Word](outputs/card1995_regtable.docx) · [Excel](outputs/card1995_regtable.xlsx) | ✅ |
| 独立核实（不依赖 StatsPAI 估计器） | [`outputs/verify-independent.txt`](outputs/verify-independent.txt) | ✅ 最大绝对差 1.44e-12 |

> 说明：第 4 项的个人数据中，`from_stata` 用的是 W5 开题的真实研究设计（政策组合 → 企业能源创新）；`detect_design / recommend` 因仓库里没有真实企业面板，使用了一份**明确标注为模拟占位**的小样本面板 `data/sim_energy_firms.csv` 来演示流程，替换为真实数据后命令不变。

---

## 1. 安装与注册 MCP

### 1.1 环境

```powershell
# 项目根目录新建独立虚拟环境（不污染 .venv-zotero-mcp）
python -m venv .venv-statspai
.\.venv-statspai\Scripts\python.exe -m pip install statspai
# 验证
.\.venv-statspai\Scripts\python.exe -c "import statspai; print(statspai.__version__)"
# -> statspai 1.53.0
```

### 1.2 注册（写 `opencode.jsonc`，路径 B）

```jsonc
"statspai": {
  "type": "local",
  "command": [
    "USER_HOME\\Documents\\ChatGPT\\大模型应用课程\\.venv-statspai\\Scripts\\python.exe",
    "-m",
    "statspai.agent.mcp_server"
  ]
}
```

**为什么用解释器绝对路径**：`command` 若写裸的 `statspai-mcp`，客户端会沿 `PATH` 找到"随便哪个"环境里的 StatsPAI，可能是别的项目装的旧版；绝对路径钉死"运行的就是刚装好的这个解释器里的那一版"。`-m statspai.agent.mcp_server` 再把它绑定到该解释器，等价于 `statspai-mcp` 但不受 PATH 影响。

### 1.3 验证连接

```text
T  MCP Servers
|
•  ✓ statspai connected
|      USER_HOME\...\.venv-statspai\Scripts\python.exe -m statspai.agent.mcp_server
|
—  1 server(s)
```

（完整原始输出见 `mcp/01-mcp-list.txt`。）

---

## 2. Card (1995) 锚定验证对话记录

下文按任务整理为问答，提问为任务摘要。实际调用顺序、参数与返回值见 [Card 调用记录](mcp/02-card1995.json)。

### 2.1 先看数据，再谈模型

> **我**：用 StatsPAI 加载 Card (1995)（内置名 `card_1995`），`describe_data` 给我数据画像；再单独报告 `nearc4==1` 与 `nearc4==0` 两组的 educ 均值。

```
调用 load_data(dataset="card_1995")
返回：data_id=d_5a55326a，3010 行 × 9 列，缺失 {}，simulated:false
调用 describe_data(data_id=d_5a55326a)
```

| 检查项 | 实际结果 | 对建模的影响 |
|---|---|---|
| 规模 | 3,010 × 9 | 与 Card (1995) NLSYM 原文样本量一致 |
| 真实性 | `data_provenance.root.simulated = false` | 真数据，非模拟副本 |
| 缺失 | 全部 0 | 无需插补，`missing='drop'` 不会丢样本 |
| 类型 | `lwage` float；`educ` 1–18；`exper` 0–23；`expersq`=exper² | 工资已取对数、经验平方项已显式建模 |
| 虚拟变量 | `black/south/smsa/nearc4/nearc2` 均 0/1 | 编码干净，无需清洗 |

数值摘要（`describe_data` 的 `numeric_summary`）：`lwage` 均值 **6.2618**（e^6.26≈524 美分≈$5.24/时，1976 年价），`educ` 均值 **13.2635**（sd 2.677），`exper` 均值 **8.8561**，`black` 占比 **23.36%**。

> **至少要说出一个影响建模的发现**：`lwage` 是**对数**工资、`expersq` 已作为独立平方项存在——所以回归里不能再对 `wage` 取一次对数，也不能省掉 `expersq`，否则经验回报会被错误设定为线性。

### 2.2 工具变量的"第一阶段直觉"（分组）

```
调用 transform_data(data_id=d_5a55326a, operations=[{op:"query", expr:"nearc4 == 1"}])
调用 describe_data(...)   # nearc4 == 1
调用 transform_data(..., expr:"nearc4 == 0")
调用 describe_data(...)   # nearc4 == 0
```

| | n | educ 均值 | lwage 均值 | exper 均值 | black 占比 |
|---|---|---|---|---|---|
| nearc4 = 1 | 2,053 | **13.527** | 6.3114 | 8.6819 | 21.19% |
| nearc4 = 0 | 957 | **12.698** | 6.1555 | 9.2299 | 28.00% |
| 差 | | **+0.829 年** | +0.156 | −0.548 | −6.81pp |

三点读法：① **相关性**有直觉证据（近大学组多读约 0.83 年）；② **不平衡预警**——两组在 `black`、`exper` 上也不同，说明 nearc4 未必"随机分配"，这是排除性约束受威胁的信号；③ 变量角色是在建模前就说清的（对数工资、经验平方）。

### 2.3 跑 2SLS

> **我**：数据已检查。现在做 2SLS：`lwage` 对 `educ`，`educ` 用 `nearc4` 做工具，控制 `exper, expersq, black, south, smsa`，报告第一阶段 F。

```
调用 ivreg(formula="lwage ~ (educ ~ nearc4) + exper + expersq + black + south + smsa",
           data_id=d_5a55326a, as_handle=true)
```

| 指标 | 数值 |
|---|---|
| **educ 系数（LATE）** | **0.132289** |
| SE | 0.049233 |
| 95% CI（常规） | [0.03575, 0.22882] |
| **第一阶段 F（educ，nearc4）** | **16.7176** |
| Partial R² | 0.005536 |
| KP rk Wald F / Olea-Pflueger 有效 F | 16.7176 / 16.7176 |
| N | 3,010 |
| result_id | `r_fab3299e` |

### 2.4 对照基准值 + 两种独立核实

**核对课堂基准。** 我先核对样本量、控制变量和工具变量，再将 MCP 的结果按课堂精度四舍五入。

| 指标 | 课堂基准 | MCP 返回值 | 核对结果 |
|---|---:|---:|---|
| 教育年限系数 | 0.1323 | 0.13228884 | 一致 |
| 标准误 | 0.0492 | 0.04923324 | 一致 |
| 第一阶段 F | 16.72 | 16.717591 | 一致 |
| 样本量 | 3,010 | 3,010 | 一致 |

**追问：不用 StatsPAI 的估计器，能否复现 0.1323？**

1. 用 NumPy 构造包含常数项和五个控制变量的工具矩阵，按投影公式和两步法分别计算，均得到 0.132289。
2. 用 `linearmodels.iv.IV2SLS` 在相同样本上独立拟合，以 `nearc4` 作为 `educ` 的工具，得到 0.132288840000。

[复算脚本](scripts/verify_independent.py) 直接读取 MCP 日志中的未舍入系数。三次计算与该值的最大绝对差为 **1.44 × 10⁻¹²**，通过 10⁻⁹ 的误差检查，详见[运行输出](outputs/verify-independent.txt)。OLS 得到的 0.074009 仅供比较估计方法。

---

## 3. 审计链路：从"跑出数"到审稿人姿态

`ivreg` 用 `as_handle=true` 拿到 `result_id`，后续审计都挂在它上面。

> **我**：对刚才的 IV 结果跑 `audit_result`，列出文献要求的检查，缺什么告诉我；再跑 Anderson-Rubin 弱工具稳健检验。

### 3.1 审计结果

[Card 会话](mcp/02-card1995.json) 对 `r_fab3299e` 做了首次审计。[补算会话](mcp/03-audit.json) 重新拟合同一模型，对新结果 `r_2c5fbee9` 审计后调用两项 AR 检验。两个会话的教育年限系数相同。

```json
{
  "method": "IV-2SLS",
  "verdict": {
    "action": "report_adjusted",
    "estimate": 0.13228884,
    "ci": [0.03840, 0.26118],
    "ci_method": "anderson_rubin",
    "reason": "first-stage F = 16.7 is below 104.7: the Wald interval with the 1.96 critical value under-covers (Lee, McCrary, Moreira and Porter 2022)."
  },
  "summary": {"passed": 1, "failed": 0, "missing": 1, "not_applicable": 1, "n_total": 2}
}
```

| 检查项 | 状态 | 含义 |
|---|---|---|
| `weak_instrument` | **passed**（F=16.72 > 10） | 过"强工具"经验门槛，但只是筛子，不是有效性证明 |
| `overid_test` | **not_applicable**（reason: just-identified; no restriction to test） | 恰好识别，没有多余约束可检；**不计入分母** |
| `anderson_rubin_ci` | **missing**（suggest_function=`sp.anderson_rubin_ci`） | 该跑还没跑（对应 lab 里说的 `not_run`） |

> 关键：**诊断通过 ≠ 假设成立**。这里 F 虽过 10，但 audit 仍把结论改为 `report_adjusted`，因为 F=16.7 远低于 104.7，常规 Wald 区间会**覆盖不足**——这正是要补 Anderson-Rubin 的原因。

### 3.2 补算 Anderson-Rubin（弱工具稳健）

`anderson_rubin_test` 不是独立 MCP 工具，用 `call_function`（约 1200 个已注册函数的逃生舱）调用：

```text
call_function(function="anderson_rubin_test", data_id=..., arguments={
  y:"lwage", endog:"educ", instruments:["nearc4"], exog:[exper,expersq,black,south,smsa]})

→ ar_stat=6.8811, ar_df=[1,3003], ar_pvalue=0.00876,
  ar_ci=[0.03840, 0.26118], effective_F=17.51, strength="Moderate (10≤F_eff<23.1)"
  LMMP tF 临界值 2.72（vs 朴素 1.96）

call_function(function="anderson_rubin_ci", ...)
→ 95% AR 置信集 [0.03840, 0.26118]，连通、非空、有界
```

**读法**：AR 区间 `[0.0384, 0.2612]` 比常规 Wald 区间 `[0.0358, 0.2288]` **更宽**且右端更高——这就是 F 不够大时常规区间"过度自信"的具体表现；同时 AR 区间仍**不含 0**（p=0.0088），结论依然显著，但效应大小要按 AR 口径报告。

### 3.3 `data_provenance` 与 `replay`（可审计性）

```text
data_provenance.root = sp.load_dataset('card_1995')  / simulated:false / statspai_version:1.53.0
data_provenance.lineage = [load_data(d_5a55326a), ...]  # 数据变换链
replay = "sp.ivreg(data=data, formula='lwage ~ (educ ~ nearc4) + exper + expersq + black + south + smsa')"
replay_completeness = {level:"session_replayable", ...}
```

二者对应科研**可复现/可审计**要求：`data_provenance` 记录"数据从哪来、经过哪些变换、是不是模拟、哪一版软件"；`replay` 给出"重跑这段分析的精确调用"。本次 `result_card.evidence` 中，配置状态为 `covered`，点估计和标准误有参考结果可核对。覆盖率、诊断和联合检验标为 `not_covered`，不能据此推断工具变量有效。

---

## 4. 换成自己的数据（个人实证入口）

本项按讲义第 6 节选择 `from_stata` 路径，提交[三次命令翻译记录](mcp/04-personal.json)。第 4.2 节另用模拟数据演示推荐流程。以下未估计真实企业的政策效应。

研究设计沿用 W5 开题：**能源转型政策组合 → 企业能源创新**（高耗能企业面板）。

### 4.1 从 Stata 迁移（`from_stata`，Tier-1 命令）

> **我**：把下面三条 Stata 命令翻译成 StatsPAI 调用。

```text
输入  reghdfe ln_energy_patent policy_mix size age roa lev, absorb(firm_id year) cluster(firm_id)
→ hdfe_ols("ln_energy_patent ~ policy_mix + size + age + roa + lev | firm_id + year", cluster="firm_id")

输入  ivreg2 ln_energy_patent size age roa lev (policy_mix = iv_instrument), cluster(firm_id)
→ iv("ln_energy_patent ~ size + age + roa + lev + (policy_mix ~ iv_instrument)", cluster="firm_id")

输入  csdid ln_energy_patent size age roa lev, ivar(firm_id) time(year) gvar(first_treat)
→ callaway_santanna(y="ln_energy_patent", i="firm_id", t="year", g="first_treat",
                    x=[size,age,roa,lev], estimator="dr", base_period="varying")
```

三条都 `ok:true, complete:true`，并附 `python_code` 与 `semantics/notes`（如 ivreg2 自动映射 `cluster`、csdid 写出默认参数）。翻译不出时它会给近似建议而非瞎猜。

### 4.2 从设计出发（`detect_design` + `recommend`）

> **我**：这是企业面板数据，先用 `detect_design` 识别设计、`recommend` 推荐估计器。

```text
load_data(data_path="data/sim_energy_firms.csv") → data_id=d_f1837ca4，2160 行 × 9 列
detect_design(id_col_hint="firm_id", time_col_hint="year")
→ design="panel", confidence=1.0, unit=firm_id, time=year,
  n_units=180, n_periods=12, is_balanced=true

recommend(y="ln_energy_patent", treatment="policy_mix", id="firm_id", time="year",
          covariates=[size,age,roa,lev])
→ 首选 "Panel FE (within estimator)"（sp.panel method='fe'），
  理由 "Controls for time-invariant unobservables"，
  前提 "Strict exogeneity / No time-varying confounders"；次选 Mundlak CRE 等
```

> 注：`sim_energy_firms.csv` 是**模拟占位数据**（180 家 × 12 年），仅用于演示识别/推荐流程；换成真实企业面板后命令与判断逻辑不变。

---

## 5. 路径 A：`sp.regtable()` 导出出版级表格

Lab 提醒：当前版本 MCP 的 `result_id` **不能**直接链给 `sp.regtable`，必须在**同一 Python 脚本里 fit 后立刻导出**（`scripts/export_regtable.py`）。

```text
**Card (1995) 教育回报：OLS vs 2SLS**

| | OLS | 2SLS (工具: nearc4) |
|---|---:|---:|
| 受教育年限 (educ) | 0.0740*** | 0.1323*** |
| | (0.0035) | (0.0492) |
| 工作经验 (exper) | 0.0836*** | 0.1075*** |
| | (0.0066) | (0.0213) |
| 黑人 (black) | -0.190*** | -0.131** |
| 南部 (south) | -0.125*** | -0.105*** |
| 大都会区 (smsa) | 0.161*** | 0.131*** |
| First-stage F |  | 16.72 |
| N | 3,010 | 3,010 |
```

导出物（`outputs/`）：`card1995_regtable.md`（预览）、`.docx`（Word 投稿/批注）、`.xlsx`（Excel 复核/共享数据）、`.tex` 可另存（LaTeX 排版进论文）。**三者用途**：Word 便于导师批注与期刊初投，Excel 便于合作者核对数字，LaTeX 便于定制化排版与公式统一。

---

## 6. 验收检查点自测答案

1. **路径 A vs 路径 B**：A 是 agent 写 `sp.ivreg(...)` 代码并执行，适合复杂自定义、非标准流程、需与 pandas 深度交互；B 是 agent 通过 MCP 调 `tools.statspai.ivreg`，适合标准估计 + 审计，输出结构化 JSON、带 provenance，能保留调用参数和结果供核查。
2. **为什么绝对路径**：裸命令会沿 PATH 命中任意环境里的旧版 StatsPAI；绝对路径锁死"刚装好的这个解释器/这一版"，且不受中文/空格路径影响（用 `command` 数组写法）。
3. **两种独立核实 0.1323**：固定同一数据和模型，用 NumPy 手算 2SLS，再用 linearmodels 独立拟合。两者均与 MCP 记录一致，见 §2.4。

4. **`describe_data` 的一个建模发现**：`lwage` 已是对数、`expersq` 已显式存在——因此不能再取对数、也不能省略平方项，否则函数形式设错。
5. **如何判断个人研究中的内生性？** 若解释变量与回归误差项相关，就存在内生性。第一问，谁决定政策组合强度 `policy_mix`？地方政府可能根据当地企业原有的创新能力配置支持政策。第二问，这种能力是否也影响能源专利产出？若研发能力随时间变化，同时影响政策配置与专利申请，企业和年份固定效应仍可能遗漏它。因此要核查政策制定依据及政策前创新趋势，不能直接把相关性解释为因果效应。

6. **IV 两个及格条件**：相关性（可检验，第一阶段 F）；排除性/外生性（**不可直接检验**，只能论证）。恰好识别时过度识别 J 检验也无从谈起。
7. **为政策组合选择工具变量**。以“上级政策试点资格”为待核查的候选工具，逐项判断。
   - **相关性**：检查资格是否改变当地政策组合强度，报告第一阶段系数和 F 值。
   - **排除性**：若试点还直接带来未计入政策组合的研发经费，资格就可能直接影响专利产出。
   - **外生性**：查阅遴选条件，确认既有创新优势是否影响入选机会。
   - **可行性与可信度**：核对官方名单、实施时间和企业所在地能否匹配，并说明资格如何分配。
   - **单调性**：若要解释局部平均处理效应，需论证获得资格不会使部分地区反向削弱政策支持。

   配套资金越多，试点越可能改变政策强度，也越可能通过其他渠道影响创新。上述条件尚未验证，§4 的 `iv_instrument` 仅为命令翻译占位符。

8. **`data_provenance` / `replay`**：对应"可审计/可复现"要求——前者记录数据来源、变换链、是否模拟、软件版本；后者给出精确重跑调用。
9. **`sp.regtable()` 导出**：Word（批注/初投）、Excel（核对/共享）、LaTeX（排版）。当前 MCP 的 `result_id` 不能链给 `regtable`，须同一脚本内 fit 后导出。
10. **`not_applicable` vs `not_run`**：前者是该设计下**根本不存在**的检验（带 `reason`，不计入 `n_total`，如恰好识别的过度识别检验）；后者是"**该跑还没跑**"（本次 MCP 显示为 `missing` 并给 `suggest_function`，如 Anderson-Rubin）。

---

## 7. 文件与复现

```text
W6_StatsPAI接入与实证分析/
├─ README.md                     # 本索引
├─ lab.md                        # 本报告
├─ mcp/
│  ├─ 01-mcp-list.txt            # opencode mcp list 原始输出
│  ├─ 02-card1995.json           # Card 锚定验证MCP 调用记录
│  ├─ 03-audit.json              # audit + Anderson-Rubin 原始对话
│  ├─ 04-personal.json           # from_stata + detect/recommend 原始对话
│  ├─ tools-list.json            # 45 个 MCP 工具清单
│  └─ probe-*.json               # 探测/describe_function 片段
├─ data/sim_energy_firms.csv     # 模拟占位面板（仅演示流程）
├─ outputs/
│  ├─ card1995_regtable.md/.docx/.xlsx
│  └─ verify-independent.txt     # NumPy 与 linearmodels 独立复算
└─ scripts/
   ├─ mcp_session.py             # 极简 stdio MCP 客户端
   ├─ card1995_flow.py           # §2 复现
   ├─ audit_flow.py              # §3 复现
   ├─ personal_flow.py           # §4 复现
   ├─ make_demo_data.py          # 生成模拟占位数据
   ├─ export_regtable.py         # §5 路径 A 导出
   └─ verify_independent.py      # §2.4 独立核实
```

复现（项目根目录，PowerShell）：

```powershell
$py = ".\.venv-statspai\Scripts\python.exe"
& $py "W6_StatsPAI接入与实证分析\scripts\card1995_flow.py"
& $py "W6_StatsPAI接入与实证分析\scripts\audit_flow.py"
& $py "W6_StatsPAI接入与实证分析\scripts\personal_flow.py"
& $py "W6_StatsPAI接入与实证分析\scripts\verify_independent.py"
& $py "W6_StatsPAI接入与实证分析\scripts\export_regtable.py"
```

引用软件（论文中）：

> Wang, B. & Rozelle, S. (2026). StatsPAI: A Unified, Agent-Native Python Toolkit for Causal Inference and Applied Econometrics. *Journal of Open Source Software*, 11(125), 10604. https://doi.org/10.21105/joss.10604
