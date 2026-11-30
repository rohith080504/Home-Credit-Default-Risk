"""
Home Credit Risk & Repayment Analytics Dashboard
================================================
Run locally : streamlit run dashboard.py
Dataset     : visualisation project.csv  (same folder as this script)
"""

from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Home Credit Risk & Repayment Analytics",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# HIGH-CONTRAST INSTITUTIONAL FINANCE PALETTE
# ─────────────────────────────────────────────────────────────────────────────
NAVY_PRIMARY    = "#0F2942"   # deep institutional navy (Paid on Time / Primary)
TEAL_ACCENT     = "#0D6E6E"   # crisp financial teal (Secondary / Neutral)
CRIMSON_RISK    = "#C0392B"   # clear risk crimson (Defaulted / High Risk)
AMBER_WARN      = "#D97706"   # warm amber (Moderate Risk)
SLATE_MID       = "#3B6E8C"   # steel blue (Categorical slice)
TEXT_DARK       = "#0F172A"   # near-black slate for razor-sharp readability
TEXT_MUTED      = "#475569"   # high-contrast slate gray
BG_PAGE         = "#F4F6F9"   # clean cool-gray canvas
BG_CARD         = "#FFFFFF"   # pure white card surface
BORDER_LIGHT    = "#CBD5E1"   # crisp card border
PLOTLY_TEMPLATE = "plotly_white"

OUTCOME_MAP    = {0: "Paid on Time", 1: "Defaulted"}
OUTCOME_COLORS = {
    "Paid on Time": NAVY_PRIMARY,
    "Defaulted": CRIMSON_RISK,
}

# ─────────────────────────────────────────────────────────────────────────────
# BULLETPROOF HIGH-CONTRAST LIGHT THEME CSS
# Overrides Streamlit Dark Mode variables, Tabs, Pills, Radios, Selectboxes & Cards
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
/* 1. Override Streamlit root CSS variables so dark-mode OS/browsers render crisp light UI */
:root {{
    --primary-color: {NAVY_PRIMARY};
    --background-color: {BG_PAGE};
    --secondary-background-color: #FFFFFF;
    --text-color: {TEXT_DARK};
}}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stHeader"] {{
    background-color: {BG_PAGE} !important;
    color: {TEXT_DARK} !important;
}}

/* 2. Force dark legible text on all headings, markdown containers, and widget labels */
h1, h2, h3, h4, h5, h6,
.stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown span,
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span,
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p,
label, .stCheckbox label, .stRadio label {{
    color: {TEXT_DARK} !important;
}}

/* 3. Sidebar surface and typography */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div:first-child {{
    background-color: #FFFFFF !important;
    border-right: 1px solid {BORDER_LIGHT} !important;
}}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] span {{
    color: {TEXT_DARK} !important;
}}

.sidebar-banner {{
    background: {NAVY_PRIMARY} !important;
    padding: 16px 18px;
    border-radius: 8px;
    margin-bottom: 14px;
}}
.sidebar-banner-title {{
    font-size: 1.05rem !important;
    font-weight: 700 !important;
    color: #FFFFFF !important;
}}
.sidebar-banner-sub {{
    font-size: 0.78rem !important;
    color: #E2E8F0 !important;
    margin-top: 3px;
}}

/* 4. Sidebar Filter Ribbons — high-contrast visible border & background even before hover */
[data-testid="stSidebar"] [role="radiogroup"] {{
    display: flex !important;
    flex-wrap: wrap !important;
    gap: 6px !important;
}}
[data-testid="stSidebar"] [role="radiogroup"] > label {{
    background-color: #EEF2F6 !important;
    border: 1.5px solid #94A3B8 !important;
    border-radius: 999px !important;
    padding: 4px 12px !important;
    margin: 0 !important;
    cursor: pointer !important;
    transition: all 0.15s ease;
}}
[data-testid="stSidebar"] [role="radiogroup"] > label:hover {{
    background-color: #DCE5F0 !important;
    border-color: {NAVY_PRIMARY} !important;
}}
[data-testid="stSidebar"] [role="radiogroup"] > label[data-checked="true"],
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) {{
    background-color: {NAVY_PRIMARY} !important;
    border-color: {NAVY_PRIMARY} !important;
}}
[data-testid="stSidebar"] [role="radiogroup"] > label[data-checked="true"] p,
[data-testid="stSidebar"] [role="radiogroup"] > label[data-checked="true"] span,
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) p,
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) span {{
    color: #FFFFFF !important;
    font-weight: 700 !important;
}}
/* Hide the tiny default radio circle inside sidebar pill ribbons for a clean ribbon look */
[data-testid="stSidebar"] [role="radiogroup"] > label > div:first-child {{
    display: none !important;
}}

/* Also style st.pills if rendered anywhere */
button[data-testid="stBaseButton-pills"],
button[kind="pills"] {{
    background-color: #EEF2F6 !important;
    color: {TEXT_DARK} !important;
    border: 1.5px solid #94A3B8 !important;
    border-radius: 999px !important;
}}
button[data-testid="stBaseButton-pills"] *,
button[kind="pills"] * {{
    color: {TEXT_DARK} !important;
}}
button[data-testid="stBaseButton-pillsActive"],
button[kind="pillsActive"] {{
    background-color: {NAVY_PRIMARY} !important;
    color: #FFFFFF !important;
    border: 1.5px solid {NAVY_PRIMARY} !important;
    border-radius: 999px !important;
}}
button[data-testid="stBaseButton-pillsActive"] *,
button[kind="pillsActive"] * {{
    color: #FFFFFF !important;
}}

