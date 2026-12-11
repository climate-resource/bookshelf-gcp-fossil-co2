# %% [markdown]
# # Global Carbon Budget: global sources and sinks
#
# The recipe in `bookshelf-gcb-global-budget.yaml` names the version, the licence,
# the discovery metadata and the input workbook.
# This file reads the workbook's "Global Carbon Budget" sheet into one wide timeseries.

# %%
import bookshelf
import pandas as pd

# %%
build = bookshelf.setup()

# %% [markdown]
# # Fetch

# %%
budget = build.use("budget")
sheet = pd.read_excel(budget.path, sheet_name="Global Carbon Budget", header=None)
sheet.head()

# %% [markdown]
# # Process

# %%
VARIABLES = {
    "fossil emissions excluding carbonation": "Emissions|CO2|Fossil",
    "land-use change emissions": "Emissions|CO2|Land-Use Change",
    "atmospheric growth": "Atmospheric Growth|CO2",
    "ocean sink": "Sink|CO2|Ocean",
    "land sink": "Sink|CO2|Land",
    "cement carbonation sink": "Sink|CO2|Cement Carbonation",
    "budget imbalance": "Budget Imbalance|CO2",
}
UNIT = "GtC/yr"

# The notes above the table vary in length between releases.
header_row = sheet.index[sheet[0] == "Year"][0]
table = sheet.iloc[header_row + 1 :].copy()
table.columns = sheet.iloc[header_row]
table = table.loc[:, table.columns.notna()]
table = table[pd.to_numeric(table["Year"], errors="coerce").notna()]
table["Year"] = table["Year"].astype(int)

missing = set(VARIABLES) - set(table.columns)
# The error names the upstream columns that are missing.
if missing:
    raise ValueError(sorted(missing))

values = table.set_index("Year")[list(VARIABLES)].astype(float)

# %%
# Upstream defines the imbalance as emissions minus the sinks, so this sum vanishes.
TOLERANCE_GTC = 1e-6

residual = (
    values["fossil emissions excluding carbonation"]
    + values["land-use change emissions"]
    - values["atmospheric growth"]
    - values["ocean sink"]
    - values["land sink"]
    - values["cement carbonation sink"]
    - values["budget imbalance"]
)
# The error carries the worst residual of the budget identity, in GtC/yr.
if (residual.abs() > TOLERANCE_GTC).any():
    raise ValueError(residual.abs().max())

# %%
global_budget = (
    values.rename(columns=VARIABLES)
    .T.rename_axis("variable")
    .reset_index()
    .assign(region="World", unit=UNIT)
)
global_budget.columns = [str(column) for column in global_budget.columns]
global_budget = global_budget[
    ["region", "variable", "unit", *[c for c in global_budget.columns if c.isdigit()]]
]
global_budget

# %% [markdown]
# # Publish

# %%
build.book.write(
    "global_budget",
    global_budget,
    type="timeseries",
    used=[budget],
    description="Global CO2 sources, sinks and budget imbalance, in GtC per year.",
    license="CC-BY-4.0",
    license_url="https://creativecommons.org/licenses/by/4.0/",
)
build.book.publish()
