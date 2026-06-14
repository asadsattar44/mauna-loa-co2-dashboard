# =============================================================================
# charts.py — All visualization functions for the CO2 Dashboard
# =============================================================================
# Every function accepts a filtered DataFrame and returns a Matplotlib Figure.
# Seaborn is used for statistical charts; Matplotlib for the rest.
# A shared colour palette (PALETTE) is used throughout for visual consistency.
# =============================================================================

import matplotlib
matplotlib.use("Agg")  # non-interactive backend – required for Streamlit

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import pandas as pd
import numpy as np
from typing import Optional

# --------------------------------------------------------------------------- #
#  Global style                                                                 #
# --------------------------------------------------------------------------- #
sns.set_theme(style="darkgrid", context="notebook")

# Brand colour palette
PALETTE = [
    "#2EC4B6", "#E71D36", "#FF9F1C", "#6A0572",
    "#011627", "#FDFFFC", "#4ECDC4", "#C7F2A4",
    "#E8C547", "#845EC2", "#D65DB1", "#FF6F91",
]

BG_COLOR  = "#0E1117"   # Streamlit dark background
CARD_BG   = "#1C2333"
TEXT_COL  = "#FAFAFA"
GRID_COL  = "#2A3A50"
ACCENT    = "#2EC4B6"

MONTH_NAMES = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr",
    5: "May", 6: "Jun", 7: "Jul", 8: "Aug",
    9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec",
}


def _style_fig(fig: plt.Figure, ax) -> None:
    """Apply dark-theme styling to a figure / axes pair."""
    fig.patch.set_facecolor(BG_COLOR)
    if isinstance(ax, np.ndarray):
        axes = ax.flat
    else:
        axes = [ax]
    for a in axes:
        a.set_facecolor(CARD_BG)
        a.tick_params(colors=TEXT_COL, labelsize=9)
        a.xaxis.label.set_color(TEXT_COL)
        a.yaxis.label.set_color(TEXT_COL)
        a.title.set_color(TEXT_COL)
        for spine in a.spines.values():
            spine.set_edgecolor(GRID_COL)
        a.grid(color=GRID_COL, linestyle="--", linewidth=0.5, alpha=0.7)


# --------------------------------------------------------------------------- #
#  1. LINE CHART — Monthly average CO2 over time                               #
# --------------------------------------------------------------------------- #
def plot_line_chart(df: pd.DataFrame) -> plt.Figure:
    """Plot the Keeling Curve: monthly CO2 average vs. decimal date."""
    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(df["decimal date"], df["average"],
            color=ACCENT, linewidth=1.0, alpha=0.9, label="Monthly Avg CO₂")

    # Rolling 12-month trend
    if len(df) >= 12:
        rolling = df.set_index("decimal date")["average"].rolling(12).mean()
        ax.plot(rolling.index, rolling.values,
                color="#FF9F1C", linewidth=1.8, label="12-Month Trend", linestyle="--")

    ax.set_title("🌍 Atmospheric CO₂ Concentration Over Time (Keeling Curve)", fontsize=13, pad=12)
    ax.set_xlabel("Year")
    ax.set_ylabel("CO₂ (ppm)")
    ax.legend(facecolor=CARD_BG, edgecolor=GRID_COL, labelcolor=TEXT_COL, fontsize=9)
    _style_fig(fig, ax)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
#  2. AREA CHART — Cumulative CO2 rise                                         #
# --------------------------------------------------------------------------- #
def plot_area_chart(df: pd.DataFrame) -> plt.Figure:
    """Filled area chart showing CO2 growth and deseasonalised trend."""
    fig, ax = plt.subplots(figsize=(10, 4))

    ax.fill_between(df["decimal date"], df["average"],
                    alpha=0.35, color=ACCENT, label="Monthly Avg")
    ax.plot(df["decimal date"], df["average"], color=ACCENT, linewidth=0.8)

    ax.fill_between(df["decimal date"], df["deseasonalized"],
                    alpha=0.45, color="#FF9F1C", label="Deseasonalised")
    ax.plot(df["decimal date"], df["deseasonalized"],
            color="#FF9F1C", linewidth=1.2)

    ax.set_title("📈 CO₂ Concentration — Monthly vs. Deseasonalised (Area Chart)", fontsize=13, pad=12)
    ax.set_xlabel("Year")
    ax.set_ylabel("CO₂ (ppm)")
    ax.legend(facecolor=CARD_BG, edgecolor=GRID_COL, labelcolor=TEXT_COL, fontsize=9)
    _style_fig(fig, ax)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
