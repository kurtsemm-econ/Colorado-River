from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd


STORAGE_PATH = Path("/Users/kurtsemm/Downloads/17 (1).csv")
RELEASE_VOLUME_PATH = Path("/Users/kurtsemm/Downloads/43 (1).csv")
ELEVATION_PATH = Path("/Users/kurtsemm/Downloads/49 (1).csv")
TOTAL_RELEASE_PATH = Path("/Users/kurtsemm/Downloads/42 (1).csv")
ALFALFA_PATH = Path("/Users/kurtsemm/Library/CloudStorage/OneDrive-barnard.edu/Manuscripts/Ground Rent/alfalfa_production_over_time.csv")

BASE_DIR = Path("/Users/kurtsemm/Documents/Lake Mead Powell CAT Graphic/Utah focus")
CODE_DIR = BASE_DIR / "code"
DATA_DIR = BASE_DIR / "data"
PNG_DIR = BASE_DIR / "figures" / "png"
PDF_DIR = BASE_DIR / "figures" / "pdf"
for path in [CODE_DIR, DATA_DIR, PNG_DIR, PDF_DIR]:
    path.mkdir(parents=True, exist_ok=True)

OUT_PNG = PNG_DIR / "lake_powell_utah_system_stress_2000_present.png"
OUT_PDF = PDF_DIR / "lake_powell_utah_system_stress_2000_present.pdf"
OUT_XLSX = DATA_DIR / "lake_powell_utah_monthly_data.xlsx"


def load_monthly(path: Path, value_col: str, out_col: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["datetime"])
    df = df.rename(columns={value_col: out_col})
    df = (
        df.set_index("datetime")
        .resample("MS")[out_col]
        .mean()
        .reset_index()
    )
    return df


elevation = load_monthly(ELEVATION_PATH, "pool elevation", "elevation_ft")
storage = load_monthly(STORAGE_PATH, "storage", "storage_acre_ft")
release = load_monthly(TOTAL_RELEASE_PATH, "total release", "total_release_cfs")
release_volume = load_monthly(RELEASE_VOLUME_PATH, "release volume", "release_volume_af")

alfalfa_raw = pd.read_csv(ALFALFA_PATH)
alfalfa = alfalfa_raw[
    (alfalfa_raw["Program"] == "SURVEY")
    & (alfalfa_raw["Period"] == "YEAR")
    & (alfalfa_raw["Domain"] == "TOTAL")
    & (alfalfa_raw["State"] == "UTAH")
    & (alfalfa_raw["Data Item"].astype(str).str.contains("PRODUCTION, MEASURED IN TONS", na=False))
].copy()
alfalfa["alfalfa_tons"] = pd.to_numeric(
    alfalfa["Value"].astype(str).str.replace(",", "", regex=False),
    errors="coerce",
)
alfalfa["Year"] = pd.to_numeric(alfalfa["Year"], errors="coerce").astype("Int64")
alfalfa = alfalfa[alfalfa["Year"].between(2000, 2025, inclusive="both")].copy()
alfalfa = alfalfa[["Year", "alfalfa_tons"]].sort_values("Year")

monthly = elevation.merge(storage, on="datetime", how="outer")
monthly = monthly.merge(release, on="datetime", how="outer")
monthly = monthly.merge(release_volume, on="datetime", how="outer")
monthly = monthly.sort_values("datetime")

analysis = monthly[monthly["datetime"] >= "2000-01-01"].copy()

latest = analysis.dropna(subset=["elevation_ft"]).iloc[-1]
low_elev = analysis.loc[analysis["elevation_ft"].idxmin()]
low_storage = analysis.loc[analysis["storage_acre_ft"].idxmin()]

summary = pd.DataFrame(
    {
        "metric": [
            "Latest monthly elevation (ft)",
            "Lowest monthly elevation since 2000 (ft)",
            "Date of lowest elevation",
            "Latest monthly storage (acre-feet)",
            "Lowest monthly storage since 2000 (acre-feet)",
            "Date of lowest storage",
            "Latest monthly total release (cfs)",
            "Latest annual Utah alfalfa production (tons)",
            "Lowest annual Utah alfalfa production since 2000 (tons)",
        ],
        "value": [
            round(float(latest["elevation_ft"]), 2),
            round(float(low_elev["elevation_ft"]), 2),
            low_elev["datetime"].strftime("%Y-%m"),
            round(float(latest["storage_acre_ft"]), 0),
            round(float(low_storage["storage_acre_ft"]), 0),
            low_storage["datetime"].strftime("%Y-%m"),
            round(float(latest["total_release_cfs"]), 0),
            round(float(alfalfa.iloc[-1]["alfalfa_tons"]), 0),
            round(float(alfalfa["alfalfa_tons"].min()), 0),
        ],
    }
)

with pd.ExcelWriter(OUT_XLSX, engine="openpyxl") as writer:
    analysis.to_excel(writer, sheet_name="monthly_data", index=False)
    alfalfa.to_excel(writer, sheet_name="utah_alfalfa_tons", index=False)
    summary.to_excel(writer, sheet_name="summary", index=False)


plt.rcParams.update(
    {
        "font.size": 11,
        "axes.titlesize": 15,
        "axes.labelsize": 11,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    }
)

fig = plt.figure(figsize=(12.5, 10.8), facecolor="white")
gs = fig.add_gridspec(3, 1, height_ratios=[1.15, 0.95, 0.9], hspace=0.30)

ax1 = fig.add_subplot(gs[0, 0])
ax2 = fig.add_subplot(gs[1, 0], sharex=ax1)
ax3 = fig.add_subplot(gs[2, 0])

