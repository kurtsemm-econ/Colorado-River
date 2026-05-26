from pathlib import Path
import csv

import matplotlib.pyplot as plt
import pandas as pd


BASE_DIR = Path("/Users/kurtsemm/Documents/Lake Mead Powell CAT Graphic/Utah focus")
CODE_DIR = BASE_DIR / "code"
DATA_DIR = BASE_DIR / "data"
PNG_DIR = BASE_DIR / "figures" / "png"
PDF_DIR = BASE_DIR / "figures" / "pdf"
for path in [CODE_DIR, DATA_DIR, PNG_DIR, PDF_DIR]:
    path.mkdir(parents=True, exist_ok=True)

OUT_CSV = DATA_DIR / "utah_irrigation_water_sources_2023.csv"
OUT_ACRES_PNG = PNG_DIR / "utah_irrigated_acres_by_source_2023.png"
OUT_ACRES_PDF = PDF_DIR / "utah_irrigated_acres_by_source_2023.pdf"
OUT_INTENSITY_PNG = PNG_DIR / "utah_water_intensity_only_source_2023.png"
OUT_INTENSITY_PDF = PDF_DIR / "utah_water_intensity_only_source_2023.pdf"
OUT_SCRIPT = CODE_DIR / "utah_irrigation_source_summary.py"


summary = pd.read_csv(OUT_CSV)

plot_df = summary[summary["source"] != "All sources"].copy()
plot_df["acres_millions"] = plot_df["acres_irrigated"] / 1_000_000
plot_df["acres_100k"] = plot_df["acres_irrigated"] / 100_000
plot_df["only_source_acres_millions"] = plot_df["only_source_acres"] / 1_000_000

colors = {
    "Groundwater": "#1f78b4",
    "On-farm surface water": "#33a02c",
    "Off-farm supplier water": "#ff7f00",
}

plt.rcParams.update(
    {
        "font.size": 11,
        "axes.titlesize": 14,
        "axes.labelsize": 11,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    }
)

ypos = range(len(plot_df))
bar_colors = [colors[s] for s in plot_df["source"]]

# Separate figure: irrigated acres by source
fig1, ax = plt.subplots(figsize=(7.8, 6.2), facecolor="white")
ax.barh(ypos, plot_df["acres_100k"], color=bar_colors, height=0.58)
ax.set_yticks(list(ypos), plot_df["source"])
ax.invert_yaxis()
ax.set_xlabel("Irrigated acres (100,000s)")
ax.set_title("Utah Irrigated Acres by Water Source", loc="left", fontweight="bold")
ax.grid(axis="x", color="#dddddd", linewidth=0.8)
ax.grid(axis="y", visible=False)
for i, val in enumerate(plot_df["acres_100k"]):
    ax.text(val + 0.05, i, f"{val:.2f}", va="center", ha="left", color="#2b2b2b")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.spines["left"].set_color("#777777")
ax.spines["bottom"].set_color("#777777")
ax.tick_params(axis="both", labelsize=10)
fig1.suptitle("Utah Irrigated Acres by Source", fontsize=18, fontweight="bold", x=0.05, ha="left", y=0.97)
fig1.text(
    0.05,
    0.91,
    "Off-farm supplier water accounts for the largest share of Utah irrigated acreage in 2023.",
    fontsize=11.1,
    color="#404040",
    ha="left",
)
fig1.text(
    0.05,
    0.02,
    "Source: USDA NASS, 2023 Irrigation and Water Management Survey, Table 7.\n"
    "Off-farm supplier water is delivered by external irrigation districts, canals, or other suppliers.\n"
    "On-farm surface water is surface water captured or managed on the farm itself. Metrics shown for Utah only.",
    fontsize=9.2,
    color="#505050",
    ha="left",
)
fig1.tight_layout(rect=(0.03, 0.16, 0.98, 0.87))
fig1.savefig(OUT_ACRES_PNG, dpi=320, bbox_inches="tight", facecolor="white")
fig1.savefig(OUT_ACRES_PDF, bbox_inches="tight", facecolor="white")

# Separate figure: only-source water intensity
fig2, ax = plt.subplots(figsize=(7.8, 6.2), facecolor="white")
ax.barh(ypos, plot_df["avg_foot_per_acre_only_source"], color=bar_colors, height=0.58)
ax.set_yticks(list(ypos), plot_df["source"])
ax.invert_yaxis()
ax.set_xlabel("Average acre-feet applied per acre")
ax.set_title("Utah Water Intensity on Only-Source Acres", loc="left", fontweight="bold")
ax.grid(axis="x", color="#dddddd", linewidth=0.8)
ax.grid(axis="y", visible=False)
for i, val in enumerate(plot_df["avg_foot_per_acre_only_source"]):
    ax.text(val + 0.04, i, f"{val:.1f}", va="center", ha="left", color="#2b2b2b")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.spines["left"].set_color("#777777")
ax.spines["bottom"].set_color("#777777")
ax.tick_params(axis="both", labelsize=10)
fig2.suptitle("Utah Water Intensity by Source", fontsize=18, fontweight="bold", x=0.05, ha="left", y=0.97)
fig2.text(
    0.05,
    0.91,
    "Groundwater is more water-intensive on acres that rely on it as the only irrigation source.",
    fontsize=11.1,
    color="#404040",
    ha="left",
)
fig2.text(
    0.05,
    0.02,
    "Source: USDA NASS, 2023 Irrigation and Water Management Survey, Table 7.\n"
    "Off-farm supplier water is delivered by external irrigation districts, canals, or other suppliers.\n"
    "On-farm surface water is surface water captured or managed on the farm itself. Metrics shown for Utah only.",
    fontsize=9.2,
    color="#505050",
    ha="left",
)
fig2.tight_layout(rect=(0.03, 0.16, 0.98, 0.87))
fig2.savefig(OUT_INTENSITY_PNG, dpi=320, bbox_inches="tight", facecolor="white")
fig2.savefig(OUT_INTENSITY_PDF, bbox_inches="tight", facecolor="white")

OUT_SCRIPT.write_text(Path(__file__).read_text())