#  3. BAR CHART — Decadal mean CO2                                             #
# --------------------------------------------------------------------------- #
def plot_bar_chart(df: pd.DataFrame) -> plt.Figure:
    """Horizontal bar chart of mean CO2 per decade."""
    decade_means = (
        df.groupby("decade")["average"]
        .mean()
        .reset_index()
        .rename(columns={"average": "mean_co2"})
    )
    fig, ax = plt.subplots(figsize=(8, max(3, len(decade_means) * 0.55)))

    colors = [PALETTE[i % len(PALETTE)] for i in range(len(decade_means))]
    bars = ax.barh(
        decade_means["decade"].astype(str) + "s",
        decade_means["mean_co2"],
        color=colors,
        edgecolor=BG_COLOR,
        height=0.6,
    )

    # Value labels
    for bar in bars:
        ax.text(
            bar.get_width() + 0.5,
            bar.get_y() + bar.get_height() / 2,
            f"{bar.get_width():.1f}",
            va="center", ha="left", color=TEXT_COL, fontsize=8,
        )

    ax.set_title("📊 Mean CO₂ by Decade", fontsize=13, pad=12)
    ax.set_xlabel("Mean CO₂ (ppm)")
    ax.set_ylabel("Decade")
    _style_fig(fig, ax)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
#  4. HISTOGRAM — Distribution of CO2 values                                   #
# --------------------------------------------------------------------------- #
def plot_histogram(df: pd.DataFrame) -> plt.Figure:
    """Histogram of CO2 average with KDE overlay."""
    fig, ax = plt.subplots(figsize=(8, 4))

    sns.histplot(
        df["average"], bins=40, kde=True,
        color=ACCENT, ax=ax,
        line_kws={"color": "#FF9F1C", "linewidth": 2},
        edgecolor=BG_COLOR, alpha=0.75,
    )

    mean_val = df["average"].mean()
    ax.axvline(mean_val, color="#E71D36", linestyle="--", linewidth=1.5, label=f"Mean: {mean_val:.1f} ppm")

    ax.set_title("📉 Distribution of Monthly CO₂ Averages", fontsize=13, pad=12)
    ax.set_xlabel("CO₂ (ppm)")
    ax.set_ylabel("Count")
    ax.legend(facecolor=CARD_BG, edgecolor=GRID_COL, labelcolor=TEXT_COL, fontsize=9)
    _style_fig(fig, ax)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
