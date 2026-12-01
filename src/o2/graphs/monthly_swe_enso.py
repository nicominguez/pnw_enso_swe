from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[3]
OUTPUT_PATH = ROOT / "images" / "o2" / "swe_enso_monthly_stampede-pass.png"
STATION = "Stampede Pass"
DISPLAY_START = pd.Timestamp("2023-11-01")
DISPLAY_END = pd.Timestamp("2026-04-01")
SEASON_MONTHS = [12, 1, 2, 3, 4]
SEASON_COLORS = ["tab:blue", "tab:orange", "tab:green"]


def plot_monthly_swe_enso(dataset_path, output_path):
    dataset = pd.read_csv(dataset_path)
    required = {"station_name", "month", "year", "SWE_mm", "ENSO_c"}
    missing = sorted(required.difference(dataset.columns))
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")

    station = dataset[dataset["station_name"] == STATION].copy()
    if station.empty:
        raise ValueError(f"no monthly observations found for {STATION}")

    year = pd.to_numeric(station["year"], errors="coerce")
    month = pd.to_numeric(station["month"], errors="coerce")
    valid_date = year.notna() & month.notna()
    station = station.loc[valid_date].copy()
    station["date"] = pd.to_datetime(
        {
            "year": year.loc[valid_date].astype(int),
            "month": month.loc[valid_date].astype(int),
            "day": 1,
        },
        errors="coerce",
    )
    station["SWE_mm"] = pd.to_numeric(station["SWE_mm"], errors="coerce")
    station["ENSO_c"] = pd.to_numeric(station["ENSO_c"], errors="coerce")
    station = station.dropna(subset=["date"]).set_index("date").sort_index()
    if station.empty:
        raise ValueError(f"no valid monthly observations found for {STATION}")
    if station.index.has_duplicates:
        raise ValueError(f"duplicate monthly observations found for {STATION}")

    months = pd.date_range(
        DISPLAY_START - pd.offsets.MonthBegin(1),
        DISPLAY_END,
        freq="MS",
    )
    monthly = station.reindex(months)
    monthly["ENSO_lagged_c"] = monthly["ENSO_c"].shift(1)
    monthly = monthly.loc[DISPLAY_START:DISPLAY_END]
    months = monthly.index
    seasonal = monthly[monthly.index.month.isin(SEASON_MONTHS)].copy()
    seasonal["season"] = seasonal.index.year + (seasonal.index.month >= 12)

    figure, axes = plt.subplots(
        2,
        1,
        sharex=True,
        figsize=(12, 6),
        constrained_layout=True,
    )
    axes[0].plot(months, monthly["SWE_mm"], ":o", color="0.55", markersize=3)
    axes[0].set_ylabel("SWE (mm)")
    axes[0].grid(axis="y", alpha=0.3)
    axes[1].plot(
        months,
        monthly["ENSO_lagged_c"],
        ":o",
        color="0.55",
        markersize=3,
    )
    axes[1].set_ylabel("Niño 3.4 (°C; previous month)")
    axes[1].set_xlabel("Month")
    axes[1].axhline(0, color="black", linewidth=0.6)
    axes[1].grid(axis="y", alpha=0.3)

    for color, (season, group) in zip(
        SEASON_COLORS,
        seasonal.groupby("season"),
    ):
        left = group.index.min() - pd.Timedelta(days=15)
        right = group.index.max() + pd.Timedelta(days=15)
        for axis, column in zip(axes, ["SWE_mm", "ENSO_lagged_c"]):
            axis.axvspan(left, right, color=color, alpha=0.12)
            axis.plot(group.index, group[column], "-o", color=color, linewidth=2)

        axes[0].text(
            left + (right - left) / 2,
            0.96,
            f"Season {season}",
            color=color,
            ha="center",
            va="top",
            fontweight="bold",
            transform=axes[0].get_xaxis_transform(),
        )
        peak = group["SWE_mm"].idxmax()
        peak_value = group.loc[peak, "SWE_mm"]
        axes[0].plot(peak, peak_value, "*", color="crimson", markersize=15)
        axes[0].annotate(
            f"peak {peak_value:.0f}",
            (peak, peak_value),
            xytext=(0, 10),
            textcoords="offset points",
            ha="center",
            color="crimson",
            fontweight="bold",
            bbox={"boxstyle": "round", "facecolor": "white", "edgecolor": "crimson"},
        )
        mean = group["ENSO_lagged_c"].mean()
        axes[1].hlines(mean, left, right, colors="crimson", linestyles="--")
        axes[1].text(
            left + (right - left) / 2,
            mean,
            f"mean {mean:.2f}",
            color="crimson",
            fontweight="bold",
            ha="center",
            va="bottom",
            bbox={"boxstyle": "round", "facecolor": "white", "edgecolor": "crimson"},
        )

    axes[-1].set_xticks(months, months.strftime("%b\n%y"))
    axes[0].set_ylim(0, monthly["SWE_mm"].max() * 1.3)
    figure.suptitle(f"{STATION}: monthly SWE and Niño 3.4 anomaly")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output_path, dpi=200)
    return figure


def main():
    figure = plot_monthly_swe_enso(ROOT / "data" / "ds1.csv", OUTPUT_PATH)
    plt.close(figure)
    print(OUTPUT_PATH)


if __name__ == "__main__":
    main()
