# 🌍 Mauna Loa CO₂ Explorer — Interactive Dashboard

> **Final University Project · Exploratory Data Analysis**
> Built with Python · Streamlit · Pandas · NumPy · Matplotlib · Seaborn

---

##  Project Overview

This dashboard provides a comprehensive **Exploratory Data Analysis (EDA)** of atmospheric
CO₂ measurements recorded at the **Mauna Loa Observatory, Hawaii** by NOAA's Global
Monitoring Laboratory. The dataset spans from **March 1958 to 2026**, making it one of
the longest continuous instrumental records of atmospheric CO₂ — the famous *Keeling Curve*.

---

## 🗂️ Project Structure

```
dashboard_project/
│
├── data/
│   └── co2_mm_mlo.csv          ← Original NOAA dataset (do not rename)
│
├── notebooks/
│   └── analysis.ipynb          ← Jupyter notebook for offline EDA
│
├── app.py                      ← Main Streamlit application entry point
├── charts.py                   ← All 12 visualisation functions
├── filters.py                  ← Sidebar filter widgets & filter logic
├── requirements.txt            ← Python package dependencies
└── README.md                   ← This file
```

---

## 📊 Charts Included

| # | Chart Type       | Description                                              |
|---|-----------------|----------------------------------------------------------|
| 1 | **Line Chart**   | Keeling Curve — monthly CO₂ with 12-month rolling trend |
| 2 | **Area Chart**   | Monthly vs. deseasonalised CO₂ filled areas              |
| 3 | **Bar Chart**    | Mean CO₂ per decade (horizontal)                         |
| 4 | **Histogram**    | Frequency distribution of CO₂ values + KDE              |
| 5 | **Pie Chart**    | Record share by decade                                   |
| 6 | **Scatter Plot** | Year vs. CO₂ coloured by decade                          |
| 7 | **Box Plot**     | CO₂ spread per calendar month                            |
| 8 | **Violin Plot**  | CO₂ distribution shape per decade                        |
| 9 | **Heatmap**      | Year × Month CO₂ pivot (seasonal pattern)                |
|10 | **Count Plot**   | Records per calendar month                               |
|⭐ | **Pair Plot**    | Pairwise relationships between key variables             |
|⭐ | **Bubble Chart** | CO₂ over time, bubble size = month-to-month change       |
|🔗 | **Corr. Matrix** | Feature correlation heatmap                              |

---

## 🎛️ Interactive Filters

All filters live in the **sidebar** and update every chart simultaneously:

| Filter | Type | Description |
|--------|------|-------------|
| Date Range | Slider | Filter by start/end year |
| Decade | Dropdown | Show only one decade at a time |
| CO₂ Range | Slider | Narrow ppm range |
| Months | Multi-select | Pick specific calendar months |
| Year Search | Text Input | Free-text year search |
| Reset Button | Button | Clear all filters at once |

---

## 📦 KPI Cards

Six KPI cards sit at the top of the dashboard and always reflect the **filtered** data:

- **Total Records** — count of observations in current filter
- **Mean CO₂** — average CO₂ (ppm)
- **Peak CO₂** — maximum recorded value
- **Lowest CO₂** — minimum recorded value
- **Years Covered** — span of years in filter
- **Total Rise** — first-to-last CO₂ change in selection

---

## 🚀 How to Run Locally

### 1. Prerequisites

- Python **3.9 or higher**
- `pip` package manager

### 2. Clone / Download the Project

```bash
# If using git
git clone <repo-url>
cd dashboard_project

# Or simply unzip the project folder and cd into it
```

### 3. (Recommended) Create a Virtual Environment

```bash
python -m venv .venv

# Activate:
# macOS / Linux
source .venv/bin/activate

# Windows (Command Prompt)
.venv\Scripts\activate.bat

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Launch the Dashboard

```bash
streamlit run app.py
```

Streamlit will print a local URL (typically `http://localhost:8501`).
Open it in your browser — the dashboard loads automatically.

---

## 🗃️ Dataset Details

| Field | Description |
|-------|-------------|
| `year` | Calendar year |
| `month` | Calendar month (1–12) |
| `decimal date` | Fractional year (e.g. 1958.2027) |
| `average` | Monthly mean CO₂ (ppm) |
| `deseasonalized` | Seasonally-adjusted CO₂ (ppm) |
| `ndays` | Number of days used in monthly mean (-1 = unavailable) |
| `sdev` | Standard deviation of daily means (-9.99 = unavailable) |
| `unc` | Uncertainty of monthly mean (-0.99 = unavailable) |

**Engineered columns added during preprocessing:**

| Column | Description |
|--------|-------------|
| `date` | `datetime` object (YYYY-MM-01) |
| `decade` | Decade group (1950, 1960, … 2020) |
| `season` | Winter / Spring / Summer / Autumn |
| `co2_yoy_change` | Year-over-year change (12-month diff) |

---

## ⚙️ Architecture Notes

- **`app.py`** — Streamlit page config, CSS, data loading (`@st.cache_data`), KPI cards, tab layout, and section rendering. Calls `render_filters()` and all `ch.plot_*()` functions.
- **`charts.py`** — Pure visualisation functions. Each function accepts a `pd.DataFrame` and returns a `plt.Figure`. No Streamlit calls inside — fully testable in isolation.
- **`filters.py`** — All sidebar widgets. Returns the filtered DataFrame. No chart code inside.
- **`requirements.txt`** — Minimal pinned dependencies.

---

## 💡 Key Findings (from full dataset)

1. **CO₂ has risen from ~315 ppm (1958) to over 424 ppm (2024)** — a 34% increase in 66 years.
2. **The annual seasonal cycle** (±~3 ppm) is driven by Northern Hemisphere plant growth.
3. **Year–CO₂ correlation r ≈ 0.99** — one of the strongest trends in environmental science.
4. **Decade-over-decade acceleration**: each 10-year period shows a steeper rate of rise.
5. **No month has been exempt** from the long-term trend — CO₂ is higher in every month of recent years than in the same month of any earlier decade.

---

## 📚 Data Source

NOAA Global Monitoring Laboratory — Mauna Loa Observatory
https://gml.noaa.gov/ccgg/trends/

---