/* Reset button in sidebar */
[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"],
[data-testid="stSidebar"] button[kind="secondary"] {{
    background-color: #F8FAFC !important;
    color: {NAVY_PRIMARY} !important;
    border: 1.5px solid {NAVY_PRIMARY} !important;
    font-weight: 700 !important;
}}
[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] *,
[data-testid="stSidebar"] button[kind="secondary"] * {{
    color: {NAVY_PRIMARY} !important;
}}

/* 5. Main Navigation Tabs — dark slate text on light tab pills, white text on active navy tab */
[data-baseweb="tab-list"] {{
    gap: 6px !important;
    background-color: transparent !important;
    border-bottom: 2px solid {BORDER_LIGHT} !important;
}}
button[data-baseweb="tab"] {{
    background-color: #E2E8F0 !important;
    color: {TEXT_DARK} !important;
    border: 1px solid #CBD5E1 !important;
    border-bottom: none !important;
    border-radius: 8px 8px 0 0 !important;
    font-weight: 700 !important;
    padding: 9px 16px !important;
}}
button[data-baseweb="tab"] p,
button[data-baseweb="tab"] span,
button[data-baseweb="tab"] div {{
    color: {TEXT_DARK} !important;
    font-weight: 700 !important;
}}
button[data-baseweb="tab"]:hover {{
    background-color: #CBD5E1 !important;
}}
button[data-baseweb="tab"][aria-selected="true"] {{
    background-color: {NAVY_PRIMARY} !important;
    border-color: {NAVY_PRIMARY} !important;
}}
button[data-baseweb="tab"][aria-selected="true"] p,
button[data-baseweb="tab"][aria-selected="true"] span,
button[data-baseweb="tab"][aria-selected="true"] div {{
    color: #FFFFFF !important;
}}

/* Selectbox & dropdown readability */
[data-baseweb="select"] > div {{
    background-color: #FFFFFF !important;
    color: {TEXT_DARK} !important;
    border: 1px solid #94A3B8 !important;
}}
[data-baseweb="select"] span,
[data-baseweb="select"] div {{
    color: {TEXT_DARK} !important;
}}

/* 6. Presentation slide cards */
.slide-card {{
    background-color: {BG_CARD} !important;
    border: 1px solid {BORDER_LIGHT} !important;
    border-top: 4px solid {NAVY_PRIMARY} !important;
    border-radius: 8px;
    padding: 22px 26px;
    margin-bottom: 18px;
    box-shadow: 0 1px 4px rgba(15, 23, 42, 0.06);
}}
.slide-tag {{
    font-size: 0.76rem !important;
    font-weight: 700 !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: {TEAL_ACCENT} !important;
    margin-bottom: 4px;
}}
.slide-heading {{
    font-size: 1.32rem !important;
    font-weight: 800 !important;
    color: {TEXT_DARK} !important;
    margin-bottom: 10px;
}}
.slide-text {{
    font-size: 0.94rem !important;
    color: {TEXT_DARK} !important;
    line-height: 1.65;
}}
.slide-text strong {{
    color: {TEXT_DARK} !important;
}}

/* Finding highlight cards */
.finding-box {{
    background-color: {BG_CARD} !important;
    border: 1px solid {BORDER_LIGHT} !important;
    border-left: 5px solid {CRIMSON_RISK} !important;
    border-radius: 8px;
    padding: 16px 20px;
    margin-bottom: 12px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
}}
.finding-box.teal {{
    border-left-color: {TEAL_ACCENT} !important;
}}
.finding-label {{
    font-size: 0.75rem !important;
    font-weight: 700 !important;
    text-transform: uppercase;
    color: {TEXT_MUTED} !important;
    letter-spacing: 0.05em;
}}
.finding-metric {{
    font-size: 1.38rem !important;
    font-weight: 800 !important;
    color: {TEXT_DARK} !important;
    margin: 4px 0;
}}
.finding-detail {{
    font-size: 0.88rem !important;
    color: {TEXT_DARK} !important;
    line-height: 1.5;
}}

/* KPI cards */
.kpi-card {{
    background-color: {BG_CARD} !important;
    border: 1px solid {BORDER_LIGHT} !important;
    border-left: 5px solid {NAVY_PRIMARY} !important;
    border-radius: 8px;
    padding: 16px 20px;
    box-shadow: 0 1px 4px rgba(15, 23, 42, 0.05);
    margin-bottom: 12px;
}}
.kpi-card.risk {{
    border-left-color: {CRIMSON_RISK} !important;
}}
.kpi-title {{
    font-size: 0.76rem !important;
    font-weight: 700 !important;
    color: {TEXT_MUTED} !important;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}}
.kpi-value {{
    font-size: 1.65rem !important;
    font-weight: 800 !important;
    color: {TEXT_DARK} !important;
    margin: 4px 0 2px 0;
}}
.kpi-sub {{
    font-size: 0.82rem !important;
    color: {TEXT_MUTED} !important;
}}

/* Section headers & subtitles */
.section-header {{
    font-size: 1.15rem !important;
    font-weight: 700 !important;
    color: {TEXT_DARK} !important;
    padding-bottom: 6px;
    border-bottom: 2px solid {NAVY_PRIMARY};
    margin-top: 24px;
    margin-bottom: 6px;
}}
.chart-subtitle {{
    font-size: 0.86rem !important;
    color: {TEXT_MUTED} !important;
    margin-bottom: 12px;
}}

/* Analyst commentary box */
.commentary-box {{
    background-color: {BG_CARD} !important;
    border: 1px solid {BORDER_LIGHT} !important;
    border-left: 4px solid {TEAL_ACCENT} !important;
    padding: 12px 16px;
    border-radius: 6px;
    font-size: 0.9rem !important;
    color: {TEXT_DARK} !important;
    margin: 8px 0 20px 0;
    line-height: 1.55;
}}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# DATA LOADING & FEATURE PREPARATION
# ─────────────────────────────────────────────────────────────────────────────
CSV_PATH = Path(__file__).parent / "visualisation project.csv"


@st.cache_data(show_spinner="Loading dataset...")
def load_data() -> pd.DataFrame:
    if not CSV_PATH.exists():
        st.error(
            f"Dataset not found: `{CSV_PATH.name}` was not found in `{CSV_PATH.parent}`. "
            "Please place `visualisation project.csv` in the same folder as `dashboard.py`."
        )
        st.stop()

    df = pd.read_csv(CSV_PATH)
    df["outcome_label"] = df["default_status"].map(OUTCOME_MAP)

    # Recency buckets
    def recency_bucket(series_abs):
        bins   = [-1, 182, 365, 1095, 999_999]
        labels = ["0–6 Months", "6–12 Months", "1–3 Years", "3+ Years"]
        return pd.cut(series_abs, bins=bins, labels=labels).astype(str)

    for col in ["days_since_last_active_loan", "prev_days_since_last_app"]:
        abs_col = col + "_abs"
        df[abs_col] = df[col].where(df[col] == -9999, df[col].abs())
        df[col + "_bucket"] = np.where(
            df[col] == -9999,
            "No History",
            recency_bucket(df[abs_col]).values,
        )

    # Age groups
    df["age_group"] = pd.cut(
        df["YEARS_BIRTH"],
        bins=[0, 25, 35, 45, 55, 65, 100],
        labels=["<25", "25–34", "35–44", "45–54", "55–64", "65+"],
    ).astype(str)

    # Employment status
    df["employment_status"] = np.where(
        df["is_retired_or_unemployed"] == 1,
        "Retired / Unemployed",
        "Employed",
    )

    # Region tier
    df["region_tier"] = df["REGION_RATING_CLIENT"].map({
        1: "Tier 1 (Major Metro)",
        2: "Tier 2 (Mid-Sized City)",
        3: "Tier 3 (Rural / Lower Income)",
    })

    # Asset ownership profile
    df["asset_profile"] = np.where(
        (df["owns_house"] == "Y") & (df["owns_car"] == "Y"),
        "House & Car",
        np.where(
            df["owns_house"] == "Y",
            "House Only",
            np.where(df["owns_car"] == "Y", "Car Only", "Neither"),
        ),
    )

    # Phone & ID stability
    df["phone_stability"] = pd.cut(
        df["years_last_phone_change"],
        bins=[-1, 0.5, 2, 5, 100],
        labels=["<6 Months", "6 Mo–2 Yrs", "2–5 Yrs", "5+ Yrs"],
    ).astype(str)

    df["id_stability"] = pd.cut(
        df["YEARS_ID_PUBLISH"],
        bins=[-1, 2, 5, 10, 100],
        labels=["0–2 Yrs", "2–5 Yrs", "5–10 Yrs", "10+ Yrs"],
    ).astype(str)

    # Credit-to-goods tiers
    df["ctg_tier"] = pd.cut(
        df["credit_to_goods_ratio"],
        bins=[0, 0.8, 1.0, 1.2, 1.5, 100],
        labels=["<0.8 (Down Pmt)", "0.8–1.0", "1.0–1.2", "1.2–1.5", ">1.5 (Over-Financed)"],
    ).astype(str)

    # External credit score deciles
    df["ext_decile"] = pd.qcut(
        df["ext_sources_mean"],
        q=10,
        labels=[f"D{i}" for i in range(1, 11)],
        duplicates="drop",
    ).astype(str)

    # Bureau loan count buckets
    df["bureau_bucket"] = pd.cut(
        df["total_bureau_loans"],
        bins=[-1, 0, 2, 5, 10, 999],
        labels=["No Bureau History", "1–2 Loans", "3–5 Loans", "6–10 Loans", "10+ Loans"],
    ).astype(str)

    # Active loan ratio tiers
    df["active_ratio_tier"] = np.where(
        df["total_bureau_loans"] == 0,
        "No Bureau History",
        pd.cut(
            df["active_loan_ratio"],
            bins=[-0.001, 0, 0.33, 0.67, 1.001],
            labels=["0% Active", "1–33%", "34–67%", "68–100%"],
        ).astype(str),
    )

    # Credit card utilization tiers
    cond_cc = [
        df["cc_total_cards"] == 0,
        df["cc_max_utilization_ratio"] <= 0,
        df["cc_max_utilization_ratio"] <= 0.30,
        df["cc_max_utilization_ratio"] <= 0.75,
        df["cc_max_utilization_ratio"] <= 1.00,
    ]
    choice_cc = ["No Card", "0%", "1–30%", "30–75%", "75–100%"]
    df["util_tier"] = np.select(cond_cc, choice_cc, default=">100% (Over Limit)")

    # Installment payment ratio tiers
    cond_ipr = [
        df["total_installments_paid"] == 0,
        df["installment_payment_ratio"] < 0.95,
        df["installment_payment_ratio"] < 1.0,
        df["installment_payment_ratio"] == 1.0,
    ]
    choice_ipr = ["No Installment History", "<0.95 (Underpaying)", "0.95–0.999 (Near)", "1.0 (Exact)"]
    df["ipr_tier"] = np.select(cond_ipr, choice_ipr, default=">1.0 (Overpaying)")

    # Max days late tiers
    df["late_tier"] = np.where(
        df["total_installments_paid"] == 0,
        "No History",
        pd.cut(
            df["max_days_late"],
            bins=[-1, 0, 7, 30, 90, 99999],
            labels=["0 Days (Never Late)", "1–7 Days", "8–30 Days", "31–90 Days", "90+ Days"],
        ).astype(str),
    )

    # Previous rejection ratio tiers
    df["rej_tier"] = np.where(
        df["prev_total_applications"] == 0,
        "No Prior Apps",
        pd.cut(
            df["prev_rejection_ratio"],
            bins=[-0.001, 0, 0.25, 0.5, 0.75, 1.001],
            labels=["0% Rejections", "1–25%", "26–50%", "51–75%", "76–100%"],
        ).astype(str),
    )

    # Loan size jump vs previous average application
    jump_ratio = df["loan_amount"] / df["prev_avg_amt_applied"].replace(0, np.nan)
    df["loan_jump_tier"] = np.where(
        df["prev_total_applications"] == 0,
        "First-Time Client",
        pd.cut(
            jump_ratio,
            bins=[0, 1.0, 2.0, 4.0, 10000],
            labels=["<=1x Past Avg", "1x–2x Past Avg", "2x–4x Past Avg", ">4x Past Avg"],
        ).astype(str),
    )

    # Prior high-interest loans
    df["high_yield_tier"] = np.where(
        df["prev_total_applications"] == 0,
        "First-Time Client",
        np.where(
            df["prev_high_yield_count"] == 0,
            "0 High-Interest",
            np.where(df["prev_high_yield_count"] <= 2, "1–2 High-Interest", "3+ High-Interest"),
        ),
    )

    return df


df = load_data()


# ─────────────────────────────────────────────────────────────────────────────
# CHART & UI HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def ribbon_filter(label: str, options: list, key: str) -> list:
    """
    Renders horizontal pill-styled radio ribbons that are 100% visible
    at all times across every Streamlit version and browser theme.
    """
    all_opts = ["All"] + list(options)
    choice = st.radio(label, options=all_opts, horizontal=True, key=key)
    return list(options) if (not choice or choice == "All") else [choice]


def default_rate_by(data: pd.DataFrame, col: str, order: list = None, sort_desc: bool = True) -> pd.DataFrame:
    grp = data.groupby(col, observed=False).agg(
        total=("default_status", "count"),
        defaults=("default_status", "sum"),
    ).reset_index()
    grp["default_rate"] = np.where(
        grp["total"] > 0,
        (grp["defaults"] / grp["total"] * 100).round(2),
        0.0,
    )
    if order:
        grp[col] = pd.Categorical(grp[col], categories=order, ordered=True)
        grp = grp.sort_values(col)
    elif sort_desc:
        grp = grp.sort_values("default_rate", ascending=False)
    return grp


def kpi_html(title: str, value: str, subtitle: str = "", risk: bool = False) -> str:
    cls = "kpi-card risk" if risk else "kpi-card"
    return f"""
    <div class="{cls}">
        <div class="kpi-title">{title}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-sub">{subtitle}</div>
    </div>"""


def section(title: str, subtitle: str = ""):
    st.markdown(f'<div class="section-header">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="chart-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def commentary(text: str):
    st.markdown(f'<div class="commentary-box">{text}</div>', unsafe_allow_html=True)


def style_axes(fig: go.Figure, x_title: str = "", y_title: str = "") -> go.Figure:
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Inter, sans-serif", color=TEXT_DARK, size=12),
        title_font=dict(size=15, color=TEXT_DARK),
    )
    fig.update_xaxes(
        title_text=x_title,
        title_font=dict(color=TEXT_DARK, size=12),
        tickfont=dict(color=TEXT_DARK, size=11),
        gridcolor="#E2E8F0",
        automargin=True,
    )
    fig.update_yaxes(
        title_text=y_title,
        title_font=dict(color=TEXT_DARK, size=12),
        tickfont=dict(color=TEXT_DARK, size=11),
        gridcolor="#E2E8F0",
        automargin=True,
    )
    return fig


def kde_density_curve(
    data: pd.DataFrame,
    col: str,
    title: str,
    x_label: str,
    clip_upper_q: float = 0.99,
    fmt: str = ",.0f",
    height: int = 390,
) -> go.Figure:
    upper_cap = float(data[col].quantile(clip_upper_q)) if clip_upper_q < 1.0 else float(data[col].max())
    lower_cap = float(data[col].min())
    if upper_cap <= lower_cap:
        upper_cap = lower_cap + 1.0

    x_grid = np.linspace(lower_cap, upper_cap, 220)
    fig = go.Figure()

    for outcome, color, fill_rgba in [
        ("Paid on Time", NAVY_PRIMARY, "rgba(15, 41, 66, 0.16)"),
        ("Defaulted", CRIMSON_RISK, "rgba(192, 57, 43, 0.18)"),
    ]:
        vals = data.loc[data["outcome_label"] == outcome, col].dropna().values
        vals = vals[(vals >= lower_cap) & (vals <= upper_cap)]
        if len(vals) < 10:
            continue

        if len(vals) > 8000:
            rng = np.random.default_rng(42)
            vals = rng.choice(vals, size=8000, replace=False)

        std = np.std(vals, ddof=1)
        if std <= 0:
            continue
        bw = 1.06 * std * (len(vals) ** (-0.2))
        diffs = (x_grid[:, None] - vals[None, :]) / bw
        density = np.mean(np.exp(-0.5 * diffs ** 2), axis=1) / (bw * np.sqrt(2 * np.pi))

        med_val = float(np.median(vals))
        fig.add_trace(
            go.Scatter(
                x=x_grid,
                y=density,
                mode="lines",
                name=f"{outcome} (Median: {med_val:{fmt}})",
                line=dict(color=color, width=3),
                fill="tozeroy",
                fillcolor=fill_rgba,
                hovertemplate=(
                    f"<b>{outcome}</b><br>"
                    f"{x_label}: %{{x:{fmt}}}<br>"
                    "Relative Density: %{y:.6f}<extra></extra>"
                ),
            )
        )
        fig.add_vline(
            x=med_val,
            line_dash="dash",
            line_color=color,
            line_width=1.8,
        )

    fig = style_axes(fig, x_title=x_label, y_title="Probability Density")
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=TEXT_DARK)),
        height=height,
        margin=dict(l=20, r=20, t=65, b=40),
        legend=dict(
            title="",
            orientation="h",
            yanchor="bottom",
            y=1.02,
            x=0,
            font=dict(color=TEXT_DARK, size=11),
        ),
    )
    return fig


