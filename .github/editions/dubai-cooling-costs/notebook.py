# %% [markdown]
# # Dubai cooling costs: starter notebook
#
# What air conditioning adds to a Dubai home's electricity bill, month by month: results of an open model.
# Made by [Taza](https://taza.ae/).
#
# GitHub (model, calculator, method): [taza-ae/dubai-cooling-costs](https://github.com/taza-ae/dubai-cooling-costs) ·
# Map of Dubai homes: [taza.ae](https://taza.ae/)
#
# *A model with stated assumptions, not metered bills.*

# %%
import glob

import matplotlib.pyplot as plt
import pandas as pd

RELEASE = "v1.0.0"
RAW = f"https://raw.githubusercontent.com/taza-ae/dubai-cooling-costs/{RELEASE}"


def find(name, folder="data/"):
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    return hits[0] if hits else f"{RAW}/{folder}{name}"


annual = pd.read_csv(find("model_annual.csv"))
monthly = pd.read_csv(find("model_monthly.csv"))
annual[(annual.envelope == "current_rules") & (annual.thermostat_c == 24) & (annual.case == "central")]

# %% [markdown]
# ## A one-bedroom flat through the year
# Bars: the typical case. Whiskers: careful home to leaky, hot home.

# %%
flat = monthly[(monthly.home == "flat_1br") & (monthly.envelope == "current_rules") & (monthly.thermostat_c == 24)]
wide = flat.pivot(index="month", columns="case", values="bill_aed")
cool = flat[flat.case == "central"].set_index("month").cooling_cost_aed
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.bar(wide.index, wide.central - cool, color="#b9c8d6", label="Everything else")
ax.bar(wide.index, cool, bottom=wide.central - cool, color="#1c8fb8", label="Cooling")
ax.vlines(wide.index, wide.low, wide.high, color="#0f2742", linewidth=1.2)
ax.set_xticks(range(1, 13))
ax.set_ylabel("AED a month")
ax.legend(frameon=False)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.set_title("Source: Taza (https://taza.ae), dubai-cooling-costs", fontsize=9, loc="left")
plt.tight_layout()
plt.show()

# %% [markdown]
# ## What a degree on the thermostat is worth

# %%
t = annual[(annual.envelope == "current_rules") & (annual.case == "central")].pivot(index="thermostat_c", columns="home", values="cooling_cost_aed")
t

# %% [markdown]
# Credit: **Source: Taza (https://taza.ae), dubai-cooling-costs**
