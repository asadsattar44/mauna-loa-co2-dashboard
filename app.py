# =============================================================================
# app.py — Main Streamlit application: Mauna Loa CO2 Explorer Dashboard
# =============================================================================
# Run with:  streamlit run app.py
# =============================================================================

import streamlit as st
import pandas as pd
import numpy as np
import os
import warnings

warnings.filterwarnings("ignore")

# Local modules
from filters import render_filters
import charts as ch

# --------------------------------------------------------------------------- #
#  Page configuration (must be FIRST Streamlit call)                           #
# --------------------------------------------------------------------------- #
st.set_page_config(
    page_title="Mauna Loa CO₂ Explorer",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------------------------------- #
#  Custom CSS — dark professional theme                                         #
# --------------------------------------------------------------------------- #
st.markdown(
    """
    <style>
    /* ── global background ── */
    .stApp { background-color: #0E1117; color: #FAFAFA; }

    /* ── sidebar ── */
    section[data-testid="stSidebar"] {
        background-color: #161C27;
        border-right: 1px solid #2A3A50;
    }

    /* ── KPI cards ── */
    .kpi-card {
        background: linear-gradient(135deg, #1C2333 0%, #16213E 100%);
        border: 1px solid #2EC4B6;
        border-radius: 12px;
        padding: 18px 22px;
        text-align: center;
        box-shadow: 0 4px 15px rgba(46,196,182,0.15);
    }
    .kpi-title  { font-size: 0.78rem; color: #8A9BB5; letter-spacing: 1px; text-transform: uppercase; }
    .kpi-value  { font-size: 2.1rem; font-weight: 700; color: #2EC4B6; line-height: 1.1; }
    .kpi-delta  { font-size: 0.75rem; color: #FF9F1C; margin-top: 4px; }

    /* ── section headers ── */
    .section-header {
        font-size: 1.05rem;
        font-weight: 600;
        color: #2EC4B6;
        border-left: 4px solid #2EC4B6;
        padding-left: 10px;
        margin-bottom: 4px;
        margin-top: 10px;
    }

    /* ── chart containers ── */
    .chart-box {
        background: #1C2333;
        border: 1px solid #2A3A50;
        border-radius: 10px;
        padding: 12px;
        margin-bottom: 12px;
    }

    /* ── insight boxes ── */
    .insight-box {
        background: linear-gradient(135deg, #16213E, #0F3460);
        border-left: 4px solid #FF9F1C;
        border-radius: 8px;
        padding: 14px 18px;
        font-size: 0.85rem;
        color: #E0E6F0;
        margin: 6px 0;
    }

    /* ── metric labels ── */
    [data-testid="stMetricLabel"] { color: #8A9BB5 !important; font-size: 0.78rem !important; }
    [data-testid="stMetricValue"] { color: #2EC4B6 !important; }

    /* ── hide default menu ── */
    #MainMenu { visibility: hidden; }
    footer     { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------------------------------- #
#  Data loading & preprocessing                                                 #
# --------------------------------------------------------------------------- #
DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "co2_mm_mlo.csv")


@st.cache_data(show_spinner="Loading and preprocessing data…")
def load_data(path: str) -> pd.DataFrame:
    """
    Load the NOAA Mauna Loa CO2 dataset, skip comment lines,
    clean sentinel values, and engineer feature columns.
    """
    df = pd.read_csv(path, comment="#")
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # ── Rename for clarity ──
    df = df.rename(columns={"decimal_date": "decimal date"})

    # ── Replace sentinel values used by NOAA ──
    df["average"]       = df["average"].replace(-99.99, np.nan)
    df["deseasonalized"]= df["deseasonalized"].replace(-99.99, np.nan)
    df["ndays"]         = df["ndays"].replace(-1, np.nan)
    df["sdev"]          = df["sdev"].replace(-9.99, np.nan)
    df["unc"]           = df["unc"].replace(-0.99, np.nan)

    # ── Drop rows without a usable CO2 reading ──
    df = df.dropna(subset=["average"])

    # ── Feature engineering ──
    df["date"]   = pd.to_datetime(dict(year=df["year"], month=df["month"], day=1))
    df["decade"] = (df["year"] // 10) * 10
    df["season"] = df["month"].map({
        12: "Winter", 1: "Winter", 2: "Winter",
        3: "Spring", 4: "Spring", 5: "Spring",
        6: "Summer", 7: "Summer", 8: "Summer",
        9: "Autumn", 10: "Autumn", 11: "Autumn",
    })
    df["co2_yoy_change"] = df["average"].diff(12)   # 12-month year-over-year change

    df = df.sort_values("decimal date").reset_index(drop=True)
    return df


# --------------------------------------------------------------------------- #
#  Header                                                                       #
# --------------------------------------------------------------------------- #
def render_header() -> None:
    st.markdown(
        """
        <div style="text-align:center; padding: 10px 0 4px 0;">
            <h1 style="color:#2EC4B6; font-size:2.4rem; margin-bottom:2px;">
                🌍 Mauna Loa CO₂ Explorer
            </h1>
            <p style="color:#8A9BB5; font-size:0.95rem; max-width:700px; margin:0 auto;">
                Interactive exploratory analysis of atmospheric CO₂ measurements recorded at
                the Mauna Loa Observatory, Hawaii, from <b style="color:#FF9F1C;">1958 to 2026</b>.
                Use the sidebar filters to slice the data — every chart updates instantly.
            </p>
        </div>
        <hr style="border:1px solid #2A3A50; margin: 14px 0 6px 0;">
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------------------------------- #
#  KPI Cards                                                                    #
# --------------------------------------------------------------------------- #
def render_kpis(df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    """Display 6 KPI metric cards derived from the *filtered* DataFrame."""
    if df.empty:
        st.warning("No data available for KPI calculation with current filters.")
        return

    total    = len(df)
    avg_co2  = df["average"].mean()
    max_co2  = df["average"].max()
    min_co2  = df["average"].min()
    yr_span  = int(df["year"].max()) - int(df["year"].min()) + 1
    latest   = df.sort_values("decimal date").iloc[-1]["average"]

    # Rate of change (first vs last reading in selection)
    first_val = df.sort_values("decimal date").iloc[0]["average"]
    delta_ppm = latest - first_val

    cols = st.columns(6)
    cards = [
        ("Total Records",    f"{total:,}",          "filtered observations"),
        ("Mean CO₂",         f"{avg_co2:.2f} ppm",  "monthly average"),
        ("Peak CO₂",         f"{max_co2:.2f} ppm",  "highest recorded"),
        ("Lowest CO₂",       f"{min_co2:.2f} ppm",  "lowest recorded"),
        ("Years Covered",    f"{yr_span}",           "year span in filter"),
        ("Total Rise",       f"+{delta_ppm:.2f} ppm",f"first → last reading"),
    ]
    for col, (title, value, sub) in zip(cols, cards):
        col.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-title">{title}</div>
                <div class="kpi-value">{value}</div>
                <div class="kpi-delta">{sub}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("<br>", unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
#  Section label helper                                                         #
# --------------------------------------------------------------------------- #
def section(label: str) -> None:
    st.markdown(f'<div class="section-header">{label}</div>', unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
#  Insight helper                                                               #
# --------------------------------------------------------------------------- #
def insight(text: str) -> None:
    st.markdown(f'<div class="insight-box">💡 {text}</div>', unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
#  Guard: need data                                                             #
# --------------------------------------------------------------------------- #
def require_data(df: pd.DataFrame) -> bool:
    if df.empty:
        st.info("ℹ️ No records match the current filter combination. Try relaxing the filters.")
        return False
    return True


# --------------------------------------------------------------------------- #
#  MAIN                                                                         #
# --------------------------------------------------------------------------- #
def main() -> None:
    # ── Load data ──
    full_df = load_data(DATA_PATH)

    # ── Sidebar filters → filtered DataFrame ──
    filtered_df = render_filters(full_df)

    # ── Header ──
    render_header()

    # ── KPI cards ──
    render_kpis(filtered_df, full_df)

    if not require_data(filtered_df):
        return

    # ======================================================================= #
    #  TAB LAYOUT                                                               #
    # ======================================================================= #
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Trends",
        "📊 Distributions",
        "🗓️ Seasonal",
        "🔗 Correlations",
        "🌟 Bonus Charts",
    ])

    # ----------------------------------------------------------------------- #
    #  TAB 1 — TRENDS                                                          #
    # ----------------------------------------------------------------------- #
    with tab1:
        section("Keeling Curve — The Iconic CO₂ Trend")
        st.pyplot(ch.plot_line_chart(filtered_df), use_container_width=True)
        insight(
            f"CO₂ has risen from <b>{filtered_df['average'].iloc[0]:.1f} ppm</b> to "
            f"<b>{filtered_df['average'].iloc[-1]:.1f} ppm</b> across the selected window — "
            f"an increase of <b>{filtered_df['average'].iloc[-1]-filtered_df['average'].iloc[0]:.1f} ppm</b>. "
            "The orange dashed line shows the 12-month smoothed trend, removing seasonal noise."
        )

        st.markdown("<br>", unsafe_allow_html=True)
        section("Area Chart — Monthly vs. Deseasonalised")
        st.pyplot(ch.plot_area_chart(filtered_df), use_container_width=True)
        insight(
            "The orange filled area represents the <b>deseasonalised</b> signal — "
            "seasonal peaks (spring) and troughs (autumn) are removed, revealing the "
            "underlying anthropogenic growth trend more clearly."
        )

    # ----------------------------------------------------------------------- #
    #  TAB 2 — DISTRIBUTIONS                                                   #
    # ----------------------------------------------------------------------- #
    with tab2:
        c1, c2 = st.columns(2)

        with c1:
            section("Histogram — CO₂ Value Frequency")
            st.pyplot(ch.plot_histogram(filtered_df), use_container_width=True)
            insight("The distribution is right-skewed as recent high-CO₂ decades add weight to the upper tail.")

        with c2:
            section("Pie Chart — Record Share by Decade")
            st.pyplot(ch.plot_pie_chart(filtered_df), use_container_width=True)
            insight("Each slice represents the proportion of monthly observations falling in that decade.")

        st.markdown("<br>", unsafe_allow_html=True)
        section("Bar Chart — Mean CO₂ per Decade")
        st.pyplot(ch.plot_bar_chart(filtered_df), use_container_width=True)
        insight(
            f"The decade with the highest mean CO₂ in the current selection is "
            f"<b>{int(filtered_df.groupby('decade')['average'].mean().idxmax())}s</b>. "
            "Each decade shows a clearly higher baseline than the one before — "
            "reflecting the relentless accumulation of atmospheric CO₂."
        )

    # ----------------------------------------------------------------------- #
    #  TAB 3 — SEASONAL                                                        #
    # ----------------------------------------------------------------------- #
    with tab3:
        section("Box Plot — CO₂ by Calendar Month")
        st.pyplot(ch.plot_box(filtered_df), use_container_width=True)
        insight(
            "The seasonal cycle peaks in <b>May</b> (Northern Hemisphere spring, "
            "before plant growth absorbs CO₂) and dips in <b>September/October</b> "
            "(after peak photosynthesis). The spread within each box widens over time "
            "as inter-annual variability grows alongside the baseline."
        )

        st.markdown("<br>", unsafe_allow_html=True)
        section("Count Plot — Records per Month")
        st.pyplot(ch.plot_count(filtered_df), use_container_width=True)
        insight("Nearly equal record counts across months confirms the dataset is evenly sampled throughout each year.")

        st.markdown("<br>", unsafe_allow_html=True)
        section("Violin Plot — CO₂ Distribution by Decade")
        st.pyplot(ch.plot_violin(filtered_df), use_container_width=True)
        insight(
            "Wider violins indicate more data; the white dot marks the median. "
            "Notice how both the median and spread shift upwards with each decade."
        )

        st.markdown("<br>", unsafe_allow_html=True)
        section("Heatmap — Year × Month CO₂ Average")
        st.pyplot(ch.plot_heatmap(filtered_df), use_container_width=True)
        insight(
            "Bright rows correspond to recent high-CO₂ years. "
            "The vertical banding (brighter in spring) captures the annual seasonal cycle "
            "visible in every single year of the record."
        )

    # ----------------------------------------------------------------------- #
    #  TAB 4 — CORRELATIONS                                                    #
    # ----------------------------------------------------------------------- #
    with tab4:
        section("Scatter Plot — Year vs. CO₂ by Decade")
        st.pyplot(ch.plot_scatter(filtered_df), use_container_width=True)
        insight("The near-perfect linear positive correlation between year and CO₂ average is visible — each decade sits higher than the last with no overlap.")

        st.markdown("<br>", unsafe_allow_html=True)
        section("Correlation Matrix — All Numeric Features")
        st.pyplot(ch.plot_correlation(filtered_df), use_container_width=True)

        # Inline correlation insights
        numeric_cols = ["year", "month", "average", "deseasonalized"]
        corr_matrix = filtered_df[numeric_cols].corr()
        yr_co2_corr = corr_matrix.loc["year", "average"]
        insight(
            f"Year–CO₂ correlation: <b>r = {yr_co2_corr:.3f}</b> — extremely strong positive linear relationship. "
            "Month shows near-zero correlation with year (balanced sampling) but moderate correlation with "
            "average CO₂ (seasonal cycle)."
        )

        # Show correlation table
        with st.expander("📋 View Full Correlation Table"):
            st.dataframe(
                filtered_df[["year", "month", "average", "deseasonalized", "sdev", "unc"]]
                .corr()
                .style.background_gradient(cmap="coolwarm", axis=None)
                .format("{:.3f}"),
                use_container_width=True,
            )

    # ----------------------------------------------------------------------- #
    #  TAB 5 — BONUS CHARTS                                                    #
    # ----------------------------------------------------------------------- #
    with tab5:
        section("🫧 Bubble Chart — CO₂ vs. Time (bubble size = month-to-month Δ)")
        st.pyplot(ch.plot_bubble(filtered_df), use_container_width=True)
        insight(
            "Larger bubbles indicate a bigger month-to-month CO₂ jump. "
            "Occasional large bubbles often coincide with El Niño events or volcanic eruptions "
            "that temporarily disrupt biospheric carbon uptake."
        )

        st.markdown("<br>", unsafe_allow_html=True)
        section("🔗 Pair Plot — Relationships Between Key Variables")

        with st.spinner("Rendering pair plot (this takes a few seconds)…"):
            pair_fig = ch.plot_pair(filtered_df)

        if pair_fig:
            st.pyplot(pair_fig, use_container_width=True)
            insight(
                "Diagonal KDE curves show each variable's distribution; "
                "off-diagonal scatters reveal pairwise relationships. "
                "The strong year–average diagonal confirms the long-term CO₂ trend."
            )
        else:
            st.info("Need at least 10 records and 2 decades to render the pair plot.")

    # ----------------------------------------------------------------------- #
    #  RAW DATA EXPLORER                                                        #
    # ----------------------------------------------------------------------- #
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("---")
    section("🗃️ Raw Data Explorer")

    with st.expander("Browse Filtered Dataset"):
        display_cols = ["year", "month", "decimal date", "average",
                        "deseasonalized", "ndays", "sdev", "unc", "decade", "season"]
        st.dataframe(
            filtered_df[display_cols].reset_index(drop=True),
            use_container_width=True,
            height=320,
        )
        st.caption(f"{len(filtered_df):,} records displayed")

        # Download
        csv_bytes = filtered_df.to_csv(index=False).encode()
        st.download_button(
            label="⬇️ Download Filtered CSV",
            data=csv_bytes,
            file_name="co2_filtered.csv",
            mime="text/csv",
        )

    # ── Footer ──
    st.markdown(
        """
        <hr style="border:1px solid #2A3A50; margin-top:30px;">
        <p style="text-align:center; color:#3A4A60; font-size:0.75rem; margin:0;">
            Data source: NOAA Global Monitoring Laboratory — Mauna Loa Observatory, Hawaii.
            Dashboard built with Streamlit · Pandas · NumPy · Matplotlib · Seaborn
        </p>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