def donut_chart(
    data: pd.DataFrame,
    col: str,
    title: str,
    color_map: dict = None,
    height: int = 370,
) -> go.Figure:
    grp = data.groupby(col, observed=False).agg(
        applicants=("default_status", "count"),
        defaults=("default_status", "sum"),
    ).reset_index()
    grp["default_rate"] = np.where(
        grp["applicants"] > 0,
        (grp["defaults"] / grp["applicants"] * 100).round(1),
        0.0,
    )
    grp = grp.sort_values("applicants", ascending=False)

    palette = [NAVY_PRIMARY, TEAL_ACCENT, SLATE_MID, AMBER_WARN, CRIMSON_RISK, "#64748B"]
    colors = [color_map[v] for v in grp[col]] if color_map else palette[: len(grp)]

    fig = go.Figure(
        go.Pie(
            labels=grp[col],
            values=grp["applicants"],
            hole=0.48,
            marker=dict(colors=colors, line=dict(color="#FFFFFF", width=2)),
            textinfo="percent+label",
            textposition="outside",
            textfont=dict(color=TEXT_DARK, size=11),
            customdata=np.stack([grp["default_rate"], grp["defaults"]], axis=-1),
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Applicants: %{value:,} (%{percent})<br>"
                "Default Rate: %{customdata[0]:.1f}% (%{customdata[1]:,} defaults)<extra></extra>"
            ),
        )
    )
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=TEXT_DARK)),
        template=PLOTLY_TEMPLATE,
        paper_bgcolor="#FFFFFF",
        height=height,
        showlegend=False,
        margin=dict(l=30, r=30, t=60, b=35),
        font=dict(family="Inter, sans-serif", color=TEXT_DARK),
    )
    return fig


