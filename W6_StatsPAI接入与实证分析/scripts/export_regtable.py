"""Path A: fit in Python and export a publication table with sp.regtable().

The lab warns that the MCP `result_id` cannot be chained into sp.regtable,
so the table must be built in the same Python process as the fits.
"""
import os

import statspai as sp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs")
os.makedirs(OUT, exist_ok=True)

df = sp.load_dataset("card_1995")

ols = sp.regress("lwage ~ educ + exper + expersq + black + south + smsa", df)
iv = sp.ivreg("lwage ~ (educ ~ nearc4) + exper + expersq + black + south + smsa", df)

coef_labels = {
    "educ": "受教育年限 (educ)",
    "exper": "工作经验 (exper)",
    "expersq": "经验平方 (expersq)",
    "black": "黑人 (black)",
    "south": "南部 (south)",
    "smsa": "大都会区 (smsa)",
}
common = dict(
    model_labels=["OLS", "2SLS (工具: nearc4)"],
    coef_labels=coef_labels,
    keep=["educ", "exper", "expersq", "black", "south", "smsa"],
    title="Card (1995) 教育回报：OLS vs 2SLS",
    notes=["因变量：lwage（工资对数）", "括号内为标准误；* p<0.1, ** p<0.05, *** p<0.01"],
)

md = sp.regtable(ols, iv, output="markdown", filename=os.path.join(OUT, "card1995_regtable.md"), **common)
sp.regtable(ols, iv, output="word", filename=os.path.join(OUT, "card1995_regtable.docx"), **common)
sp.regtable(ols, iv, output="excel", filename=os.path.join(OUT, "card1995_regtable.xlsx"), **common)

print(md)
print("\n[iv] educ coef =", round(float(iv.params["educ"]), 4), "se =", round(float(iv.std_errors["educ"]), 4))
print("exported ->", OUT)