#  5. PIE CHART — Record share by decade                                       #
# --------------------------------------------------------------------------- #
def plot_pie_chart(df: pd.DataFrame) -> plt.Figure:
    """Pie chart showing record count proportion per decade."""
    decade_counts = df.groupby("decade").size().reset_index(name="count")
    decade_counts = decade_counts.sort_values("decade")

    fig, ax = plt.subplots(figsize=(7, 7))
    wedge_colors = [PALETTE[i % len(PALETTE)] for i in range(len(decade_counts))]

    wedges, texts, autotexts = ax.pie(
        decade_counts["count"],
        labels=[f"{int(d)}s" for d in decade_counts["decade"]],
        autopct="%1.1f%%",
        colors=wedge_colors,
        startangle=140,
        pctdistance=0.82,
        wedgeprops={"edgecolor": BG_COLOR, "linewidth": 1.5},
    )

    for text in texts:
        text.set_color(TEXT_COL)
        text.set_fontsize(9)
    for autotext in autotexts:
        autotext.set_color(BG_COLOR)
        autotext.set_fontsize(8)
        autotext.set_fontweight("bold")

    ax.set_title("🍕 Record Distribution by Decade", fontsize=13, pad=16, color=TEXT_COL)
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
#  6. SCATTER PLOT — Year vs. CO2 coloured by decade                           #
# --------------------------------------------------------------------------- #
def plot_scatter(df: pd.DataFrame) -> plt.Figure:
    """Scatter plot of decimal year vs. CO2, coloured by decade."""
    fig, ax = plt.subplots(figsize=(10, 5))

    decades = sorted(df["decade"].unique())
    decade_colors = {d: PALETTE[i % len(PALETTE)] for i, d in enumerate(decades)}

    for dec in decades:
        sub = df[df["decade"] == dec]
        ax.scatter(
            sub["decimal date"], sub["average"],
            c=decade_colors[dec], label=f"{int(dec)}s",
            s=12, alpha=0.7, edgecolors="none",
        )

    ax.set_title("🔵 CO₂ vs. Time — Coloured by Decade", fontsize=13, pad=12)
    ax.set_xlabel("Year (decimal)")
    ax.set_ylabel("CO₂ Average (ppm)")
    legend = ax.legend(
        title="Decade", facecolor=CARD_BG, edgecolor=GRID_COL,
        labelcolor=TEXT_COL, fontsize=8, title_fontsize=9,
        ncol=2,
    )
    legend.get_title().set_color(TEXT_COL)
    _style_fig(fig, ax)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
#  7. BOX PLOT — Monthly CO2 distribution per month                            #
# --------------------------------------------------------------------------- #
def plot_box(df: pd.DataFrame) -> plt.Figure:
    """Box plot showing CO2 spread for each calendar month."""
    fig, ax = plt.subplots(figsize=(10, 5))

    month_order = list(range(1, 13))
    data_by_month = [df[df["month"] == m]["average"].dropna().values for m in month_order]
    labels = [MONTH_NAMES[m] for m in month_order]

    bp = ax.boxplot(
        data_by_month,
        patch_artist=True,
        notch=False,
        vert=True,
        labels=labels,
        medianprops={"color": "#E71D36", "linewidth": 2},
        whiskerprops={"color": TEXT_COL},
        capprops={"color": TEXT_COL},
        flierprops={"marker": "o", "color": ACCENT, "alpha": 0.5, "markersize": 3},
    )

    for i, patch in enumerate(bp["boxes"]):
        patch.set_facecolor(PALETTE[i % len(PALETTE)])
        patch.set_alpha(0.75)

    ax.set_title("📦 Monthly CO₂ Distribution (Box Plot)", fontsize=13, pad=12)
    ax.set_xlabel("Month")
    ax.set_ylabel("CO₂ (ppm)")
    _style_fig(fig, ax)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
#  8. VIOLIN PLOT — CO2 per decade                                             #
# --------------------------------------------------------------------------- #
def plot_violin(df: pd.DataFrame) -> plt.Figure:
    """Violin plot comparing CO2 distribution across decades."""
    fig, ax = plt.subplots(figsize=(10, 5))

    decades_present = sorted(df["decade"].unique())
    if len(decades_present) < 2:
        ax.text(0.5, 0.5, "Need ≥2 decades to draw violin plot",
                ha="center", va="center", color=TEXT_COL, transform=ax.transAxes)
        _style_fig(fig, ax)
        return fig

    # Seaborn ≥0.13 requires hue kwarg for palette; use decade_label string
    work = df.copy()
    work["decade_label"] = work["decade"].astype(int).astype(str) + "s"
    decade_labels_sorted = [str(int(d)) + "s" for d in decades_present]
    palette_map = {str(int(d)) + "s": PALETTE[i % len(PALETTE)] for i, d in enumerate(decades_present)}

    sns.violinplot(
        data=work,
        x="decade_label",
        y="average",
        order=decade_labels_sorted,
        hue="decade_label",
        palette=palette_map,
        inner="quartile",
        ax=ax,
        linewidth=0.8,
        legend=False,
    )

    ax.set_xticklabels(decade_labels_sorted, rotation=30)
    ax.set_title("🎻 CO₂ Distribution by Decade (Violin Plot)", fontsize=13, pad=12)
    ax.set_xlabel("Decade")
    ax.set_ylabel("CO₂ (ppm)")
    _style_fig(fig, ax)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