def rate_volume_combo(grp: pd.DataFrame, x_col: str, title: str, height: int = 390) -> go.Figure:
    max_rate = float(grp["default_rate"].max()) if len(grp) > 0 else 10.0
    max_vol  = float(grp["total"].max()) if len(grp) > 0 else 100.0

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(
            x=grp[x_col],
            y=grp["default_rate"],
            name="Default Rate (%)",
            marker_color=CRIMSON_RISK,
            opacity=0.88,
            text=grp["default_rate"].apply(lambda v: f"{v:.1f}%"),
            textposition="outside",
            textfont=dict(color=TEXT_DARK, size=11),
            cliponaxis=False,
            hovertemplate="<b>%{x}</b><br>Default Rate: %{y:.1f}%<extra></extra>",
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=grp[x_col],
            y=grp["total"],
            name="Applicant Volume",
            mode="lines+markers",
            line=dict(color=NAVY_PRIMARY, width=2.5),
            marker=dict(size=8, color=NAVY_PRIMARY),
            hovertemplate="<b>%{x}</b><br>Applicants: %{y:,}<extra></extra>",
        ),
        secondary_y=True,
    )

    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=TEXT_DARK)),
        template=PLOTLY_TEMPLATE,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        height=height,
        margin=dict(l=20, r=20, t=65, b=45),
        font=dict(family="Inter, sans-serif", color=TEXT_DARK),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(color=TEXT_DARK)),
    )
    fig.update_xaxes(
        tickfont=dict(color=TEXT_DARK, size=11),
        tickangle=-15 if len(grp) > 4 else 0,
        automargin=True,
    )
    fig.update_yaxes(
        title_text="Default Rate (%)",
        title_font=dict(color=CRIMSON_RISK, size=12),
        tickfont=dict(color=TEXT_DARK, size=11),
        range=[0, max(max_rate * 1.28, 1.0)],
        gridcolor="#E2E8F0",
        secondary_y=False,
    )
    fig.update_yaxes(
        title_text="Applicants",
        title_font=dict(color=NAVY_PRIMARY, size=12),
        tickfont=dict(color=TEXT_DARK, size=11),
        range=[0, max(max_vol * 1.25, 10.0)],
        showgrid=False,
        secondary_y=True,
    )
    return fig


def single_bar(
    grp: pd.DataFrame,
    x_col: str,
    title: str,
    horizontal: bool = False,
    height: int = 380,
    color: str = CRIMSON_RISK,
) -> go.Figure:
    plot_df = grp.iloc[::-1] if horizontal else grp
    max_rate = float(plot_df["default_rate"].max()) if len(plot_df) > 0 else 10.0
    upper = max(max_rate * 1.26, 1.0)

    if horizontal:
        fig = go.Figure(
            go.Bar(
                x=plot_df["default_rate"],
                y=plot_df[x_col],
                orientation="h",
                marker_color=color,
                text=plot_df.apply(lambda r: f"{r['default_rate']:.1f}% ({r['total']:,})", axis=1),
                textposition="outside",
                textfont=dict(color=TEXT_DARK, size=11),
                cliponaxis=False,
                hovertemplate="<b>%{y}</b><br>Default Rate: %{x:.1f}%<extra></extra>",
            )
        )
        fig = style_axes(fig, x_title="Default Rate (%)", y_title="")
        fig.update_xaxes(range=[0, max(max_rate * 1.38, 1.0)])
    else:
        fig = go.Figure(
            go.Bar(
                x=plot_df[x_col],
                y=plot_df["default_rate"],
                marker_color=color,
                text=plot_df["default_rate"].apply(lambda v: f"{v:.1f}%"),
                textposition="outside",
                textfont=dict(color=TEXT_DARK, size=11),
                cliponaxis=False,
                customdata=plot_df["total"],
                hovertemplate="<b>%{x}</b><br>Default Rate: %{y:.1f}%<br>Applicants: %{customdata:,}<extra></extra>",
            )
        )
        fig = style_axes(fig, x_title="", y_title="Default Rate (%)")
        fig.update_yaxes(range=[0, upper])
        if len(plot_df) > 4:
            fig.update_xaxes(tickangle=-18)

    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=TEXT_DARK)),
        height=height,
        margin=dict(l=20, r=25, t=55, b=40),
        showlegend=False,
    )
    return fig


