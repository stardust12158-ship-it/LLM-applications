from pathlib import Path
import re

work=Path(__file__).resolve().parent
p=work/"paper-summaries.md"
original=p.read_text(encoding="utf-8-sig")
def replace_entry(s,prefix,value):
    found=re.search(r"(?m)^\*\*"+re.escape(prefix)+r"[^\n]*\n[^\n]+",s)
    assert found,prefix
    return s[:found.start()]+value+s[found.end():]
s=original
s=replace_entry(s,"Liu 等 2026", """**Liu 等 2026**《Characterizing the policy mix and its impact on energy sustainable transformation》
以 16,725 份文本构造目标—工具向量，并把新颖性、互补性和连贯性与 284 个中国城市 2006–2021 年的能效联系。该结果可评估城市层设计特征，项目资金与执行顺序属于另一观察层级。依据正文 §3.2。 [期刊原页](https://www.sciencedirect.com/science/article/pii/S004873332600106X) [正文第 8 页](zotero://open-pdf/library/items/PMBMWG2M?page=8)""")
s=replace_entry(s,"Yu 等 2025", """**Yu 等 2025**《The impact and path of influence of central–local government policy synergy on renewable energy development》
用 2005–2022 年 6,556 份政策文本构造央地协同指标，以固定效应模型分析新能源发电并讨论项目国家补贴规模。研究已将文本与真实补贴规模联系，但项目级排序的验证仍悬而未决。依据期刊摘要及引言。 [期刊原页](https://www.sciencedirect.com/science/article/pii/S0140988325006735)

**Cao 等 2026**《The role of energy laws, green finance, and procurement policy in the energy transition》
用政策文本与公共采购数据比较节能、可再生能源和新能源汽车三个市场，识别采购规模与制度配置的差异。摘要未确认是否对同城同任务的项目逐一匹配。 [期刊摘要](https://www.sciencedirect.com/science/article/pii/S2213138826001074)""")
s=replace_entry(s,"Hu 等 2023", """**Hu 等 2023**《Which combinations of renewable energy policies work better?》
以 7,920 份省级文本，用关联规则和定量模型分析五类政策工具。作者报告规划目标与运营管理存在协同，产业发展与财政支持存在负向交互。本文的结果用于设计比较，所读段落没有项目级效度检验。 [本地第 1 页](zotero://open-pdf/library/items/ZASSSG5M?page=1) [期刊原页](https://doi.org/10.1016/j.eneco.2023.107104)""")
s=replace_entry(s,"Huang 2019", """**Huang 2019**《The verticality of policy mixes for sustainability transitions》
通过山东太阳能热水器产业个案，追踪市、省与中央政策工具的分阶段互动。纵向学习由相对单向转为相互作用。本文处理的是政策学习；财政、行政与社会政治反馈三类没有分别编码。 [期刊原页](https://www.sciencedirect.com/science/article/pii/S0048733319300666) [正文第 10 页](zotero://open-pdf/library/items/XZHAER4X?page=10)""")
s=replace_entry(s,"瑞典生物燃料 2022", """**瑞典生物燃料研究 2023**《Policy mixes and policy feedback》
以瑞典生物燃料产业为情境，按 Edmondson 框架将社会政治、财政和行政反馈分别编码，再通过过程追踪解释政策组合及产业变化。该研究提供经验操作先例。依据 Table 1、方法及讨论。 [期刊正文](https://doi.org/10.1016/j.rser.2022.113098)""")
s=replace_entry(s,"集团泄漏研究 2023", """**集团泄漏研究 2023**《Does China's regional emission trading scheme lead to carbon leakage?》
结合企业登记、试点名单与税务调查，通过集团产权及同业联系观察两端的排放变化。作者报告未纳管关联企业存在泄漏，排放量依据税务能源数据估计。所读摘要和引言主要识别试点 ETS，其他政策用于检验干扰。 [期刊正文](https://www.sciencedirect.com/science/article/pii/S0301421523000666)""")
s=replace_entry(s,"Zhang 与 Almond 2026", """**Zhang 与 Almond 2026**《Too little too late? Nationwide carbon trading in China》
样本为 2019–2023 年 413 家燃煤电厂，排除试点区。作者以卫星影像估算发电与排放，并结合电厂自报排放核对强度。高效率电厂的发电和排放相对增长约 5%，强度差异无明确下降。比较对象为电厂效率组，并未识别第二项政策的叠加。依据摘要和 §3.1–3.3。 [期刊原页](https://www.sciencedirect.com/science/article/pii/S0047272726002343)

**Cheng 等 2026**《Sticks and carrots》
用中国重点大气污染控制区和地方产业扶持构造三重差分，研究组合如何改变境内跨区子公司的设立。实际因变量为子公司数，能衡量配置响应；迁出和承接设施的排放尚未由该指标直接量得。 [期刊正文](https://www.sciencedirect.com/science/article/pii/S1049007826000655)""")
s=replace_entry(s,"Zhou 等 2026", """**Zhou 等 2026**《Can photovoltaic poverty alleviation reduce multidimensional energy poverty?》
用 1,928 县面板与县内首个扶贫电站并网年做分期 DID，研究光伏项目对多维能源贫困的影响。并网时点已有直接观察，审批是否并联、资金是否到账需另立项目记录。依据出版者摘要和样本说明。 [期刊原页](https://www.sciencedirect.com/science/article/pii/S0140988326000137)""")
s=replace_entry(s,"临安 2025", """**临安分布式光伏个案**《Local Adaptive Solar Energy Governance》
据文本和 30 次利益相关者访谈，记录七部门专班把用地核验和接网可行性评估改为并行，以及政策变动前的并网申请上升。审批环节已有真实过程证据。文中未见同批逐项目的到账记录。依据 §3、§5.1、§6.1。 [期刊正文](https://www.mdpi.com/2071-1050/18/1/356)""")
s=replace_entry(s,"知识产权与科技金融 2026", """**知识产权与科技金融双试点 2026**《跨政策工具组合协同推进绿色低碳发展吗？》
用 2008–2021 年 285 个城市的面板，多期 DID 与双重机器学习比较试点联用及次序，作者报告知识产权示范先行表现较好。第二项工具为科技金融，不能替代知识产权与低碳城市试点的比较。依据期刊摘要。 [期刊摘要](https://xbbjb.nau.edu.cn/sjxyxb/article/abstract/20260101009)

**Chen 与 Zhang 2026**《Research on the Impact of the “Dual Pilot” Policy on Corporate Green Technological Innovation》
同一双试点与 2007–2022 年 A 股样本，采用渐进 DID。第 69 页称低碳先行更有效，正文表 1–5 未给专门顺序回归、同等先行时长或统一窗口的比较。 [出版者 PDF](https://fhssjournal.org/index.php/ojs/article/download/528/490)""")
s=s.split("\n## 异常")[0].rstrip()+"""\n\n## 版本与复核记录

- 公开来源按题名及 DOI 校对。Yu 的实际论文为 Energy Economics 108846，Cao 为 Sustainable Energy Technologies and Assessments 104921。保留题录与原页链接。
- Cui 等工作稿与作者主页版本的数字不同，摘要不跨版本合并。
- Yang 与 Tol 的 arXiv 与 Energy Economics 109094 是同一研究，作为一项证据计。
"""
p.write_text(s,encoding="utf-8")
pkt=work/"_publisher_packet.md"
t=pkt.read_text(encoding="utf-8-sig")
for heading,source in [
 ("G-07 Yu 等 2025","Yu 等，The impact and path of influence of central–local government policy synergy on renewable energy development: Evidence from China (https://www.sciencedirect.com/science/article/pii/S0140988325006735)"),
 ("G-07 Cao 等 2026","Cao 等，The role of energy laws, green finance, and procurement policy in the energy transition: assessing three green energy markets (https://www.sciencedirect.com/science/article/pii/S2213138826001074)")]:
 a=t.index("## "+heading)
 b=t.index("- 来源：",a)
 e=t.index("\n",b)
 t=t[:b]+"- 来源："+source+t[e:]
pkt.write_text(t,encoding="utf-8")
print("PASS amended OpenCode notes:",len(re.findall(r"(?m)^\*\*.+\*\*",s)),"papers")