#  9. HEATMAP — Monthly CO2 pivot (year × month)                              #
# --------------------------------------------------------------------------- #
def plot_heatmap(df: pd.DataFrame) -> plt.Figure:
    """Heatmap of average CO2 with year on Y-axis and month on X-axis."""
    pivot = df.pivot_table(index="year", columns="month", values="average", aggfunc="mean")
    pivot.columns = [MONTH_NAMES[c] for c in pivot.columns]

    fig_h = max(6, len(pivot) * 0.25)
    fig, ax = plt.subplots(figsize=(12, fig_h))

    sns.heatmap(
        pivot,
        cmap="YlOrRd",
        linewidths=0.0,
        linecolor="none",
        ax=ax,
        cbar_kws={"shrink": 0.6, "label": "CO₂ (ppm)"},
        yticklabels=5 if len(pivot) > 30 else True,
    )

    ax.set_title("🔥 CO₂ Heatmap — Year × Month", fontsize=13, pad=12)
    ax.set_xlabel("Month")
    ax.set_ylabel("Year")
    ax.tick_params(axis="x", colors=TEXT_COL, rotation=0, labelsize=8)
    ax.tick_params(axis="y", colors=TEXT_COL, labelsize=7)
    ax.title.set_color(TEXT_COL)
    ax.xaxis.label.set_color(TEXT_COL)
    ax.yaxis.label.set_color(TEXT_COL)
    cbar = ax.collections[0].colorbar
    cbar.ax.yaxis.label.set_color(TEXT_COL)
    cbar.ax.tick_params(colors=TEXT_COL)
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(CARD_BG)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
#  10. COUNT PLOT — Records per month                                          #
# --------------------------------------------------------------------------- #
def plot_count(df: pd.DataFrame) -> plt.Figure:
    """Count plot showing how many data points fall in each calendar month."""
    fig, ax = plt.subplots(figsize=(10, 4))

    month_counts = df["month"].value_counts().sort_index()
    month_labels = [MONTH_NAMES[m] for m in month_counts.index]
    colors = [PALETTE[i % len(PALETTE)] for i in range(len(month_counts))]

    bars = ax.bar(month_labels, month_counts.values, color=colors,
                  edgecolor=BG_COLOR, linewidth=0.8)

    for bar in bars:
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.5,
            str(int(bar.get_height())),
            ha="center", va="bottom", color=TEXT_COL, fontsize=8,
        )

    ax.set_title("📊 Record Count per Calendar Month", fontsize=13, pad=12)
    ax.set_xlabel("Month")
    ax.set_ylabel("Number of Records")
    _style_fig(fig, ax)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
#  BONUS 1. PAIR PLOT — key numeric columns                                    #
# --------------------------------------------------------------------------- #
def plot_pair(df: pd.DataFrame) -> Optional[plt.Figure]:
    """Seaborn pairplot of key numeric variables, coloured by decade."""
    cols = ["average", "deseasonalized", "year", "month"]
    sub = df[cols + ["decade"]].dropna()

    if len(sub) < 10:
        return None

    # Limit decades to keep the pairplot readable
    top_decades = sub["decade"].value_counts().nlargest(6).index
    sub = sub[sub["decade"].isin(top_decades)].copy()
    sub["decade_label"] = sub["decade"].astype(int).astype(str) + "s"

    palette_sub = {
        str(int(d)) + "s": PALETTE[i % len(PALETTE)]
        for i, d in enumerate(sorted(top_decades))
    }

    g = sns.pairplot(
        sub,
        vars=cols,
        hue="decade_label",
        palette=palette_sub,
        diag_kind="kde",
        plot_kws={"alpha": 0.5, "s": 12, "edgecolor": "none"},
        diag_kws={"fill": True, "linewidth": 1},
    )

    g.figure.suptitle("🔗 Pair Plot — Key Variables by Decade", y=1.01,
                       color=TEXT_COL, fontsize=13)
    g.figure.patch.set_facecolor(BG_COLOR)
    for ax_pair in g.axes.flat:
        ax_pair.set_facecolor(CARD_BG)
        ax_pair.tick_params(colors=TEXT_COL, labelsize=7)
        ax_pair.xaxis.label.set_color(TEXT_COL)
        ax_pair.yaxis.label.set_color(TEXT_COL)
    g.figure.tight_layout()
    return g.figure


