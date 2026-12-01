"""
S.SensitivityClosedLoop.py
Metrics: the planned test without the participants who used hybrid
closed-loop systems, for the values quoted in the Discussion.

Created: December 2026
Author:  mbaxdg6 (Daniel Gasca Garcia)

What it does
    Per day, removes the closed-loop participants and repeats the planned
    test of S.PowerAnalysisTest.py: one-tailed paired t test on the SD of the
    simulated glucose before and after the recommended basal.

Inputs
    globals.path4
    results/metrics/tables/metrics_by_participant.csv   (S.CollectScenarioResults.py)

Output
    results/metrics/tables/SensitivityClosedLoop.csv
"""

import os

import pandas as pd
from scipy import stats

import globals

CLOSED_LOOP = ["2301", "2307", "2308", "2309"]   # hybrid closed-loop during the period analysed
TABLES = globals.path4

m = pd.read_csv(os.path.join(TABLES, "metrics_by_participant.csv"), dtype={"ID": str})
m = m[~m["ID"].isin(CLOSED_LOOP)]

rows = []
for day, d in m.groupby("Day"):
    before, after = d["STD_1_mmolL"], d["STD_2_mmolL"]
    red = before - after
    n = len(red)
    t = stats.ttest_rel(before, after, alternative="greater")
    lo, hi = stats.t.interval(0.95, n - 1, loc=red.mean(), scale=red.std(ddof=1) / n ** 0.5)
    rows.append({"Day": day, "n": n, "reduction_mean": red.mean(),
                 "CI95_low": lo, "CI95_high": hi, "t": t.statistic, "df": n - 1,
                 "p_one_tailed": t.pvalue, "dz": red.mean() / red.std(ddof=1),
                 "lower_SD": int((red > 0).sum()), "I_above_1": int((d["Composite_Index"] > 1).sum())})

r = pd.DataFrame(rows)
r.to_csv(os.path.join(TABLES, "SensitivityClosedLoop.csv"), index=False)
print(r.round(3).to_string(index=False))
