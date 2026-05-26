from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates


OUT_DIR = Path("/Users/kurtsemm/Documents/Lake Mead Powell CAT Graphic")
OUT_DIR.mkdir(parents=True, exist_ok=True)

MEAD_PATH = OUT_DIR / "Mead_elevation.csv"
POWELL_PATH = OUT_DIR / "powell_elevation.csv"

OUT_PNG = OUT_DIR / "lake_mead_powell_threshold_risk_2000_present.png"
OUT_PDF = OUT_DIR / "lake_mead_powell_threshold_risk_2000_present.pdf"
OUT_SCRIPT = OUT_DIR / "lake_mead_powell_cat_model_graphic.py"


def load_monthly(path: Path, lake_name: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["datetime"] = pd.to_datetime(df["datetime"], format="%m/%d/%y")
    # The Bureau of Reclamation exports use two-digit years for 20th century dates.
    df.loc[df["datetime"] > pd.Timestamp.today(), "datetime"] = (
        df.loc[df["datetime"] > pd.Timestamp.today(), "datetime"] - pd.DateOffset(years=100)
    )
    df = df.rename(columns={"pool elevation": "elevation_ft"})
    df = (
        df.set_index("datetime")
        .resample("MS")["elevation_ft"]
        .mean()
        .reset_index()
    )
    df["lake"] = lake_name
    return df


mead = load_monthly(MEAD_PATH, "Lake Mead")
powell = load_monthly(POWELL_PATH, "Lake Powell")

monthly = pd.concat([mead, powell], ignore_index=True)
monthly = monthly[monthly["datetime"] >= "2000-01-01"].copy()


fig = plt.figure(figsize=(12.5, 8.4), facecolor="white")
gs = fig.add_gridspec(2, 1, height_ratios=[1, 1], hspace=0.28)

axes = [fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0])]

series_specs = {
    "Lake Powell": {
        "color": "#8c510a",
        "line": 3490,
        "line2": 3525,
        "label1": "Minimum power pool (~3,490 ft)",
        "label2": "Operational stress zone",
        "ylim": (3460, 3715),
    },
    "Lake Mead": {
        "color": "#01665e",
        "line": 1075,
        "line2": 1025,
        "label1": "Shortage trigger (1,075 ft)",
        "label2": "Acute stress zone (1,025 ft)",
        "ylim": (1000, 1235),
    },
}

for ax, lake in zip(axes, ["Lake Powell", "Lake Mead"]):
    d = monthly[monthly["lake"] == lake].copy()
    spec = series_specs[lake]

    ax.plot(
        d["datetime"],
        d["elevation_ft"],
        color=spec["color"],
        linewidth=2.6,
        solid_capstyle="round",
    )

    ax.axhline(spec["line"], color="#b2182b", linestyle="--", linewidth=1.3)
    ax.axhline(spec["line2"], color="#d6604d", linestyle=":", linewidth=1.4)

    ax.text(
        d["datetime"].iloc[6],
        spec["line"] + 2,
        spec["label1"],
        color="#7f0000",
        fontsize=10,
        va="bottom",
    )
    ax.text(
        d["datetime"].iloc[6],
        spec["line2"] + 2,
        spec["label2"],
        color="#a63603",
        fontsize=10,
        va="bottom",
    )

    low_idx = d["elevation_ft"].idxmin()
    low_row = d.loc[low_idx]
    ax.scatter(low_row["datetime"], low_row["elevation_ft"], color="#7f0000", s=30, zorder=5)
    ax.text(
        low_row["datetime"],
        low_row["elevation_ft"] - 9,
        f"Low point: {low_row['elevation_ft']:.0f} ft\n{low_row['datetime']:%Y-%m}",
        fontsize=9.5,
        color="#2b2b2b",
        ha="center",
        va="top",
    )

    ax.set_title(lake, loc="left", fontsize=16, fontweight="bold", color="#1f1f1f")
    ax.set_ylabel("Elevation (ft)", fontsize=11)
    ax.set_ylim(*spec["ylim"])
    ax.grid(axis="y", color="#d9d9d9", linewidth=0.7)
    ax.grid(axis="x", visible=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#777777")
    ax.spines["bottom"].set_color("#777777")

for ax in axes:
    ax.xaxis.set_major_locator(mdates.YearLocator(base=4))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.tick_params(axis="x", labelsize=10)
    ax.tick_params(axis="y", labelsize=10)

axes[-1].set_xlabel("Monthly average elevation, 2000-present", fontsize=11)

fig.suptitle(
    "Threshold-Based System Stress at Lake Powell and Lake Mead",
    fontsize=20,
    fontweight="bold",
    x=0.05,
    ha="left",
    y=0.98,
)

fig.text(
    0.05,
    0.93,
    "Reservoir thresholds reveal how drought conditions translate into infrastructure stress.",
    fontsize=11.5,
    color="#404040",
    ha="left",
)

fig.text(
    0.05,
    0.02,
    "Source: Bureau of Reclamation reservoir elevation data. Daily observations aggregated to monthly means.",
    fontsize=9.5,
    color="#505050",
    ha="left",
)

fig.savefig(OUT_PNG, dpi=320, bbox_inches="tight", facecolor="white")
fig.savefig(OUT_PDF, bbox_inches="tight", facecolor="white")

# Save a copy of this script beside the output figure.
OUT_SCRIPT.write_text(Path(__file__).read_text())