# --------------------------------------------------------------------------- #
#  BONUS 2. BUBBLE CHART — Year vs CO2, size = ndays (when available)         #
# --------------------------------------------------------------------------- #
def plot_bubble(df: pd.DataFrame) -> plt.Figure:
    """
    Bubble chart: x = decimal year, y = CO2 average,
    bubble size = absolute monthly change, colour = decade.
    """
    fig, ax = plt.subplots(figsize=(10, 5))

    work = df.copy().sort_values("decimal date").reset_index(drop=True)
    work["co2_change"] = work["average"].diff().abs().fillna(0.1)

    # Normalise bubble sizes
    size_raw = work["co2_change"].values
    sizes = np.interp(size_raw, (size_raw.min(), size_raw.max()), (10, 300))

    decades = sorted(work["decade"].unique())
    decade_colors = {d: PALETTE[i % len(PALETTE)] for i, d in enumerate(decades)}
    point_colors = work["decade"].map(decade_colors)

    sc = ax.scatter(
        work["decimal date"],
        work["average"],
        s=sizes,
        c=point_colors,
        alpha=0.65,
        edgecolors="none",
    )

    # Legend for decades
    handles = [
        plt.scatter([], [], s=60, c=decade_colors[d], alpha=0.8, edgecolors="none",
                    label=f"{int(d)}s")
        for d in decades
    ]
    legend = ax.legend(
        handles=handles, title="Decade", facecolor=CARD_BG,
        edgecolor=GRID_COL, labelcolor=TEXT_COL, fontsize=8,
        title_fontsize=9, ncol=2,
    )
    legend.get_title().set_color(TEXT_COL)

    ax.set_title("🫧 Bubble Chart — CO₂ Over Time (size = month-to-month change)", fontsize=12, pad=12)
    ax.set_xlabel("Year (decimal)")
    ax.set_ylabel("CO₂ Average (ppm)")
    _style_fig(fig, ax)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
#  CORRELATION HEATMAP                                                         #
# --------------------------------------------------------------------------- #
def plot_correlation(df: pd.DataFrame) -> plt.Figure:
    """Correlation matrix heatmap of all numeric columns."""
    numeric_cols = ["year", "month", "average", "deseasonalized", "sdev", "unc"]
    corr_df = df[numeric_cols].corr()

    fig, ax = plt.subplots(figsize=(8, 6))

    mask = np.triu(np.ones_like(corr_df, dtype=bool))
    sns.heatmap(
        corr_df,
        mask=mask,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        linewidths=0.5,
        linecolor=BG_COLOR,
        ax=ax,
        annot_kws={"size": 9, "color": TEXT_COL},
        cbar_kws={"shrink": 0.7},
    )

    ax.set_title("🔗 Feature Correlation Matrix", fontsize=13, pad=12)
    ax.tick_params(axis="x", colors=TEXT_COL, rotation=30, labelsize=9)
    ax.tick_params(axis="y", colors=TEXT_COL, rotation=0, labelsize=9)
    ax.title.set_color(TEXT_COL)
    cbar = ax.collections[0].colorbar
    cbar.ax.tick_params(colors=TEXT_COL)
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(CARD_BG)
    fig.tight_layout()
    return fig
