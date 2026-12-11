# %% [markdown]
# # GCP fossil CO2 emissions by country
#
# National fossil CO2 emissions from the Global Carbon Project, by fuel,
# in absolute terms and per capita.
#
# The recipe in `bookshelf.yaml` names the version, the licence, the discovery metadata
# and the inputs.
# This file reshapes the two upstream flat CSVs into wide timeseries.

# %%
import bookshelf
import pandas as pd

# %%
build = bookshelf.setup()

# %% [markdown]
# # Fetch

# %%
emissions = build.use("emissions")
per_capita = build.use("per_capita")
emissions_raw = pd.read_csv(emissions.path)
per_capita_raw = pd.read_csv(per_capita.path)
emissions_raw.head()

# %% [markdown]
# # Process

# %%
FUELS = {
    "Total": "Emissions|CO2|Fossil",
    "Coal": "Emissions|CO2|Fossil|Coal",
    "Oil": "Emissions|CO2|Fossil|Oil",
    "Gas": "Emissions|CO2|Fossil|Gas",
    "Cement": "Emissions|CO2|Fossil|Cement",
    "Flaring": "Emissions|CO2|Fossil|Flaring",
    "Other": "Emissions|CO2|Fossil|Other",
}


def to_wide(raw: pd.DataFrame, unit: str) -> pd.DataFrame:
    """Reshape an upstream flat file into one row per region and variable.

    Each year becomes a column.
    """
    # Three historical entries have no ISO3 code.
    # They keep their names, so the countries still sum to WLD.
    region = raw["ISO 3166-1 alpha-3"].fillna(raw["Country"])
    long = (
        raw.assign(region=region)[["region", "Year", *FUELS]]
        .melt(id_vars=["region", "Year"], var_name="variable")
        .dropna(subset=["value"])
        .assign(variable=lambda df: df["variable"].map(FUELS), unit=unit)
    )
    wide = long.pivot(
        index=["region", "variable", "unit"], columns="Year", values="value"
    )
    wide.columns = [str(year) for year in wide.columns]
    return wide.reset_index()


fossil_co2 = to_wide(emissions_raw, "Mt CO2/yr")
fossil_co2_per_capita = to_wide(per_capita_raw, "t CO2/yr/capita")

# %%
# Upstream rounds to six decimal places, so the sum drifts by less than this.
TOLERANCE_MT = 0.01

is_total = fossil_co2["variable"] == "Emissions|CO2|Fossil"
totals = fossil_co2[is_total].set_index("region")
years = [column for column in totals.columns if column.isdigit()]
gap = (totals.loc["WLD", years].fillna(0) - totals.drop(index="WLD")[years].sum()).abs()
# The error carries the worst gap between WLD and the sum of the countries, in Mt CO2.
if (gap > TOLERANCE_MT).any():
    raise ValueError(gap.max())

# %% [markdown]
# # Publish

# %%
LICENCE = {
    "license": "CC-BY-4.0",
    "license_url": "https://creativecommons.org/licenses/by/4.0/",
}

build.book.write(
    "fossil_co2",
    fossil_co2,
    type="timeseries",
    used=[emissions],
    description="Fossil CO2 emissions by country and fuel, in Mt CO2 per year.",
    **LICENCE,
)
build.book.write(
    "fossil_co2_per_capita",
    fossil_co2_per_capita,
    type="timeseries",
    used=[per_capita],
    description="Fossil CO2 emissions per person by country and fuel, in t CO2/yr.",
    **LICENCE,
)
build.book.publish()