def violin_compare(data: pd.DataFrame, y_col: str, title: str, y_label: str, height: int = 370) -> go.Figure:
    fig = px.violin(
        data,
        y=y_col,
        x="outcome_label",
        color="outcome_label",
        color_discrete_map=OUTCOME_COLORS,
        category_orders={"outcome_label": ["Paid on Time", "Defaulted"]},
        box=True,
        points=False,
        title=title,
    )
    fig = style_axes(fig, x_title="", y_title=y_label)
    fig.update_layout(
        height=height,
        showlegend=False,
        margin=dict(l=20, r=20, t=55, b=35),
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR — HIGH-CONTRAST VISIBLE RIBBON FILTERS + RESET BUTTON
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-banner">
        <div class="sidebar-banner-title">Home Credit Risk Analytics</div>
        <div class="sidebar-banner-sub">50,000 Borrower Portfolio</div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Reset All Filters", use_container_width=True):
        for k in ["rib_loan", "rib_fin", "rib_inc", "rib_reg", "rib_emp", "rib_scope"]:
            st.session_state[k] = "All"
        st.rerun()

    st.markdown("### Portfolio Segment Ribbons")

    sel_loan_type = ribbon_filter(
        "Contract Type",
        sorted(df["loan_type"].unique()),
        key="rib_loan",
    )
    sel_financing = ribbon_filter(
        "Financing Structure",
        sorted(df["financing_type"].unique()),
        key="rib_fin",
    )
    sel_income = ribbon_filter(
        "Income Source",
        ["Working", "Commercial associate", "Pensioner", "State servant"],
        key="rib_inc",
    )
    sel_region = ribbon_filter(
        "Region Rating",
        ["Tier 1 (Major Metro)", "Tier 2 (Mid-Sized City)", "Tier 3 (Rural / Lower Income)"],
        key="rib_reg",
    )
    sel_emp = ribbon_filter(
        "Employment Status",
        ["Employed", "Retired / Unemployed"],
        key="rib_emp",
    )

    st.markdown("### Credit Record Scope")
    scope_choice = ribbon_filter(
        "History Availability",
        ["Has Bureau History", "Has Credit Card", "Has Prior Applications"],
        key="rib_scope",
    )

# Apply filters
mask = (
    df["loan_type"].isin(sel_loan_type)
    & df["financing_type"].isin(sel_financing)
    & df["region_tier"].isin(sel_region)
    & df["employment_status"].isin(sel_emp)
)
if len(sel_income) == 1:
    mask &= df["income_type"].isin(sel_income)

if len(scope_choice) == 1:
    if scope_choice[0] == "Has Bureau History":
        mask &= df["total_bureau_loans"] > 0
    elif scope_choice[0] == "Has Credit Card":
        mask &= df["cc_total_cards"] > 0
    elif scope_choice[0] == "Has Prior Applications":
        mask &= df["prev_total_applications"] > 0

dff = df[mask].copy()

if dff.empty:
    st.warning("No borrowers match this ribbon combination. Click 'Reset All Filters' in the sidebar.")
    st.stop()


# ─────────────────────────────────────────────────────────────────────────────
# MAIN HEADER
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<h1 style='color:{TEXT_DARK}; font-family:Inter,sans-serif; margin-bottom:2px; font-size:1.95rem;'>
  Home Credit Default Risk & Repayment Analytics
</h1>
<p style='color:{TEXT_MUTED}; font-size:0.95rem; margin-top:0;'>
  Portfolio risk study across 50,000 applicants linking application profiles, credit bureau history, installment logs, and credit card behavior.
</p>
<hr style='margin:10px 0 18px 0; border-color:{BORDER_LIGHT};'>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# NAVIGATION TABS
# ─────────────────────────────────────────────────────────────────────────────
tab_story, tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Project Overview & Findings",
    "1. Executive Risk Overview",
    "2. Demographics & Stability",
    "3. Credit Bureau & Scores",
    "4. Repayment & Card Habits",
    "5. Risk Drivers & Simulator",
])


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 0 — PROJECT OVERVIEW & KEY FINDINGS SLIDES
# ═══════════════════════════════════════════════════════════════════════════════
with tab_story:
    st.markdown("""
    <div class="slide-card">
        <div class="slide-tag">Slide 01 · Project Scope & Data Architecture</div>
        <div class="slide-heading">Evaluating Borrower Repayment Risk Across Five Financial Ledgers</div>
        <div class="slide-text">
            Standard loan screening often relies heavily on stated income, which fails to show whether a borrower actually manages monthly obligations on time. In this project, we analyzed <strong>50,000 stratified Home Credit loan applications</strong> by linking each applicant's main profile with four historical ledgers: <strong>external credit bureau reports</strong>, <strong>monthly installment payment logs</strong>, <strong>credit card balances</strong>, and <strong>prior Home Credit application records</strong>.<br><br>
            Across the portfolio, <strong>45,964 borrowers (91.93%)</strong> repaid their loans on time while <strong>4,036 borrowers (8.07%)</strong> defaulted. Use the tabs above to explore each dimension of borrower behavior or test custom borrower segments in Tab 5.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="slide-card">
        <div class="slide-tag">Slide 02 · Core Analytical Findings</div>
        <div class="slide-heading">Four Primary Drivers of Default Risk in the Portfolio</div>
        <div class="slide-text">
            Across 74 engineered and historical features, four patterns consistently separate borrowers who repay on time from those who default:
        </div>
    </div>
    """, unsafe_allow_html=True)

    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown("""
        <div class="finding-box">
            <div class="finding-label">Finding 01 · External Credit Bureau Scores</div>
            <div class="finding-metric">17.9% Default Rate (Below 0.40 Score)</div>
            <div class="finding-detail">
                Composite external credit score is the strongest single predictor in the study. Borrowers who paid on time averaged a 0.52 score versus 0.40 for defaulters, and applicants scoring below 0.40 defaulted at more than double the 8.1% baseline.
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="finding-box">
            <div class="finding-label">Finding 03 · Over-Financed Purchases & Loan Jumps</div>
            <div class="finding-metric">11.6% vs. 6.7% Default Rate</div>
            <div class="finding-detail">
                Borrowers taking out loans exceeding the underlying item price (credit-to-goods ratio above 1.20) default noticeably more often than borrowers who put down a cash down payment. Returning clients requesting over 4× their past average loan also see risk climb from 6.0% to 9.0%.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c_right:
        st.markdown("""
        <div class="finding-box">
            <div class="finding-label">Finding 02 · Installment Payment Discipline</div>
            <div class="finding-metric">11.2% Default Rate on Underpayers</div>
            <div class="finding-detail">
                Past monthly payment discipline adds independent predictive power beyond credit scores: borrowers who paid less than 95% of past installments owed defaulted at 11.2%, compared to 5.9%–7.2% for borrowers who paid 100% or more on time.
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="finding-box teal">
            <div class="finding-label">Finding 04 · Geographic & Contact Stability</div>
            <div class="finding-metric">4.2% (Tier 1) vs. 10.6% (Tier 3 Region)</div>
            <div class="finding-detail">
                Regional economics and personal stability strongly shape repayment outcomes. Tier 3 regions default at 2.5× the rate of Tier 1 metro regions, while keeping the same phone number for 5+ years lowers default risk from 9.6% (under 6 months) to 5.8%.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="slide-card">
        <div class="slide-tag">Slide 03 · Portfolio Composition & Loan Size Distribution</div>
        <div class="slide-heading">Repayment Split and Loan Amount Density Curves</div>
    </div>
    """, unsafe_allow_html=True)

    s_pie, s_kde = st.columns(2)
    with s_pie:
        st.plotly_chart(
            donut_chart(df, "outcome_label", "Overall Portfolio Repayment Split", color_map=OUTCOME_COLORS, height=380),
            use_container_width=True,
        )
    with s_kde:
        st.plotly_chart(
            kde_density_curve(df, "loan_amount", "Loan Amount Smooth Density Curve (Paid vs. Defaulted)", "Loan Amount (₹)", height=380),
            use_container_width=True,
        )

    st.markdown("""
    <div class="slide-card" style="border-top-color: #C0392B; margin-top: 8px;">
        <div class="slide-tag">Slide 04 · Underwriting Recommendations</div>
        <div class="slide-heading">Five Practical Lending Rules Derived from This Study</div>
        <div class="slide-text">
            <strong>1. Layer behavioral history onto credit scores:</strong> Pair external bureau scores with installment payment ratios and late-payment counts rather than relying on bureau scores alone.<br>
            <strong>2. Require down payments on over-financed loans in low score tiers:</strong> When applicants in the bottom three credit score deciles (D1–D3) request a loan exceeding 120% of the goods price, cap financing or require a cash down payment.<br>
            <strong>3. Step up credit limits gradually for thin-file clients:</strong> First-time borrowers with zero prior bureau or installment history should start with smaller principal limits before qualifying for larger loans.<br>
            <strong>4. Flag credit card cash advances and high utilization:</strong> Cardholders withdrawing ATM cash or using over 75% of their limit show clear liquidity strain and require income verification.<br>
            <strong>5. Trigger manual review on large loan escalations:</strong> Returning borrowers asking for more than 4× their historical average application amount warrant secondary underwriting review.
        </div>
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — EXECUTIVE RISK OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════════
with tab1:
    total_apps     = len(dff)
    total_defaults = int(dff["default_status"].sum())
    default_rate   = total_defaults / total_apps * 100
    total_exposure = dff["loan_amount"].sum()
    ead            = dff.loc[dff["default_status"] == 1, "loan_amount"].sum()
    median_lti     = (dff["loan_amount"] / dff["annual_income"]).median()
    ext_non_def    = dff.loc[dff["default_status"] == 0, "ext_sources_mean"].mean()
    ext_def        = dff.loc[dff["default_status"] == 1, "ext_sources_mean"].mean()

    section("Key Portfolio Indicators", "Headline risk and exposure metrics for the active sidebar selection.")
    r1c1, r1c2, r1c3 = st.columns(3)
    with r1c1:
        st.markdown(kpi_html("Total Applicants", f"{total_apps:,}", "Out of 50,000 total records"), unsafe_allow_html=True)
    with r1c2:
        st.markdown(kpi_html("Overall Default Rate", f"{default_rate:.2f}%", f"{total_defaults:,} defaulted loans", risk=True), unsafe_allow_html=True)
    with r1c3:
        st.markdown(kpi_html("Total Loan Exposure", f"₹{total_exposure/1e9:.2f}B", "Sum of approved loan principal"), unsafe_allow_html=True)

    r2c1, r2c2, r2c3 = st.columns(3)
    with r2c1:
        st.markdown(kpi_html("Exposure at Default (EAD)", f"₹{ead/1e6:.1f}M", f"{ead/total_exposure*100:.1f}% of total exposure", risk=True), unsafe_allow_html=True)
    with r2c2:
        st.markdown(kpi_html("Median Loan-to-Income", f"{median_lti:.2f}×", "Loan principal divided by annual income"), unsafe_allow_html=True)
    with r2c3:
        st.markdown(kpi_html("Avg. External Score (Paid vs. Default)", f"{ext_non_def:.3f} vs {ext_def:.3f}", "0 to 1 scale (higher indicates lower risk)", risk=True), unsafe_allow_html=True)

    section("Interactive Smooth Distribution Curves", "Pick a financial metric below to compare its smooth density curve between borrowers who paid on time and those who defaulted.")
    dist_options = {
        "Loan Amount (₹)": ("loan_amount", "Loan Amount (₹)", 0.99, ",.0f"),
        "Annual Income (₹)": ("annual_income", "Annual Income (₹)", 0.98, ",.0f"),
        "Monthly Installment (₹)": ("installment_amount", "Monthly Installment (₹)", 0.99, ",.0f"),
        "Composite External Credit Score (0–1)": ("ext_sources_mean", "Composite External Score", 1.0, ".3f"),
        "Applicant Age (Years)": ("YEARS_BIRTH", "Age (Years)", 1.0, ".1f"),
    }
    chosen_dist = st.selectbox("Select variable to plot smooth density curve:", list(dist_options.keys()), index=0)
    d_col, d_xlab, d_q, d_fmt = dist_options[chosen_dist]

    d_c1, d_c2 = st.columns([3, 2])
    with d_c1:
        st.plotly_chart(
            kde_density_curve(dff, d_col, f"Smooth Density Curve: {chosen_dist}", d_xlab, clip_upper_q=d_q, fmt=d_fmt, height=390),
            use_container_width=True,
        )
    with d_c2:
        st.plotly_chart(
            violin_compare(dff, d_col, f"Box & Spread Comparison: {chosen_dist}", d_xlab, height=390),
            use_container_width=True,
        )

    commentary(
        "Smooth density curves reveal distribution shape beyond simple averages: loan amounts peak around ₹450K–₹600K for both groups, whereas external credit scores show a clear leftward shift toward lower scores among defaulted borrowers."
    )

    section("Contract Type & Financing Structure (Portfolio Share & Default Rate)")
    cp1, cp2 = st.columns(2)
    with cp1:
        st.plotly_chart(donut_chart(dff, "loan_type", "Portfolio Share by Contract Type", height=350), use_container_width=True)
        grp = default_rate_by(dff, "loan_type")
        st.plotly_chart(rate_volume_combo(grp, "loan_type", "Default Rate & Volume by Contract Type", height=360), use_container_width=True)
    with cp2:
        st.plotly_chart(donut_chart(dff, "financing_type", "Portfolio Share by Financing Structure", height=350), use_container_width=True)
        grp = default_rate_by(dff, "financing_type")
        st.plotly_chart(rate_volume_combo(grp, "financing_type", "Default Rate & Volume by Financing Structure", height=360), use_container_width=True)

    commentary(
        "Cash loans represent roughly 90% of applications and carry higher default risk than revolving loans. "
        "Over-financed loans—where the borrower borrows more than the item's retail price—account for the largest slice of applications and show higher default rates than down-payment loans."
    )

    section("Default Rate & Volume by Income Source and Regional Tier")
    ci1, ci2 = st.columns(2)
    with ci1:
        grp = default_rate_by(dff, "income_type")
        st.plotly_chart(rate_volume_combo(grp, "income_type", "By Source of Income", height=400), use_container_width=True)
    with ci2:
        reg_order = ["Tier 1 (Major Metro)", "Tier 2 (Mid-Sized City)", "Tier 3 (Rural / Lower Income)"]
        grp = default_rate_by(dff, "region_tier", order=reg_order)
        st.plotly_chart(rate_volume_combo(grp, "region_tier", "By Regional Economic Tier", height=400), use_container_width=True)

    section("Risk Heatmap: Credit-to-Goods Tiers × External Score Deciles", "Decile D1 represents the lowest credit scores and D10 represents the highest.")
    heatmap_df = (
        dff.groupby(["ctg_tier", "ext_decile"], observed=False)
        .agg(total=("default_status", "count"), defaults=("default_status", "sum"))
        .reset_index()
    )
    heatmap_df["default_rate"] = np.where(heatmap_df["total"] > 0, (heatmap_df["defaults"] / heatmap_df["total"] * 100).round(1), np.nan)

    pivot = heatmap_df.pivot(index="ctg_tier", columns="ext_decile", values="default_rate")
    decile_order = [f"D{i}" for i in range(1, 11) if f"D{i}" in pivot.columns]
    ctg_order = ["<0.8 (Down Pmt)", "0.8–1.0", "1.0–1.2", "1.2–1.5", ">1.5 (Over-Financed)"]
    pivot = pivot.reindex(index=[c for c in ctg_order if c in pivot.index], columns=decile_order)

    fig_hm = go.Figure(
        go.Heatmap(
            z=pivot.values,
            x=pivot.columns.tolist(),
            y=pivot.index.tolist(),
            colorscale=[[0.0, "#EDF2F7"], [0.5, AMBER_WARN], [1.0, CRIMSON_RISK]],
            text=np.where(np.isnan(pivot.values), "", np.char.add(np.round(pivot.values, 1).astype(str), "%")),
            texttemplate="%{text}",
            textfont=dict(color=TEXT_DARK, size=11),
            hovertemplate="<b>%{y}</b><br>Score Decile: %{x}<br>Default Rate: %{z:.1f}%<extra></extra>",
            colorbar=dict(title=dict(text="Default<br>Rate (%)", font=dict(color=TEXT_DARK)), tickfont=dict(color=TEXT_DARK)),
        )
    )
    fig_hm = style_axes(fig_hm, x_title="External Score Decile (D1 = Lowest Score, D10 = Highest Score)", y_title="Credit-to-Goods Tier")
    fig_hm.update_layout(height=360, margin=dict(l=20, r=20, t=25, b=45))
    st.plotly_chart(fig_hm, use_container_width=True)

    commentary(
        "Risk concentrates in the bottom external score deciles (D1–D3), particularly when paired with over-financed credit-to-goods ratios above 1.20."
    )


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — DEMOGRAPHICS & STABILITY
# ═══════════════════════════════════════════════════════════════════════════════
with tab2:
    section("Age Distribution Curve & Age Bracket Risk")
    ca1, ca2 = st.columns(2)
    with ca1:
        st.plotly_chart(
            kde_density_curve(dff, "YEARS_BIRTH", "Applicant Age Density Curve (Paid vs. Defaulted)", "Age (Years)", clip_upper_q=1.0, fmt=".1f", height=390),
            use_container_width=True,
        )
    with ca2:
        age_order = ["<25", "25–34", "35–44", "45–54", "55–64", "65+"]
        grp = default_rate_by(dff, "age_group", order=age_order)
        st.plotly_chart(rate_volume_combo(grp, "age_group", "Default Rate & Volume by Age Group", height=390), use_container_width=True)

    commentary(
        "The age density curve for defaulted borrowers shifts noticeably younger (median ~39 years) than for borrowers who paid on time (median ~44 years), with default rates falling steadily from over 11% under age 25 to ~5% above age 55."
    )

    section("Home & Car Ownership (Portfolio Mix & Default Rate)")
    cas1, cas2 = st.columns(2)
    with cas1:
        st.plotly_chart(donut_chart(dff, "asset_profile", "Portfolio Share by Asset Ownership", height=370), use_container_width=True)
    with cas2:
        asset_order = ["Neither", "House Only", "House & Car", "Car Only"]
        grp = default_rate_by(dff, "asset_profile", order=asset_order)
        st.plotly_chart(rate_volume_combo(grp, "asset_profile", "Default Rate & Volume by Asset Ownership", height=370), use_container_width=True)

    section("Contact & Identity Stability", "How long applicants have kept their current phone number and government ID.")
    cph, cid = st.columns(2)
    with cph:
        ph_order = ["<6 Months", "6 Mo–2 Yrs", "2–5 Yrs", "5+ Yrs"]
        grp = default_rate_by(dff, "phone_stability", order=ph_order)
        st.plotly_chart(rate_volume_combo(grp, "phone_stability", "Years Since Last Phone Change"), use_container_width=True)
    with cid:
        id_order = ["0–2 Yrs", "2–5 Yrs", "5–10 Yrs", "10+ Yrs"]
        grp = default_rate_by(dff, "id_stability", order=id_order)
        st.plotly_chart(rate_volume_combo(grp, "id_stability", "Years Since Identity Document Published"), use_container_width=True)

    commentary(
        "Applicants who have maintained the same phone number for 5+ years default at 5.8%, compared to 9.6% for those who changed phones within six months. Older identity documents show the same downward risk pattern."
    )

    section("Education Level & Housing Type")
    ce_pie, ch_pie = st.columns(2)
    with ce_pie:
        st.plotly_chart(donut_chart(dff, "education_level", "Portfolio Share by Education Level", height=350), use_container_width=True)
    with ch_pie:
        st.plotly_chart(donut_chart(dff, "housing_type", "Portfolio Share by Housing Type", height=350), use_container_width=True)

    ce, ch = st.columns(2)
    with ce:
        grp = default_rate_by(dff, "education_level")
        st.plotly_chart(single_bar(grp, "education_level", "Default Rate by Education Level", horizontal=True, height=360), use_container_width=True)
    with ch:
        grp = default_rate_by(dff, "housing_type")
        st.plotly_chart(single_bar(grp, "housing_type", "Default Rate by Housing Type", horizontal=True, height=360), use_container_width=True)

    section("Occupation & Employment Tenure")
    co, ct = st.columns(2)
    with co:
        top_occ = dff["occupation"].value_counts().head(12).index.tolist()
        grp_occ = default_rate_by(dff[dff["occupation"].isin(top_occ)], "occupation")
        st.plotly_chart(single_bar(grp_occ, "occupation", "Default Rate by Occupation (Top 12)", horizontal=True, height=420), use_container_width=True)
    with ct:
        emp_df = dff[dff["employment_status"] == "Employed"]
        if not emp_df.empty:
            st.plotly_chart(
                kde_density_curve(emp_df, "YEARS_EMPLOYED", "Employment Tenure Density Curve (Employed Only)", "Years Employed", clip_upper_q=0.98, fmt=".1f", height=420),
                use_container_width=True,
            )
        else:
            st.info("No employed applicants in the current filter selection.")

    section("Regional Mismatch & Social Circle Defaults")
    cr, cs = st.columns(2)
    with cr:
        dff_reg = dff.copy()
        dff_reg["city_match"] = dff_reg["REG_CITY_NOT_LIVE_CITY"].map({0: "Same City", 1: "Different City"})
        grp = default_rate_by(dff_reg, "city_match")
        st.plotly_chart(single_bar(grp, "city_match", "Registered City vs. Live City", height=350, color=NAVY_PRIMARY), use_container_width=True)
    with cs:
        dff_sc = dff.copy()
        dff_sc["social_def_flag"] = dff_sc["DEF_30_CNT_SOCIAL_CIRCLE"].apply(
            lambda x: "0 (No Defaults)" if x == 0 else ("1 Default" if x == 1 else "2+ Defaults")
        )
        grp = default_rate_by(dff_sc, "social_def_flag", order=["0 (No Defaults)", "1 Default", "2+ Defaults"])
        st.plotly_chart(single_bar(grp, "social_def_flag", "Defaults in Social Circle (30-Day Window)", height=350), use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — CREDIT BUREAU & SCORES
# ═══════════════════════════════════════════════════════════════════════════════
with tab3:
    section("Composite External Credit Score Density Curve & Loan Amount Scatter")
    cv1, cv2 = st.columns(2)
    with cv1:
        st.plotly_chart(
            kde_density_curve(dff, "ext_sources_mean", "Composite External Score Density Curve", "Ext Sources Mean (0 to 1)", clip_upper_q=1.0, fmt=".3f", height=390),
            use_container_width=True,
        )
    with cv2:
        sample = dff.sample(min(5000, len(dff)), random_state=42)
        fig_sc = px.scatter(
            sample,
            x="ext_sources_mean",
            y="loan_amount",
            color="outcome_label",
            color_discrete_map=OUTCOME_COLORS,
            category_orders={"outcome_label": ["Paid on Time", "Defaulted"]},
            opacity=0.45,
            title="External Credit Score vs. Loan Amount (5,000 Sample)",
        )
        fig_sc = style_axes(fig_sc, x_title="Composite External Score (0 to 1)", y_title="Loan Amount (₹)")
        fig_sc.update_layout(
            height=390,
            margin=dict(l=20, r=20, t=65, b=35),
            legend=dict(title="", orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(color=TEXT_DARK)),
        )
        st.plotly_chart(fig_sc, use_container_width=True)

    commentary(
        "The smooth density curve shows strong separation between the two groups: borrowers who repaid on time peak near 0.60, whereas defaulted borrowers peak around 0.35 across all loan sizes."
    )

    section("Individual External Bureau Scores (Score 1, Score 2, Score 3)")
    cs1, cs2, cs3 = st.columns(3)
    for col_ref, widget, lbl in [
        ("external_risk_score_1", cs1, "External Score 1"),
        ("external_risk_score_2", cs2, "External Score 2"),
        ("external_risk_score_3", cs3, "External Score 3"),
    ]:
        with widget:
            st.plotly_chart(violin_compare(dff, col_ref, lbl, "Score (0 to 1)", height=350), use_container_width=True)

    section("Bureau Loan History & Active Debt Share")
    cb1, cb2 = st.columns(2)
    with cb1:
        bureau_order = ["No Bureau History", "1–2 Loans", "3–5 Loans", "6–10 Loans", "10+ Loans"]
        grp = default_rate_by(dff, "bureau_bucket", order=bureau_order)
        st.plotly_chart(rate_volume_combo(grp, "bureau_bucket", "By Bureau Loan Count"), use_container_width=True)
    with cb2:
        act_order = ["No Bureau History", "0% Active", "1–33%", "34–67%", "68–100%"]
        grp = default_rate_by(dff, "active_ratio_tier", order=act_order)
        st.plotly_chart(rate_volume_combo(grp, "active_ratio_tier", "By Active Loan Ratio Tier"), use_container_width=True)

    section("Bureau Overdue History & Active Loan Recency")
    co, cr = st.columns(2)
    with co:
        dff_od = dff.copy()
        dff_od["overdue_flag"] = dff_od["total_days_overdue_bureau"].apply(
            lambda x: "0 Days (Never Overdue)" if x == 0 else ("1–30 Days" if x <= 30 else ("31–90 Days" if x <= 90 else "90+ Days"))
        )
        grp = default_rate_by(dff_od, "overdue_flag", order=["0 Days (Never Overdue)", "1–30 Days", "31–90 Days", "90+ Days"])
        st.plotly_chart(single_bar(grp, "overdue_flag", "Default Rate by Bureau Overdue Days", height=380), use_container_width=True)
    with cr:
        rec_order = ["No History", "0–6 Months", "6–12 Months", "1–3 Years", "3+ Years"]
        grp = default_rate_by(dff, "days_since_last_active_loan_bucket", order=rec_order)
        st.plotly_chart(rate_volume_combo(grp, "days_since_last_active_loan_bucket", "By Active Loan Recency", height=380), use_container_width=True)

    section("Bureau Inquiry Velocity (Short-Term vs. Annual)")
    ci1, ci2 = st.columns(2)
    with ci1:
        st.plotly_chart(
            violin_compare(dff, "bureau_req_short_term", "Short-Term Bureau Inquiries (Day + Week + Month)", "Inquiries", height=360),
            use_container_width=True,
        )
    with ci2:
        st.plotly_chart(
            violin_compare(dff, "bureau_req_year", "Annual Bureau Inquiry Count", "Inquiries", height=360),
            use_container_width=True,
        )


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — REPAYMENT & CARD HABITS
# ═══════════════════════════════════════════════════════════════════════════════
with tab4:
    section("Installment Payment Discipline")
    ci1, ci2 = st.columns(2)
    with ci1:
        ipr_order = ["No Installment History", "<0.95 (Underpaying)", "0.95–0.999 (Near)", "1.0 (Exact)", ">1.0 (Overpaying)"]
        grp = default_rate_by(dff, "ipr_tier", order=ipr_order)
        st.plotly_chart(single_bar(grp, "ipr_tier", "Default Rate by Installment Payment Ratio", height=380), use_container_width=True)
    with ci2:
        late_order = ["No History", "0 Days (Never Late)", "1–7 Days", "8–30 Days", "31–90 Days", "90+ Days"]
        grp = default_rate_by(dff, "late_tier", order=late_order)
        st.plotly_chart(single_bar(grp, "late_tier", "Default Rate by Max Days Late", height=380), use_container_width=True)

    inst_df = dff[dff["total_installments_paid"] > 0]
    if not inst_df.empty:
        st.plotly_chart(
            violin_compare(inst_df, "count_late_payments", "Late Payments Count Distribution (Installment History Holders)", "Late Payment Count", height=350),
            use_container_width=True,
        )

    section("Credit Card Utilization & Cash Advance Signals")
    cc1, cc2 = st.columns(2)
    with cc1:
        util_order = ["No Card", "0%", "1–30%", "30–75%", "75–100%", ">100% (Over Limit)"]
        grp = default_rate_by(dff, "util_tier", order=util_order)
        st.plotly_chart(single_bar(grp, "util_tier", "Default Rate by Card Utilization Tier", height=380), use_container_width=True)
    with cc2:
        dff_atm = dff.copy()
        dff_atm["atm_flag"] = np.where(
            dff_atm["cc_total_cards"] == 0,
            "No Card",
            np.where(dff_atm["cc_total_atm_drawings"] > 0, "Has ATM Withdrawals", "No ATM Usage"),
        )
        grp = default_rate_by(dff_atm, "atm_flag", order=["No Card", "No ATM Usage", "Has ATM Withdrawals"])
        st.plotly_chart(single_bar(grp, "atm_flag", "Default Rate by ATM Cash Withdrawals", height=380), use_container_width=True)

    cc_df = dff[dff["cc_total_cards"] > 0]
    if not cc_df.empty:
        st.plotly_chart(
            violin_compare(cc_df, "cc_months_min_payment_only", "Months Making Minimum Payments Only (Card Holders)", "Months", height=350),
            use_container_width=True,
        )

    section("Returning Borrower Loan Escalation & High-Interest History")
    cn1, cn2 = st.columns(2)
    with cn1:
        jump_order = ["First-Time Client", "<=1x Past Avg", "1x–2x Past Avg", "2x–4x Past Avg", ">4x Past Avg"]
        grp = default_rate_by(dff, "loan_jump_tier", order=jump_order)
        st.plotly_chart(single_bar(grp, "loan_jump_tier", "New Loan Size vs. Past Average Application", height=380), use_container_width=True)
    with cn2:
        hy_order = ["First-Time Client", "0 High-Interest", "1–2 High-Interest", "3+ High-Interest"]
        grp = default_rate_by(dff, "high_yield_tier", order=hy_order)
        st.plotly_chart(single_bar(grp, "high_yield_tier", "Prior High-Interest Loans Taken", height=380), use_container_width=True)

    section("Previous Home Credit Application History")
    cp1, cp2 = st.columns(2)
    with cp1:
        rej_order = ["No Prior Apps", "0% Rejections", "1–25%", "26–50%", "51–75%", "76–100%"]
        grp = default_rate_by(dff, "rej_tier", order=rej_order)
        st.plotly_chart(single_bar(grp, "rej_tier", "Default Rate by Previous Rejection Ratio", height=380), use_container_width=True)
    with cp2:
        rec_order = ["No History", "0–6 Months", "6–12 Months", "1–3 Years", "3+ Years"]
        grp = default_rate_by(dff, "prev_days_since_last_app_bucket", order=rec_order)
        st.plotly_chart(rate_volume_combo(grp, "prev_days_since_last_app_bucket", "By Last Application Recency", height=380), use_container_width=True)

    prev_df = dff[dff["prev_total_applications"] > 0]
    if not prev_df.empty:
        pv1, pv2 = st.columns(2)
        with pv1:
            st.plotly_chart(
                violin_compare(prev_df, "prev_credit_to_application_ratio", "Prev Credit-to-Application Ratio", "Approved / Applied Ratio", height=350),
                use_container_width=True,
            )
        with pv2:
            st.plotly_chart(
                violin_compare(prev_df, "prev_insurance_uptake_ratio", "Previous Insurance Uptake Ratio", "Insurance Share", height=350),
                use_container_width=True,
            )


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 — RISK DRIVERS & COHORT SIMULATOR
# ═══════════════════════════════════════════════════════════════════════════════
with tab5:
    section("Top 20 Risk Drivers — Correlation with Default Status", "Red bars indicate higher values raise default risk; navy bars indicate higher values lower default risk.")
    num_cols = dff.select_dtypes(include=[np.number]).columns.tolist()
    exclude  = [
        "applicant_id", "default_status", "is_retired_or_unemployed",
        "days_since_last_active_loan_abs", "prev_days_since_last_app_abs",
    ]
    num_cols = [c for c in num_cols if c not in exclude]

    raw_corr = dff[num_cols].corrwith(dff["default_status"]).dropna()
    corrs = (
        raw_corr.abs()
        .sort_values(ascending=False)
        .head(20)
        .reset_index()
    )
    corrs.columns = ["Feature", "Abs_Correlation"]
    corrs["Direction"] = corrs["Feature"].apply(
        lambda f: "Higher Value = Higher Risk" if raw_corr[f] > 0 else "Higher Value = Lower Risk"
    )
    corrs = corrs.iloc[::-1]
    max_corr = float(corrs["Abs_Correlation"].max()) if len(corrs) > 0 else 0.2

    fig_corr = px.bar(
        corrs,
        x="Abs_Correlation",
        y="Feature",
        orientation="h",
        color="Direction",
        color_discrete_map={
            "Higher Value = Higher Risk": CRIMSON_RISK,
            "Higher Value = Lower Risk": NAVY_PRIMARY,
        },
        title="Top 20 Features by Absolute Correlation with Default Status",
        text=corrs["Abs_Correlation"].apply(lambda v: f"{v:.3f}"),
    )
    fig_corr.update_traces(textposition="outside", textfont=dict(color=TEXT_DARK, size=11), cliponaxis=False)
    fig_corr = style_axes(fig_corr, x_title="Absolute Correlation", y_title="")
    fig_corr.update_xaxes(range=[0, max_corr * 1.25])
    fig_corr.update_layout(
        height=560,
        margin=dict(l=20, r=30, t=65, b=30),
        legend=dict(title="", orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(color=TEXT_DARK)),
    )
    st.plotly_chart(fig_corr, use_container_width=True)

    section("Risk Lift Table — Top Quartile (Q75) vs. Bottom Quartile (Q25)")
    lift_data = []
    top_feats = raw_corr.abs().sort_values(ascending=False).head(12).index.tolist()
    overall = dff["default_status"].mean() * 100
    for col in top_feats:
        q75 = dff[col].quantile(0.75)
        q25 = dff[col].quantile(0.25)
        top_rate = dff.loc[dff[col] >= q75, "default_status"].mean() * 100
        bot_rate = dff.loc[dff[col] <= q25, "default_status"].mean() * 100
        lift = (top_rate / overall) if overall > 0 else 1.0
        direction = "High value -> Higher Risk" if top_rate > bot_rate else "High value -> Lower Risk"
        lift_data.append({
            "Feature": col,
            "Top Q75 Default %": f"{top_rate:.2f}%",
            "Bottom Q25 Default %": f"{bot_rate:.2f}%",
            "Risk Lift (Q75 / Overall)": f"{lift:.2f}×",
            "Direction": direction,
        })
    st.dataframe(pd.DataFrame(lift_data), use_container_width=True, hide_index=True)

    section("Interactive High-Risk Cohort Simulator", "Combine multiple risk thresholds below to see how default rates compound when warning signs overlap.")
    pf1, pf2, pf3 = st.columns(3)
    with pf1:
        min_ext = st.slider("Max External Score Mean (lower = riskier)", 0.0, 1.0, 0.40, 0.05)
        min_reject = st.slider("Min Previous Rejection Ratio", 0.0, 1.0, 0.0, 0.10)
    with pf2:
        min_late = st.slider("Min Late Payments Count", 0, 50, 0, 1)
        min_util = st.slider("Min Credit Card Utilization Ratio", 0.0, 2.0, 0.0, 0.10)
    with pf3:
        min_overdue = st.slider("Min Bureau Overdue Days", 0, 500, 0, 10)
        require_no_history = st.checkbox("Thin-file only (no bureau, installments, or cards)", value=False)

    cohort = dff[
        (dff["ext_sources_mean"] <= min_ext)
        & (dff["prev_rejection_ratio"] >= min_reject)
        & (dff["count_late_payments"] >= min_late)
        & (dff["cc_max_utilization_ratio"] >= min_util)
        & (dff["total_days_overdue_bureau"] >= min_overdue)
    ]
    if require_no_history:
        cohort = cohort[
            (cohort["total_bureau_loans"] == 0)
            & (cohort["total_installments_paid"] == 0)
            & (cohort["cc_total_cards"] == 0)
        ]

    overall_rate = dff["default_status"].mean() * 100
    cohort_rate  = cohort["default_status"].mean() * 100 if len(cohort) > 0 else 0.0
    cohort_size  = len(cohort)
    lift_val     = cohort_rate / overall_rate if overall_rate > 0 and cohort_size > 0 else 0.0

    pc1, pc2 = st.columns(2)
    with pc1:
        st.markdown(kpi_html("Cohort Size", f"{cohort_size:,}", f"{cohort_size/len(dff)*100:.1f}% of filtered applicants"), unsafe_allow_html=True)
        st.markdown(kpi_html("Risk Lift", f"{lift_val:.2f}×", "Compared to filtered average", risk=lift_val > 1.5), unsafe_allow_html=True)
    with pc2:
        st.markdown(kpi_html("Cohort Default Rate", f"{cohort_rate:.1f}%", f"vs {overall_rate:.1f}% overall", risk=True), unsafe_allow_html=True)
        cohort_exposure = cohort["loan_amount"].sum()
        st.markdown(kpi_html("Cohort Loan Exposure", f"₹{cohort_exposure/1e6:.1f}M", "Principal in selected segment", risk=True), unsafe_allow_html=True)

    if cohort_size > 0:
        section("Cohort Mean Profile vs. Population Mean")
        profile_cols = [
            "YEARS_BIRTH", "annual_income", "loan_amount", "ext_sources_mean",
            "count_late_payments", "max_days_late", "prev_rejection_ratio",
            "cc_max_utilization_ratio", "total_days_overdue_bureau",
            "installment_payment_ratio", "bureau_req_short_term",
        ]
        profile_df = pd.DataFrame({
            "Metric": profile_cols,
            "Cohort Mean": cohort[profile_cols].mean().round(3).values,
            "Population Mean": dff[profile_cols].mean().round(3).values,
        })
        profile_df["Delta"] = (profile_df["Cohort Mean"] - profile_df["Population Mean"]).round(3)
        st.dataframe(profile_df, use_container_width=True, hide_index=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.caption("Home Credit Default Risk & Repayment Analytics · Streamlit & Plotly")
