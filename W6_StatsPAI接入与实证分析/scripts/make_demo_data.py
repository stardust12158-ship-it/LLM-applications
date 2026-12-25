"""Generate a SMALL, clearly-simulated firm panel only to demonstrate the
StatsPAI `detect_design` / `recommend` workflow. It is a placeholder for the
student's real high-energy-consumption firm data (W5 topic), NOT real data.
"""
import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

rng = np.random.default_rng(20261216)
n_firms, years = 180, list(range(2011, 2023))
firm_fe = rng.normal(0, 0.4, n_firms)
rows = []
for i in range(n_firms):
    size0 = rng.normal(9.0, 1.1)
    age0 = rng.integers(3, 40)
    roa0 = rng.normal(0.05, 0.04)
    lev0 = rng.normal(0.45, 0.15)
    for t, year in enumerate(years):
        post = 1 if year >= 2016 else 0
        policy_mix = np.clip(0.35 + 0.25 * post + rng.normal(0, 0.12), 0, 1)
        size = size0 + 0.03 * t + rng.normal(0, 0.08)
        age = age0 + t
        roa = roa0 + rng.normal(0, 0.02)
        lev = np.clip(lev0 + rng.normal(0, 0.05), 0.05, 0.95)
        ln_energy_patent = (
            0.6
            + 0.8 * policy_mix
            + 0.35 * size
            - 0.01 * age
            + 0.5 * roa
            - 0.2 * lev
            + firm_fe[i]
            + 0.05 * t
            + rng.normal(0, 0.3)
        )
        rows.append(
            {
                "firm_id": f"F{i:03d}",
                "year": year,
                "policy_mix": round(float(policy_mix), 4),
                "ln_energy_patent": round(float(ln_energy_patent), 4),
                "size": round(float(size), 4),
                "age": int(age),
                "roa": round(float(roa), 4),
                "lev": round(float(lev), 4),
                "post": post,
            }
        )

df = pd.DataFrame(rows)
out = os.path.join(DATA, "sim_energy_firms.csv")
df.to_csv(out, index=False, encoding="utf-8")
print("wrote", out, df.shape)
