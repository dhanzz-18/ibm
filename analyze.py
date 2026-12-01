# Key risk factors: km_since_service (61% gap) and avg_daily_km (22% gap) best separate breakdown cars from healthy ones.
# age_years, odometer_km, and load_factor show <1-19% gaps — the data says they do not reliably predict failure.

import pandas as pd

# ---------------------------------------------------------------------------
# STEP 1 — Load the data and compare groups column by column
# ---------------------------------------------------------------------------
# Plain words: we split the fleet into two buckets — cars that broke down (broke_down=1)
# and cars that did not (broke_down=0) — then look at the mean of every numeric column in
# each bucket.  A big gap between the two means tells us that column is a useful signal;
# a tiny gap means it carries no information worth using.

df = pd.read_csv("fleet_history.csv")

feature_cols = ["odometer_km", "km_since_service", "avg_daily_km", "load_factor", "age_years"]

groups = df.groupby("broke_down")[feature_cols].mean()
print("=== Group means (0 = healthy, 1 = broke down) ===")
print(groups.round(1).to_string())
print()

# Calculate the absolute % gap between the two group means for each column.
# A larger gap = stronger separation.
mean_ok   = groups.loc[0]
mean_fail = groups.loc[1]
gap_pct = ((mean_fail - mean_ok) / mean_ok * 100).abs().rename("gap_%")

print("=== Gap between groups (%) — higher = stronger signal ===")
print(gap_pct.sort_values(ascending=False).round(1).to_string())
print()

# Decision rule: columns with a gap > 20 % are considered "separating".
# Everything below that threshold is treated as noise for this dataset.
THRESHOLD = 20.0
separating = gap_pct[gap_pct >= THRESHOLD].index.tolist()
ignored    = gap_pct[gap_pct <  THRESHOLD].index.tolist()

print(f"Columns that DO separate the groups (gap >= {THRESHOLD}%): {separating}")
print(f"Columns that do NOT separate the groups:                    {ignored}")
print()

# ---------------------------------------------------------------------------
# STEP 2 — Build a simple 0-to-100 risk score
# ---------------------------------------------------------------------------
# Plain words: for each "separating" column we min-max scale it so the worst
# car in the fleet scores 1.0 and the best scores 0.0 on that feature.
# We then average those scaled values and multiply by 100 to land on a
# 0-to-100 integer.  No black box — every part of the calculation is visible.

if not separating:
    raise RuntimeError("No separating columns found — check the threshold.")

scored = df[["car_id"]].copy()

scaled_parts = []
for col in separating:
    col_min = df[col].min()
    col_max = df[col].max()
    if col_max == col_min:          # constant column — skip to avoid /0
        continue
    scaled = (df[col] - col_min) / (col_max - col_min)
    scaled_parts.append(scaled)

# Average the scaled columns, then convert to 0-100 integer
scored["risk_score"] = (
    pd.concat(scaled_parts, axis=1).mean(axis=1) * 100
).round(0).astype(int)

# ---------------------------------------------------------------------------
# STEP 3 — Rank by risk and print the top 10
# ---------------------------------------------------------------------------
# Plain words: sort descending so the most at-risk car is first; keep the
# actual broke_down label alongside so we can sanity-check that high-scored
# cars really do tend to be the ones that failed.

top10 = (
    scored
    .merge(df[["car_id", "broke_down"] + separating], on="car_id")
    .sort_values("risk_score", ascending=False)
    .head(10)
    .reset_index(drop=True)
)
top10.index += 1   # rank starts at 1

print("=== Top 10 highest-risk cars ===")
print(top10.to_string())
print()

# Quick sanity check: what fraction of the top-10 actually broke down?
hit_rate = top10["broke_down"].mean()
print(f"Actual breakdown rate in top-10:  {hit_rate:.0%}")
fleet_rate = df["broke_down"].mean()
print(f"Actual breakdown rate fleet-wide: {fleet_rate:.0%}")
print(f"(A good score lifts the rate above the fleet baseline.)")
