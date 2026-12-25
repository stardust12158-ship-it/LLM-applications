"""Check the saved MCP estimate using NumPy and linearmodels."""
import json
from pathlib import Path

import numpy as np
import statspai as sp
from linearmodels.iv import IV2SLS

log = Path(__file__).resolve().parents[1] / "mcp" / "02-card1995.json"
calls = json.loads(log.read_text(encoding="utf-8"))["exchanges"]
target = next(c["response"]["estimate"] for c in calls if c["tool"] == "ivreg")
df = sp.load_dataset("card_1995")

y = df["lwage"].to_numpy(float)
educ = df["educ"].to_numpy(float)
nearc4 = df["nearc4"].to_numpy(float)
controls = df[["exper", "expersq", "black", "south", "smsa"]].to_numpy(float)
ones = np.ones((len(df), 1))

X = np.column_stack([ones, educ, controls])
Z = np.column_stack([ones, nearc4, controls])

# OLS
b_ols = np.linalg.solve(X.T @ X, X.T @ y)

# 2SLS via the projection formula  b = (X' Pz X)^-1 X' Pz y
ZtZ_inv = np.linalg.inv(Z.T @ Z)
Pz = Z @ ZtZ_inv @ Z.T
b_2sls = np.linalg.solve(X.T @ Pz @ X, X.T @ Pz @ y)


def ols_by_hand(A, v):
    return np.linalg.lstsq(A, v, rcond=None)[0]


# Two-step 2SLS as a second, structural cross-check
educ_hat = Z @ ols_by_hand(Z, educ)
X2 = np.column_stack([ones, educ_hat, controls])
b_two_step = ols_by_hand(X2, y)

print("OLS  educ coef      =", round(float(b_ols[1]), 6))
print("2SLS educ (projection) =", round(float(b_2sls[1]), 6))
print("2SLS educ (two-step)   =", round(float(b_two_step[1]), 6))
model = IV2SLS.from_formula(
    "lwage ~ 1 + exper + expersq + black + south + smsa + [educ ~ nearc4]", df
).fit()
estimates = np.array([b_2sls[1], b_two_step[1], model.params["educ"]])
print("linearmodels educ      =", f"{estimates[2]:.12f}")
print("MCP ivreg educ         =", f"{target:.12f}")
print("max abs deviation      =", f"{max(abs(estimates - target)):.2e}")
np.testing.assert_allclose(estimates, target, rtol=0, atol=1e-9)
assert round(target, 4) == 0.1323
