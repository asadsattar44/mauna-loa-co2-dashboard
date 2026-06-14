# =============================================================================
# filters.py — Sidebar filter components for the CO2 Dashboard
# =============================================================================
# Renders all Streamlit sidebar widgets and returns a filtered DataFrame.
# Every chart in the app receives the same filtered DataFrame so all visuals
# stay in sync.
# =============================================================================

import streamlit as st
import pandas as pd
import numpy as np


# --------------------------------------------------------------------------- #
#  Helper: month name mapping                                                   #
# --------------------------------------------------------------------------- #
MONTH_NAMES = {
    1: "January", 2: "February", 3: "March", 4: "April",
    5: "May", 6: "June", 7: "July", 8: "August",
    9: "September", 10: "October", 11: "November", 12: "December",
}


def render_filters(df: pd.DataFrame) -> pd.DataFrame:
    """
    Render all sidebar filter widgets and return the filtered DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        The preprocessed full dataset.

    Returns
    -------
    pd.DataFrame
        Subset of df after applying every active filter.
    """

    st.sidebar.markdown("## 🎛️ Dashboard Filters")
    st.sidebar.markdown("---")

    # ------------------------------------------------------------------ #
    #  1. RESET BUTTON  (placed first so it clears state before reading)  #
    # ------------------------------------------------------------------ #
    if st.sidebar.button("🔄 Reset All Filters", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

    st.sidebar.markdown("---")

    # ------------------------------------------------------------------ #
    #  2. DATE RANGE FILTER  (year slider)                                #
    # ------------------------------------------------------------------ #
    st.sidebar.markdown("### 📅 Date Range")
    year_min = int(df["year"].min())
    year_max = int(df["year"].max())

    year_range = st.sidebar.slider(
        "Select Year Range",
        min_value=year_min,
        max_value=year_max,
        value=(year_min, year_max),
        step=1,
        key="year_range",
    )

    st.sidebar.markdown("---")

    # ------------------------------------------------------------------ #
    #  3. CATEGORY DROPDOWN — decade grouping                             #
    # ------------------------------------------------------------------ #
    st.sidebar.markdown("### 🏷️ Decade")
    all_decades = sorted(df["decade"].unique().tolist())
    decade_labels = ["All Decades"] + [str(d) + "s" for d in all_decades]

    selected_decade_label = st.sidebar.selectbox(
        "Select Decade",
        options=decade_labels,
        index=0,
        key="decade_dropdown",
    )

    # ------------------------------------------------------------------ #
    #  4. NUMERICAL RANGE SLIDER — CO2 average ppm                        #
    # ------------------------------------------------------------------ #
    st.sidebar.markdown("### 🌡️ CO₂ Average (ppm)")
    co2_min = float(np.floor(df["average"].min()))
    co2_max = float(np.ceil(df["average"].max()))

    co2_range = st.sidebar.slider(
        "CO₂ Range (ppm)",
        min_value=co2_min,
        max_value=co2_max,
        value=(co2_min, co2_max),
        step=0.5,
        key="co2_range",
    )

    st.sidebar.markdown("---")

    # ------------------------------------------------------------------ #
    #  5. MULTI-SELECT FILTER — months                                     #
    # ------------------------------------------------------------------ #
    st.sidebar.markdown("### 📆 Months")
    all_months = list(range(1, 13))
    month_labels = [MONTH_NAMES[m] for m in all_months]

    selected_month_labels = st.sidebar.multiselect(
        "Select Month(s)",
        options=month_labels,
        default=month_labels,
        key="months_multiselect",
    )

    # Convert back to month numbers
    label_to_num = {v: k for k, v in MONTH_NAMES.items()}
    selected_months = [label_to_num[lbl] for lbl in selected_month_labels]

    st.sidebar.markdown("---")

    # ------------------------------------------------------------------ #
    #  6. TEXT SEARCH FILTER — year (numeric string match)                #
    # ------------------------------------------------------------------ #
    st.sidebar.markdown("### 🔍 Search Year")
    search_text = st.sidebar.text_input(
        "Type a year (e.g. 1990)",
        value="",
        placeholder="e.g. 2005",
        key="text_search",
    )

    st.sidebar.markdown("---")

    # ------------------------------------------------------------------ #
    #  APPLY ALL FILTERS                                                   #
    # ------------------------------------------------------------------ #
    filtered = df.copy()

    # Year range
    filtered = filtered[
        (filtered["year"] >= year_range[0]) & (filtered["year"] <= year_range[1])
    ]

    # Decade dropdown
    if selected_decade_label != "All Decades":
        selected_decade_val = int(selected_decade_label.replace("s", ""))
        filtered = filtered[filtered["decade"] == selected_decade_val]

    # CO2 numerical range
    filtered = filtered[
        (filtered["average"] >= co2_range[0]) & (filtered["average"] <= co2_range[1])
    ]

    # Month multi-select (guard against empty selection)
    if selected_months:
        filtered = filtered[filtered["month"].isin(selected_months)]

    # Text search — partial match on year string
    if search_text.strip():
        filtered = filtered[filtered["year"].astype(str).str.contains(search_text.strip())]

    # ------------------------------------------------------------------ #
    #  FILTER SUMMARY                                                      #
    # ------------------------------------------------------------------ #
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 Filter Summary")
    st.sidebar.metric("Records Selected", f"{len(filtered):,}")
    pct = len(filtered) / len(df) * 100 if len(df) > 0 else 0
    st.sidebar.caption(f"{pct:.1f}% of total {len(df):,} records")

    if len(filtered) == 0:
        st.sidebar.warning("⚠️ No records match current filters. Reset to continue.")

    return filtered