# Top panel: elevation
ax1.plot(
    analysis["datetime"],
    analysis["elevation_ft"],
    color="#8c510a",
    linewidth=2.7,
    solid_capstyle="round",
)
ax1.axhline(3490, color="#b2182b", linestyle="--", linewidth=1.4)
ax1.axhline(3525, color="#d6604d", linestyle=":", linewidth=1.5)
ax1.text(
    analysis["datetime"].iloc[8],
    3490 + 3,
    "Minimum power pool (~3,490 ft)",
    color="#7f0000",
    fontsize=10,
)
ax1.text(
    analysis["datetime"].iloc[8],
    3525 + 3,
    "Operational stress zone",
    color="#a63603",
    fontsize=10,
)
ax1.scatter(low_elev["datetime"], low_elev["elevation_ft"], color="#7f0000", s=34, zorder=5)
ax1.text(
    low_elev["datetime"],
    low_elev["elevation_ft"] - 10,
    f"Low point: {low_elev['elevation_ft']:.0f} ft\n{low_elev['datetime']:%Y-%m}",
    ha="center",
    va="top",
    fontsize=9.5,
    color="#2b2b2b",
)
ax1.set_title("Lake Powell Elevation", loc="left", fontweight="bold", color="#1f1f1f")
ax1.set_ylabel("Elevation (ft)")
ax1.set_ylim(3460, 3715)
ax1.grid(axis="y", color="#dddddd", linewidth=0.8)
ax1.grid(axis="x", visible=False)

# Bottom panel: releases
ax2.plot(
    analysis["datetime"],
    analysis["total_release_cfs"],
    color="#2166ac",
    linewidth=2.2,
    solid_capstyle="round",
)
ax2.set_title("Lake Powell Release Response", loc="left", fontweight="bold", color="#1f1f1f")
ax2.set_ylabel("Total release")
ax2.set_xlabel("Monthly means, 2000-present")
ax2.grid(axis="y", color="#dddddd", linewidth=0.8)
ax2.grid(axis="x", visible=False)

# Bottom panel: Utah alfalfa tons
ax3.plot(
    alfalfa["Year"],
    alfalfa["alfalfa_tons"],
    color="#1b7837",
    linewidth=2.5,
    marker="o",
    markersize=4.3,
)
alf_low = alfalfa.loc[alfalfa["alfalfa_tons"].idxmin()]
ax3.scatter(alf_low["Year"], alf_low["alfalfa_tons"], color="#7f0000", s=34, zorder=5)
ymin3 = alfalfa["alfalfa_tons"].min() - 25000
ymax3 = alfalfa["alfalfa_tons"].max() + 15000
ax3.text(
    alf_low["Year"] - 0.6,
    alf_low["alfalfa_tons"] + 15000,
    f"Low point: {alf_low['alfalfa_tons']:,.0f} tons\n{int(alf_low['Year'])}",
    ha="right",
    va="bottom",
    fontsize=9.5,
    color="#2b2b2b",
)
ax3.set_title("Utah Alfalfa Production", loc="left", fontweight="bold", color="#1f1f1f")
ax3.set_ylabel("Production (tons)")
ax3.set_xlabel("Year")
ax3.grid(axis="y", color="#dddddd", linewidth=0.8)
ax3.grid(axis="x", visible=False)
ax3.set_xlim(2000, 2025)
ax3.set_ylim(ymin3, ymax3)
ax3.xaxis.set_major_locator(plt.MultipleLocator(4))
ax3.ticklabel_format(style="plain", axis="y")

# Shared formatting
for ax in [ax1, ax2, ax3]:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#777777")
    ax.spines["bottom"].set_color("#777777")
    ax.tick_params(axis="y", labelsize=10)

for ax in [ax1, ax2]:
    ax.xaxis.set_major_locator(mdates.YearLocator(base=4))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.tick_params(axis="x", labelsize=10)

ax3.tick_params(axis="x", labelsize=10)

fig.subplots_adjust(right=0.70)

fig.suptitle(
    "Lake Powell Stress and Utah Agricultural Exposure",
    fontsize=20,
    fontweight="bold",
    x=0.05,
    ha="left",
    y=0.98,
)

fig.text(
    0.05,
    0.93,
    "Hydrologic stress matters more when a Utah-linked reservoir is paired with a real state-level agricultural exposure.",
    fontsize=11.5,
    color="#404040",
    ha="left",
)

callout = (
    "Why Utah?\n"
    "• Lake Powell is a key Upper Basin control point.\n"
    "• Low elevations signal reduced system buffer.\n"
    "• Release changes reflect managed response under stress.\n"
    "• Utah alfalfa is an irrigation-dependent exposure.\n"
    f"• Latest monthly elevation: {latest['elevation_ft']:.0f} ft\n"
    f"• Latest Utah alfalfa output: {alfalfa.iloc[-1]['alfalfa_tons']/1_000_000:.2f}M tons"
)

fig.text(
    0.74,
    0.84,
    callout,
    ha="left",
    va="top",
    fontsize=10.5,
    color="#222222",
    bbox=dict(boxstyle="round,pad=0.45", facecolor="white", edgecolor="#cccccc", linewidth=0.8),
)

fig.text(
    0.05,
    0.02,
    "Sources: Bureau of Reclamation daily reservoir and release data, aggregated to monthly means; USDA/NASS Utah alfalfa production in tons.",
    fontsize=9.3,
    color="#505050",
    ha="left",
)

fig.savefig(OUT_PNG, dpi=320, bbox_inches="tight", facecolor="white")
fig.savefig(OUT_PDF, bbox_inches="tight", facecolor="white")
