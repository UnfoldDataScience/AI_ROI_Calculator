import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from io import StringIO
import csv

st.set_page_config(
    page_title="AI ROI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Base */
  html, body, [data-testid="stAppViewContainer"] {
    background-color: #0f172a;
    color: #e2e8f0;
    font-family: 'Inter', 'Segoe UI', sans-serif;
  }
  [data-testid="stSidebar"] {
    background-color: #1e293b;
    border-right: 1px solid #334155;
  }
  [data-testid="stSidebar"] * { color: #e2e8f0 !important; }

  /* Hide default header */
  header[data-testid="stHeader"] { background: transparent; }

  /* Tabs */
  button[data-baseweb="tab"] {
    background: #1e293b !important;
    color: #94a3b8 !important;
    border-radius: 8px 8px 0 0 !important;
    padding: 10px 22px !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    border: none !important;
  }
  button[data-baseweb="tab"][aria-selected="true"] {
    background: #0f172a !important;
    color: #00b4d8 !important;
    border-bottom: 3px solid #00b4d8 !important;
  }
  [data-testid="stTabsContent"] {
    background: #0f172a;
    padding-top: 1.5rem;
  }

  /* Metric cards */
  .metric-card {
    background: #1e293b;
    border-radius: 12px;
    padding: 18px 20px;
    border-top: 4px solid;
    box-shadow: 0 4px 20px rgba(0,0,0,0.35);
    height: 148px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .metric-card .card-label {
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #94a3b8;
  }
  .metric-card .card-value {
    font-size: 26px;
    font-weight: 800;
    color: #f1f5f9;
    line-height: 1.15;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .metric-card .card-delta {
    font-size: 13px;
    font-weight: 600;
  }
  .delta-up   { color: #06d6a0; }
  .delta-down { color: #e94560; }
  .delta-neu  { color: #94a3b8; }

  /* Section headers */
  .section-header {
    font-size: 18px;
    font-weight: 700;
    color: #f1f5f9;
    border-left: 4px solid #00b4d8;
    padding-left: 12px;
    margin: 28px 0 16px;
  }

  /* ROI summary box */
  .roi-summary {
    background: linear-gradient(135deg, #1e293b 0%, #0f2744 100%);
    border: 1px solid #00b4d8;
    border-radius: 12px;
    padding: 24px;
    margin: 16px 0;
  }
  .roi-summary h3 {
    color: #00b4d8;
    margin-bottom: 12px;
    font-size: 16px;
    font-weight: 700;
  }
  .roi-summary p {
    color: #cbd5e1;
    font-size: 15px;
    line-height: 1.7;
  }
  .inline-metric {
    display: inline-block;
    background: #0f172a;
    border-radius: 8px;
    padding: 8px 14px;
    margin: 8px 8px 0 0;
    font-size: 13px;
  }
  .inline-metric span { color: #00b4d8; font-weight: 700; font-size: 15px; }

  /* Stage pills */
  .stage-bar {
    display: flex;
    gap: 12px;
    margin: 20px 0 32px;
  }
  .stage-pill {
    flex: 1;
    border-radius: 10px;
    padding: 14px 10px;
    text-align: center;
    font-size: 13px;
    font-weight: 600;
    opacity: 0.4;
    transition: opacity 0.2s;
    cursor: default;
  }
  .stage-pill.active { opacity: 1; box-shadow: 0 0 16px rgba(0,180,216,0.4); }
  .stage-pill .stage-num { font-size: 20px; font-weight: 800; display: block; margin-bottom: 4px; }
  .stage-pill .stage-name { display: block; }
  .stage-pill .stage-sub  { display: block; font-size: 11px; opacity: 0.8; margin-top: 3px; }

  /* Custom table */
  .styled-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13.5px;
  }
  .styled-table th {
    background: #0f172a;
    color: #00b4d8;
    font-weight: 700;
    font-size: 12px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 12px 14px;
    border-bottom: 2px solid #334155;
    text-align: left;
  }
  .styled-table td {
    padding: 11px 14px;
    border-bottom: 1px solid #1e293b;
    color: #cbd5e1;
  }
  .styled-table tr:hover td { background: #1e293b; }
  .styled-table tr.highlight-green td { color: #06d6a0; font-weight: 700; }
  .styled-table tr.highlight-red td { color: #e94560; }

  /* Progress bar */
  .prog-wrap { background: #0f172a; border-radius: 999px; height: 8px; width: 100%; }
  .prog-fill  { height: 8px; border-radius: 999px; }

  /* Callout overrides */
  [data-testid="stInfo"]    { background: #0c2b3a; border-color: #00b4d8; color: #e2e8f0; }
  [data-testid="stWarning"] { background: #2a1a0a; border-color: #ffd166; color: #e2e8f0; }
  [data-testid="stSuccess"] { background: #0a2a1a; border-color: #06d6a0; color: #e2e8f0; }
  [data-testid="stError"]   { background: #2a0a14; border-color: #e94560; color: #e2e8f0; }

  /* Expander */
  [data-testid="stExpander"] details {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 10px;
  }
  [data-testid="stExpander"] summary { color: #00b4d8; font-weight: 600; }

  /* Code blocks */
  code, pre { background: #0f172a !important; color: #06d6a0 !important; }

  /* Scrollbar */
  ::-webkit-scrollbar { width: 6px; height: 6px; }
  ::-webkit-scrollbar-track { background: #0f172a; }
  ::-webkit-scrollbar-thumb { background: #334155; border-radius: 3px; }

  /* Sidebar footer */
  .sidebar-footer {
    text-align: center;
    font-size: 11px;
    color: #64748b;
    line-height: 1.8;
    padding: 12px 0 4px;
  }

  /* Slider / number input override to dark */
  [data-testid="stSlider"] > div { color: #e2e8f0; }
  input[type=number] { background: #0f172a !important; color: #e2e8f0 !important; border-color: #334155 !important; }

  /* Number input +/- step buttons */
  [data-testid="stNumberInput"] button {
    background: #334155 !important;
    color: #e2e8f0 !important;
    border: none !important;
  }
  [data-testid="stNumberInput"] button:hover {
    background: #00b4d8 !important;
    color: #0f172a !important;
  }
  [data-testid="stNumberInput"] button svg { fill: #e2e8f0 !important; stroke: #e2e8f0 !important; }
  [data-testid="stNumberInput"] button:hover svg { fill: #0f172a !important; stroke: #0f172a !important; }

  /* Download button */
  [data-testid="stDownloadButton"] button {
    background: #1e293b !important;
    color: #00b4d8 !important;
    border: 1px solid #00b4d8 !important;
    font-weight: 700 !important;
    letter-spacing: 0.04em !important;
    border-radius: 8px !important;
  }
  [data-testid="stDownloadButton"] button:hover {
    background: #00b4d8 !important;
    color: #0f172a !important;
  }

  /* Page title area */
  .page-hero {
    padding: 12px 0 28px;
    border-bottom: 1px solid #1e293b;
    margin-bottom: 24px;
  }
  .page-hero h1 {
    font-size: 28px;
    font-weight: 800;
    color: #f1f5f9;
    margin: 0;
  }
  .page-hero p {
    font-size: 14px;
    color: #64748b;
    margin: 4px 0 0;
  }
</style>
""", unsafe_allow_html=True)


# ─── Simulated Data ────────────────────────────────────────────────────────────

@st.cache_data
def generate_monthly_data():
    months = ["Jan 2026", "Feb 2026", "Mar 2026", "Apr 2026", "May 2026", "Jun 2026"]
    base_queries = [12000, 14500, 18000, 22500, 26000, 30000]
    np.random.seed(42)
    noise = np.random.randint(-300, 300, 6)
    total_queries = [q + n for q, n in zip(base_queries, noise)]

    cost_per_query = [0.008, 0.010, 0.012, 0.014, 0.016, 0.018]
    total_cost = [q * c for q, c in zip(total_queries, cost_per_query)]

    avg_min_saved = [7.2, 7.5, 7.8, 8.1, 8.3, 8.6]
    hours_saved = [q * m / 60 for q, m in zip(total_queries, avg_min_saved)]

    unique_users = [320, 420, 560, 720, 890, 1050]
    avg_qpu = [round(q / u, 1) for q, u in zip(total_queries, unique_users)]

    return pd.DataFrame({
        "month": months,
        "total_queries": total_queries,
        "total_cost": total_cost,
        "hours_saved": hours_saved,
        "unique_users": unique_users,
        "avg_queries_per_user": avg_qpu,
    })


@st.cache_data
def generate_tool_data():
    tools = ["Claude API", "GPT-4o", "GitHub Copilot", "Internal RAG", "Gemini Pro"]
    cost_per_query   = [0.012, 0.018, 0.035, 0.004, 0.009]
    avg_time_saved   = [8, 7, 12, 15, 6]       # minutes
    share            = [0.35, 0.25, 0.20, 0.12, 0.08]
    total_q_base     = 123000  # sum across 6 months ≈
    queries = [int(total_q_base * s) for s in share]
    total_cost_t = [q * c for q, c in zip(queries, cost_per_query)]
    hours_saved_t = [q * m / 60 for q, m in zip(queries, avg_time_saved)]
    colors = ["#00b4d8", "#9b5de5", "#06d6a0", "#ffd166", "#e94560"]
    return pd.DataFrame({
        "tool": tools,
        "queries": queries,
        "cost_per_query": cost_per_query,
        "total_cost": total_cost_t,
        "hours_saved": hours_saved_t,
        "color": colors,
    })


@st.cache_data
def generate_team_data():
    teams = ["Engineering", "Customer Support", "Marketing", "Finance", "Legal", "HR"]
    team_size   = [350, 280, 180, 120, 90, 150]
    adoption    = [0.85, 0.72, 0.65, 0.58, 0.48, 0.35]
    ai_users    = [int(s * a) for s, a in zip(team_size, adoption)]
    queries_t   = [18000, 24000, 12000, 8500, 6000, 4500]
    avg_min     = [10, 12, 8, 9, 14, 7]
    hours_saved = [q * m / 60 for q, m in zip(queries_t, avg_min)]
    satisfaction = [4.4, 4.7, 4.1, 3.9, 4.3, 3.7]
    return pd.DataFrame({
        "team": teams,
        "team_size": team_size,
        "adoption": adoption,
        "ai_users": ai_users,
        "queries": queries_t,
        "hours_saved": hours_saved,
        "satisfaction": satisfaction,
    })


@st.cache_data
def generate_usecase_data():
    usecases = [
        "Code Generation", "Document Summarization", "Customer Email Drafts",
        "Data Analysis", "Contract Review", "Report Writing",
        "Code Review", "Meeting Prep",
    ]
    queries        = [22000, 18000, 15000, 12000, 8000, 10000, 14000, 9000]
    hrs_per_query  = [0.18, 0.12, 0.10, 0.22, 0.30, 0.15, 0.13, 0.08]
    cost_per_q     = [0.015, 0.010, 0.012, 0.014, 0.008, 0.011, 0.013, 0.009]
    teams          = ["Engineering","Marketing","Customer Support","Finance","Legal","Finance","Engineering","All"]
    total_cost     = [q * c for q, c in zip(queries, cost_per_q)]
    hours_saved    = [q * h for q, h in zip(queries, hrs_per_query)]
    return pd.DataFrame({
        "use_case": usecases,
        "queries": queries,
        "hours_saved_per_query": hrs_per_query,
        "total_cost": total_cost,
        "hours_saved": hours_saved,
        "team": teams,
    })


monthly_df  = generate_monthly_data()
tool_df     = generate_tool_data()
team_df     = generate_team_data()
usecase_df  = generate_usecase_data()


# ─── Plotly theme helper ───────────────────────────────────────────────────────
_LEGEND  = dict(bgcolor="#1e293b", bordercolor="#334155", borderwidth=1)
_AXIS    = dict(gridcolor="#1e293b", linecolor="#334155", zeroline=False)
# PLOTLY_LAYOUT intentionally omits legend/xaxis/yaxis to prevent
# "multiple values for keyword argument" errors in charts that set those explicitly.
PLOTLY_LAYOUT = dict(
    paper_bgcolor="#0f172a",
    plot_bgcolor="#0f172a",
    font=dict(color="#94a3b8", family="Inter, Segoe UI, sans-serif", size=12),
    margin=dict(l=16, r=16, t=40, b=16),
    hoverlabel=dict(bgcolor="#1e293b", bordercolor="#334155", font_color="#e2e8f0"),
)

def _apply_axes(fig):
    fig.update_xaxes(**_AXIS)
    fig.update_yaxes(**_AXIS)
    return fig


# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 16px 0 8px;'>
      <div style='font-size:28px;'>📊</div>
      <div style='font-size:20px; font-weight:800; color:#f1f5f9; margin-top:4px;'>AI ROI Dashboard</div>
      <div style='font-size:12px; color:#00b4d8; font-weight:600; letter-spacing:0.06em; margin-top:4px;'>
        FROM VIBES TO VERIFIED ROI
      </div>
    </div>
    <hr style='border-color:#334155; margin: 12px 0 20px;'>
    """, unsafe_allow_html=True)

    hourly_rate = st.slider(
        "Average Hourly Rate ($)",
        min_value=40, max_value=200, value=75, step=5,
        help="Blended hourly rate across roles — used to convert hours saved into dollar value",
    )

    monthly_platform_cost = st.number_input(
        "Monthly AI Platform Cost ($)",
        min_value=0, max_value=150000, value=35000, step=500,
        help="All-in monthly spend: seat licenses, API quotas, infrastructure, eng overhead. ~$35K/month is realistic for 1,000 active users.",
    )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    maturity_stage = st.radio(
        "Maturity Stage",
        options=["Exploring", "Optimizing", "Enhancing", "Transforming"],
        index=1,
        help="Selects the ROI Framework view in Tab 4",
    )

    st.markdown("<hr style='border-color:#334155; margin: 24px 0 16px;'>", unsafe_allow_html=True)

    # Download report button — defined here, populated after data calcs below
    download_placeholder = st.empty()

    st.markdown("""
    <div class='sidebar-footer'>
      Demo by <strong>Unfold Data Science</strong><br>
      Data is simulated for demonstration
    </div>
    """, unsafe_allow_html=True)


# ─── Derived metrics ──────────────────────────────────────────────────────────
total_additional_cost = monthly_platform_cost * 6

def compute_roi(df, tool_df, hourly_rate, extra_cost):
    total_queries  = df["total_queries"].sum()
    total_cost     = df["total_cost"].sum() + extra_cost
    total_hours    = df["hours_saved"].sum()
    total_value    = total_hours * hourly_rate
    net_roi        = (total_value - total_cost) / total_cost * 100 if total_cost > 0 else 0
    cost_per_hour  = total_cost / total_hours if total_hours > 0 else 0
    cost_per_query = total_cost / total_queries if total_queries > 0 else 0
    value_per_q    = total_value / total_queries if total_queries > 0 else 0
    return {
        "total_queries":  total_queries,
        "total_cost":     total_cost,
        "total_hours":    total_hours,
        "total_value":    total_value,
        "net_roi":        net_roi,
        "cost_per_hour":  cost_per_hour,
        "cost_per_query": cost_per_query,
        "value_per_q":    value_per_q,
    }

kpi = compute_roi(monthly_df, tool_df, hourly_rate, total_additional_cost)

# ── Derived columns (must be computed before MoM so last/prev use correct values) ──

# Monthly: add platform cost per month — used in area chart and ROI bars
monthly_df["value_generated"]   = monthly_df["hours_saved"] * hourly_rate
monthly_df["total_cost_full"]   = monthly_df["total_cost"] + monthly_platform_cost
monthly_df["roi_pct"]           = (
    (monthly_df["value_generated"] - monthly_df["total_cost_full"]) /
    monthly_df["total_cost_full"] * 100
)

# Tool: allocate platform cost proportionally by query share
_platform_6mo               = monthly_platform_cost * 6
tool_df["value_generated"]  = tool_df["hours_saved"] * hourly_rate
tool_df["platform_alloc"]   = tool_df["queries"] / tool_df["queries"].sum() * _platform_6mo
tool_df["total_cost_full"]  = tool_df["total_cost"] + tool_df["platform_alloc"]
tool_df["roi_pct"]          = (
    (tool_df["value_generated"] - tool_df["total_cost_full"]) /
    tool_df["total_cost_full"] * 100
)

# Team
team_df["value_generated"] = team_df["hours_saved"] * hourly_rate
team_df["adoption_pct"]    = (team_df["adoption"] * 100).round(1)

# Month-over-month changes — now total_cost_full exists
last  = monthly_df.iloc[-1]
prev  = monthly_df.iloc[-2]
mom_q = (last.total_queries    - prev.total_queries)    / prev.total_queries    * 100
mom_c = (last.total_cost_full  - prev.total_cost_full)  / prev.total_cost_full  * 100
mom_h = (last.hours_saved      - prev.hours_saved)      / prev.hours_saved      * 100
mom_v = mom_h  # value tracks hours linearly at constant rate


# ─── Download report ──────────────────────────────────────────────────────────
def build_report():
    buf = StringIO()
    w = csv.writer(buf)
    w.writerow(["AI ROI Dashboard — Executive Summary Report"])
    w.writerow(["Generated by Unfold Data Science | Data is simulated"])
    w.writerow([])
    w.writerow(["KPI", "Value"])
    w.writerow(["Total AI Queries",       f"{int(kpi['total_queries']):,}"])
    w.writerow(["Total AI Spend",         f"${kpi['total_cost']:,.0f}"])
    w.writerow(["Hours Saved",            f"{kpi['total_hours']:,.0f}"])
    w.writerow(["Dollar Value Generated", f"${kpi['total_value']:,.0f}"])
    w.writerow(["Net ROI %",              f"{kpi['net_roi']:,.1f}%"])
    w.writerow(["Cost per Hour Saved",    f"${kpi['cost_per_hour']:.2f}"])
    w.writerow(["Cost per Query",         f"${kpi['cost_per_query']:.4f}"])
    w.writerow([])
    w.writerow(["Monthly Breakdown"])
    monthly_df[["month","total_queries","total_cost_full","hours_saved","value_generated","roi_pct"]].to_csv(buf, index=False)
    w.writerow([])
    w.writerow(["Tool Economics"])
    tool_df[["tool","queries","total_cost_full","hours_saved","value_generated","roi_pct"]].to_csv(buf, index=False)
    return buf.getvalue()

with download_placeholder:
    st.download_button(
        label="⬇ Download Report (CSV)",
        data=build_report(),
        file_name="ai_roi_report.csv",
        mime="text/csv",
        use_container_width=True,
    )


# ─── Page hero ────────────────────────────────────────────────────────────────
st.markdown("""
<div class='page-hero'>
  <h1>Enterprise AI ROI Dashboard</h1>
  <p>6-month view &nbsp;·&nbsp; Jan 2026 – Jun 2026 &nbsp;·&nbsp; 2,000-employee enterprise</p>
</div>
""", unsafe_allow_html=True)


# ─── TABS ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📈  Executive Summary",
    "🔧  Tool Economics",
    "👥  Team Adoption",
    "🧭  ROI Framework",
])


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 1 — EXECUTIVE SUMMARY
# ══════════════════════════════════════════════════════════════════════════════
with tab1:

    # ── Row 1: Metric Cards ───────────────────────────────────────────────────
    def metric_card(label, value, delta_val, delta_label, accent, prefix="", suffix=""):
        dir_class = "delta-up" if delta_val >= 0 else "delta-down"
        arrow     = "▲" if delta_val >= 0 else "▼"
        return f"""
        <div class='metric-card' style='border-top-color:{accent};'>
          <div class='card-label'>{label}</div>
          <div class='card-value'>{prefix}{value}{suffix}</div>
          <div class='card-delta {dir_class}'>{arrow} {abs(delta_val):.1f}% {delta_label}</div>
        </div>"""

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(metric_card(
            "Total AI Queries",
            f"{int(kpi['total_queries']):,}",
            mom_q, "MoM", "#00b4d8",
        ), unsafe_allow_html=True)
    with c2:
        st.markdown(metric_card(
            "Total AI Spend",
            f"${kpi['total_cost']:,.0f}",
            mom_c, "total cost MoM", "#e94560",
        ), unsafe_allow_html=True)
    with c3:
        st.markdown(metric_card(
            "Hours Saved",
            f"{kpi['total_hours']:,.0f}",
            mom_h, "MoM", "#ffd166",
        ), unsafe_allow_html=True)
    with c4:
        st.markdown(metric_card(
            "Dollar Value Generated",
            f"${kpi['total_value']:,.0f}",
            mom_v, "MoM", "#06d6a0",
        ), unsafe_allow_html=True)
    with c5:
        roi_color = "#06d6a0" if kpi["net_roi"] > 100 else "#ffd166" if kpi["net_roi"] > 0 else "#e94560"
        st.markdown(f"""
        <div class='metric-card' style='border-top-color:{roi_color};'>
          <div class='card-label'>Net ROI %</div>
          <div class='card-value' style='color:{roi_color};'>{kpi["net_roi"]:,.0f}%</div>
          <div class='card-delta delta-up'>▲ Value vs Cost over 6 months</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)

    # ── Row 2: Charts ─────────────────────────────────────────────────────────
    st.markdown("<div class='section-header'>Cost vs Value Trends</div>", unsafe_allow_html=True)
    ch1, ch2 = st.columns(2)

    with ch1:
        fig_area = go.Figure()
        fig_area.add_trace(go.Scatter(
            x=monthly_df["month"], y=monthly_df["value_generated"],
            name="Value Generated", fill="tozeroy",
            line=dict(color="#06d6a0", width=2.5),
            fillcolor="rgba(6,214,160,0.15)",
            hovertemplate="<b>%{x}</b><br>Value: $%{y:,.0f}<extra></extra>",
        ))
        fig_area.add_trace(go.Scatter(
            x=monthly_df["month"], y=monthly_df["total_cost_full"],
            name="AI Cost (incl. platform)", fill="tozeroy",
            line=dict(color="#e94560", width=2.5),
            fillcolor="rgba(233,69,96,0.20)",
            hovertemplate="<b>%{x}</b><br>Total Cost: $%{y:,.0f}<extra></extra>",
        ))
        fig_area.update_layout(
            **PLOTLY_LAYOUT,
            legend=_LEGEND,
            title=dict(text="Cost vs Value Over Time", font=dict(color="#f1f5f9", size=14)),
            height=320,
        )
        _apply_axes(fig_area)
        fig_area.update_yaxes(tickprefix="$")
        st.plotly_chart(fig_area, use_container_width=True)

    with ch2:
        bar_colors = [
            "#06d6a0" if r > 300 else "#ffd166" if r > 100 else "#e94560"
            for r in monthly_df["roi_pct"]
        ]
        fig_roi = go.Figure(go.Bar(
            x=monthly_df["month"],
            y=monthly_df["roi_pct"],
            marker_color=bar_colors,
            text=[f"{r:,.0f}%" for r in monthly_df["roi_pct"]],
            textposition="outside",
            textfont=dict(color="#e2e8f0", size=11),
            hovertemplate="<b>%{x}</b><br>ROI: %{y:,.0f}%<extra></extra>",
        ))
        fig_roi.update_layout(
            **PLOTLY_LAYOUT,
            legend=_LEGEND,
            title=dict(text="Monthly ROI %", font=dict(color="#f1f5f9", size=14)),
            height=320,
        )
        _apply_axes(fig_roi)
        fig_roi.update_yaxes(ticksuffix="%")
        st.plotly_chart(fig_roi, use_container_width=True)

    # ── Row 3: ROI Summary Box ────────────────────────────────────────────────
    st.markdown(f"""
    <div class='roi-summary'>
      <h3>📋 ROI Summary</h3>
      <p>
        Your AI investment of <strong style='color:#e94560;'>${kpi['total_cost']:,.0f}</strong>
        generated <strong style='color:#06d6a0;'>${kpi['total_value']:,.0f}</strong>
        in productivity value over 6 months, representing a
        <strong style='color:#00b4d8; font-size:18px;'>{kpi['net_roi']:,.0f}%</strong>
        return on investment.
      </p>
      <div style='margin-top:14px; display:flex; flex-wrap:wrap; gap:8px;'>
        <div class='inline-metric'>Cost per Hour Saved &nbsp; <span>${kpi['cost_per_hour']:.2f}</span></div>
        <div class='inline-metric'>Cost per Query &nbsp; <span>${kpi['cost_per_query']:.4f}</span></div>
        <div class='inline-metric'>Value per Query &nbsp; <span>${kpi['value_per_q']:.2f}</span></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Row 4: Formula Expander ───────────────────────────────────────────────
    with st.expander("🔢  How This ROI Is Calculated"):
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown(f"""
**Step 1 — Track Usage**
Query logs captured per tool per team via API gateway or LLM observability layer (LangFuse / LangSmith).

**Step 2 — Measure Time Saved**
Baseline task time established via pre-AI time-study or manager survey. Multiplied by query count.

**Step 3 — Calculate Value**
Productivity value = Hours Saved × Blended Hourly Rate (currently **${hourly_rate}/hr**).

**Step 4 — Compute ROI**
Total AI cost = per-query API costs + fixed monthly platform spend (currently **${monthly_platform_cost:,}/month**). Net ROI normalises value against this full cost — the same formula used in the headline KPI card above.
""")
        with col_b:
            st.code(f"""
# Step 1 — Usage
total_queries = {int(kpi['total_queries']):,}  # 6-month sum

# Step 2 — Time Saved
hours_saved = (queries × avg_minutes_saved) / 60
            = {kpi['total_hours']:,.0f} hours

# Step 3 — Value  (hourly_rate = ${hourly_rate})
value_generated = {kpi['total_hours']:,.0f} × {hourly_rate}
                = ${kpi['total_value']:,.0f}

# Step 4 — ROI
query_api_cost    = ${kpi['total_cost'] - monthly_platform_cost*6:,.0f}
platform_cost     = ${monthly_platform_cost:,}/mo × 6 = ${monthly_platform_cost*6:,}
total_ai_cost     = ${kpi['total_cost']:,.0f}

ROI = (${kpi['total_value']:,.0f} − ${kpi['total_cost']:,.0f})
      / ${kpi['total_cost']:,.0f} × 100
    = {kpi['net_roi']:,.0f}%
""", language="python")


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 2 — TOOL ECONOMICS
# ══════════════════════════════════════════════════════════════════════════════
with tab2:

    # ── ROI by tool ───────────────────────────────────────────────────────────
    st.markdown("<div class='section-header'>ROI by AI Tool</div>", unsafe_allow_html=True)
    tool_sorted = tool_df.sort_values("roi_pct")
    fig_hbar = go.Figure(go.Bar(
        y=tool_sorted["tool"],
        x=tool_sorted["roi_pct"],
        orientation="h",
        marker_color=tool_sorted["color"].tolist(),
        text=[f"{r:,.0f}%" for r in tool_sorted["roi_pct"]],
        textposition="outside",
        textfont=dict(color="#e2e8f0"),
        hovertemplate="<b>%{y}</b><br>ROI: %{x:,.0f}%<extra></extra>",
    ))
    fig_hbar.update_layout(
        **PLOTLY_LAYOUT,
        legend=_LEGEND,
        height=280,
        title=dict(text="Return on Investment by Tool (sorted)", font=dict(color="#f1f5f9", size=14)),
    )
    _apply_axes(fig_hbar)
    fig_hbar.update_xaxes(ticksuffix="%")
    st.plotly_chart(fig_hbar, use_container_width=True)

    # ── Cost distribution + table ─────────────────────────────────────────────
    cc1, cc2 = st.columns([1, 2])
    with cc1:
        st.markdown("<div class='section-header'>Cost Distribution</div>", unsafe_allow_html=True)
        fig_donut = go.Figure(go.Pie(
            labels=tool_df["tool"],
            values=tool_df["total_cost_full"],
            hole=0.55,
            marker=dict(colors=tool_df["color"].tolist(), line=dict(color="#0f172a", width=3)),
            textinfo="label+percent",
            textfont=dict(color="#e2e8f0", size=11),
            hovertemplate="<b>%{label}</b><br>Cost: $%{value:,.0f}<br>Share: %{percent}<extra></extra>",
        ))
        fig_donut.update_layout(
            **PLOTLY_LAYOUT,
            height=300,
            showlegend=False,
            title=dict(text="Spend Share by Tool", font=dict(color="#f1f5f9", size=14)),
            annotations=[dict(
                text=f"${tool_df['total_cost_full'].sum():,.0f}",
                x=0.5, y=0.5, font_size=18, font_color="#f1f5f9",
                showarrow=False,
            )],
        )
        st.plotly_chart(fig_donut, use_container_width=True)


    with cc2:
        st.markdown("<div class='section-header'>Tool Performance Table</div>", unsafe_allow_html=True)
        best_tool = tool_df.loc[tool_df["roi_pct"].idxmax(), "tool"]
        worst_tool = tool_df.loc[tool_df["roi_pct"].idxmin(), "tool"]
        rows_html = ""
        for _, r in tool_df.sort_values("roi_pct", ascending=False).iterrows():
            row_class = "highlight-green" if r.tool == best_tool else "highlight-red" if r.tool == worst_tool else ""
            rows_html += f"""
            <tr class='{row_class}'>
              <td><strong>{r.tool}</strong></td>
              <td>{int(r.queries):,}</td>
              <td>${r.cost_per_query:.3f}</td>
              <td>${r.total_cost_full:,.0f}</td>
              <td>{r.hours_saved:,.0f}</td>
              <td>${r.value_generated:,.0f}</td>
              <td><strong>{r.roi_pct:,.0f}%</strong></td>
            </tr>"""
        st.markdown(f"""
        <div style='overflow-x:auto;'>
        <table class='styled-table'>
          <thead><tr>
            <th>Tool</th><th>Queries</th><th>Cost/Query</th>
            <th>Total Cost (incl. platform)</th><th>Hours Saved</th>
            <th>Value (@${hourly_rate}/hr)</th><th>ROI %</th>
          </tr></thead>
          <tbody>{rows_html}</tbody>
        </table>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    st.info("""
**Emerging Metric: LCOAI — Levelized Cost of AI**

Like solar energy's LCOE (Levelized Cost of Energy), **LCOAI** calculates the fully-loaded cost per
useful AI output across the entire lifecycle: model training, inference, maintenance, retraining,
and human review overhead. Use it to make apples-to-apples comparisons between API-based
deployments and self-hosted open-source models — the per-query API price rarely tells the whole story.
""")


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 3 — TEAM ADOPTION
# ══════════════════════════════════════════════════════════════════════════════
with tab3:

    # ── Grouped bar ───────────────────────────────────────────────────────────
    st.markdown("<div class='section-header'>Adoption Rate vs Hours Saved by Team</div>", unsafe_allow_html=True)
    fig_group = make_subplots(specs=[[{"secondary_y": True}]])
    fig_group.add_trace(go.Bar(
        name="Adoption Rate (%)",
        x=team_df["team"],
        y=team_df["adoption_pct"],
        marker_color="#00b4d8",
        hovertemplate="<b>%{x}</b><br>Adoption: %{y:.1f}%<extra></extra>",
    ), secondary_y=False)
    fig_group.add_trace(go.Bar(
        name="Hours Saved",
        x=team_df["team"],
        y=team_df["hours_saved"],
        marker_color="#06d6a0",
        hovertemplate="<b>%{x}</b><br>Hours Saved: %{y:,.0f}<extra></extra>",
    ), secondary_y=True)
    fig_group.update_layout(
        **PLOTLY_LAYOUT,
        barmode="group",
        height=340,
        title=dict(text="Team-Level Adoption vs Output", font=dict(color="#f1f5f9", size=14)),
        legend=dict(
            **_LEGEND,
            orientation="h",
            x=0.5, y=-0.18,
            xanchor="center", yanchor="top",
            font=dict(color="#e2e8f0", size=12),
        ),
    )
    fig_group.update_yaxes(title_text="Adoption %", ticksuffix="%", secondary_y=False, **_AXIS)
    fig_group.update_yaxes(title_text="Hours Saved", secondary_y=True, **_AXIS)
    fig_group.update_xaxes(**_AXIS)
    st.plotly_chart(fig_group, use_container_width=True)

    # ── Scatter ───────────────────────────────────────────────────────────────
    st.markdown("<div class='section-header'>Adoption vs Satisfaction (bubble size = queries)</div>", unsafe_allow_html=True)
    fig_scatter = px.scatter(
        team_df,
        x="adoption_pct", y="satisfaction",
        size="queries", color="team",
        text="team",
        size_max=60,
        color_discrete_sequence=["#00b4d8","#9b5de5","#06d6a0","#ffd166","#e94560","#f77f00"],
        labels={"adoption_pct": "Adoption Rate (%)", "satisfaction": "Satisfaction Score (1–5)"},
    )
    fig_scatter.update_traces(
        textposition="top center",
        textfont=dict(color="#e2e8f0", size=11),
        marker=dict(line=dict(width=2, color="#0f172a")),
        hovertemplate="<b>%{text}</b><br>Adoption: %{x:.1f}%<br>Satisfaction: %{y:.1f}<extra></extra>",
    )
    fig_scatter.update_layout(
        **PLOTLY_LAYOUT,
        legend=_LEGEND,
        height=340,
        title=dict(text="Does Higher Adoption = Higher Satisfaction?", font=dict(color="#f1f5f9", size=14)),
    )
    _apply_axes(fig_scatter)
    st.plotly_chart(fig_scatter, use_container_width=True)

    # ── Team table ────────────────────────────────────────────────────────────
    st.markdown("<div class='section-header'>Team Performance Table</div>", unsafe_allow_html=True)

    def adoption_bar_html(pct):
        if pct >= 70:
            color = "#06d6a0"
        elif pct >= 50:
            color = "#ffd166"
        else:
            color = "#e94560"
        return f"""
        <div class='prog-wrap'>
          <div class='prog-fill' style='width:{pct}%; background:{color};'></div>
        </div>
        <div style='font-size:11px; color:#94a3b8; margin-top:2px;'>{pct:.1f}%</div>"""

    team_rows = ""
    for _, r in team_df.iterrows():
        sat_color = "#06d6a0" if r.satisfaction >= 4.3 else "#ffd166" if r.satisfaction >= 3.9 else "#e94560"
        team_rows += f"""
        <tr>
          <td><strong>{r.team}</strong></td>
          <td style='text-align:center;'>{r.team_size}</td>
          <td style='text-align:center;'>{r.ai_users}</td>
          <td style='width:120px;'>{adoption_bar_html(r.adoption_pct)}</td>
          <td>{int(r.queries):,}</td>
          <td>{r.hours_saved:,.0f}</td>
          <td>${r.value_generated:,.0f}</td>
          <td style='color:{sat_color}; font-weight:700; text-align:center;'>{'★' * round(r.satisfaction)} {r.satisfaction:.1f}</td>
        </tr>"""

    st.markdown(f"""
    <div style='overflow-x:auto;'>
    <table class='styled-table'>
      <thead><tr>
        <th>Team</th><th>Size</th><th>AI Users</th>
        <th>Adoption</th><th>Queries</th>
        <th>Hrs Saved</th><th>Value (@${hourly_rate}/hr)</th><th>Satisfaction</th>
      </tr></thead>
      <tbody>{team_rows}</tbody>
    </table>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    low_adoption_teams = team_df[team_df["adoption"] < 0.5]["team"].tolist()
    teams_str = ", ".join(low_adoption_teams) if low_adoption_teams else "None"
    st.warning(f"""
**Shadow AI Risk Alert**

67% of enterprises lack complete visibility into AI tool usage. Teams with <50% official
adoption (**{teams_str}**) likely have the highest shadow AI risk — employees using personal
ChatGPT accounts or consumer AI tools with sensitive company data, creating compliance,
data privacy, and security exposure that does not appear in these metrics.
""")


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 4 — ROI FRAMEWORK
# ══════════════════════════════════════════════════════════════════════════════
with tab4:

    stage_config = {
        "Exploring": {
            "num": "01", "color": "#ffd166",
            "tagline": "Are people using it?",
            "metrics": [
                "Active users per week (target: >50% of licensed seats)",
                "Tool adoption rate by team (goal: identify the champion teams)",
                "Query volume trend (week-over-week growth)",
                "User satisfaction scores (quick Typeform pulse survey)",
                "Top 3 use cases by query volume",
            ],
            "anti_pattern": "Don't try to prove dollar ROI here. You're building the **usage baseline**. Forcing premature ROI calculations before you have 60+ days of data will produce misleading numbers that erode trust with leadership.",
            "cfp_pitch": f"We have **{int(team_df['adoption_pct'].mean())}% adoption** across {len(team_df)} teams, with accelerating usage (+{mom_q:.0f}% MoM). We are building the measurement infrastructure to quantify value in Stage 2. Next milestone: 90-day usage baseline by end of quarter.",
        },
        "Optimizing": {
            "num": "02", "color": "#00b4d8",
            "tagline": "Is it saving time & money?",
            "metrics": [
                "Hours saved per task type (pre/post time-study or sampling)",
                "Cost per AI query by tool (normalized for fair comparison)",
                "Throughput increase — tickets closed, docs reviewed, PRs merged",
                "Automation rate (% of workflow steps handled by AI without human edit)",
                "Cost-per-outcome vs baseline (e.g., cost per support ticket resolved)",
            ],
            "anti_pattern": "Don't just report 'time saved' in hours — connect it to **dollar value** using blended hourly rates. Without the dollar translation, Finance will not engage and the metric lives only in the IT budget conversation.",
            "cfp_pitch": f"Our AI tools saved **{kpi['total_hours']:,.0f} hours** in H1 2026, worth **${kpi['total_value']:,.0f}** at ${hourly_rate}/hr against **${kpi['total_cost']:,.0f}** in total costs — a **{kpi['net_roi']:,.0f}% ROI**. We recommend extending licenses to the 3 lowest-adoption teams to expand the base.",
        },
        "Enhancing": {
            "num": "03", "color": "#9b5de5",
            "tagline": "Is it improving quality?",
            "metrics": [
                "Error rate reduction (before/after audit sample, same task type)",
                "Customer satisfaction delta — CSAT or NPS trend since AI deployment",
                "Decision quality scores (manager review rubric, blind scoring)",
                "First-contact resolution rate (support teams)",
                "Rework rate (% of AI outputs requiring significant human correction)",
            ],
            "anti_pattern": "Don't confuse **correlation with causation**. If CSAT improved while you deployed AI, other factors (new hire, product fix, seasonal) may explain it. Use controlled A/B comparisons — AI-assisted reps vs non-assisted reps in the same cohort.",
            "cfp_pitch": "AI-assisted customer support reduced resolution time by 34% while improving CSAT from 3.8 to 4.3 (controlled cohort study, n=1,200 tickets), preventing an estimated **$1.2M in churn risk** based on our historical churn-to-satisfaction model.",
        },
        "Transforming": {
            "num": "04", "color": "#06d6a0",
            "tagline": "Is it driving new revenue?",
            "metrics": [
                "Revenue from AI-enabled products or features (direct attribution)",
                "New market penetration speed (time-to-launch reduction)",
                "Innovation cycle time reduction (ideation to prototype)",
                "Competitive differentiation metrics (win rate change in AI-featured deals)",
                "Customer lifetime value uplift from AI-personalized experiences",
            ],
            "anti_pattern": "Don't claim **AI drove all revenue** — isolate AI's contribution from organic growth using incrementality testing. A holdout group, even 10% of users, gives you defensible attribution that survives CFO scrutiny.",
            "cfp_pitch": "Our AI-powered recommendation engine generated **$4.2M in attributable incremental revenue** (holdout test, 90-day window), with a **12-month payback** on our $1.8M total investment. The model is now flagged for expansion to 3 additional product lines.",
        },
    }

    # Stage pill bar
    stage_order = ["Exploring", "Optimizing", "Enhancing", "Transforming"]
    pills_html = "<div class='stage-bar'>"
    for s in stage_order:
        cfg = stage_config[s]
        active = "active" if s == maturity_stage else ""
        pills_html += f"""
        <div class='stage-pill {active}' style='background:{cfg["color"]}22; border:2px solid {cfg["color"]};'>
          <span class='stage-num' style='color:{cfg["color"]};'>{cfg["num"]}</span>
          <span class='stage-name' style='color:#f1f5f9;'>{s}</span>
          <span class='stage-sub' style='color:{cfg["color"]};'>{cfg["tagline"]}</span>
        </div>"""
    pills_html += "</div>"
    st.markdown(pills_html, unsafe_allow_html=True)

    # Selected stage detail
    sel = stage_config[maturity_stage]
    st.markdown(f"""
    <div style='background:{sel["color"]}18; border:2px solid {sel["color"]}; border-radius:12px;
                padding:24px; margin-bottom:20px;'>
      <div style='font-size:22px; font-weight:800; color:{sel["color"]}; margin-bottom:4px;'>
        Stage {sel["num"]}: {maturity_stage}
      </div>
      <div style='font-size:14px; color:#94a3b8;'>{sel["tagline"]}</div>
    </div>
    """, unsafe_allow_html=True)

    frame_l, frame_r = st.columns([1, 1])
    with frame_l:
        st.markdown(f"<div class='section-header' style='border-left-color:{sel['color']};'>Key Metrics to Track</div>",
                    unsafe_allow_html=True)
        for m in sel["metrics"]:
            st.markdown(f"<div style='padding:6px 0 6px 14px; border-left:2px solid {sel['color']}55; "
                        f"color:#cbd5e1; font-size:14px; margin-bottom:6px;'>• {m}</div>",
                        unsafe_allow_html=True)

    with frame_r:
        st.markdown("<div class='section-header'>Anti-Pattern</div>", unsafe_allow_html=True)
        st.error(f"**What NOT to do at this stage:**\n\n{sel['anti_pattern']}")
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        st.markdown("<div class='section-header'>CFO Pitch Script</div>", unsafe_allow_html=True)
        st.success(f"**Exact words for your next leadership review:**\n\n{sel['cfp_pitch']}")

    # Always-visible bottom
    st.markdown("<hr style='border-color:#1e293b; margin:32px 0 24px;'>", unsafe_allow_html=True)
    st.warning("""
**The #1 Mistake in AI ROI Measurement**

Without a *before* measurement, every ROI claim is anecdotal.
Before deploying any AI tool, document: how long the task takes manually, the error rate,
throughput per person, and cost per unit — even a rough estimate is better than nothing.
You cannot calculate the delta without a baseline.
""")
    st.code("""
# Core ROI Formula
ROI = (Hours_Saved × Hourly_Rate − Total_AI_Cost) / Total_AI_Cost × 100

# Where:
#   Hours_Saved    = Σ (queries_per_task × avg_minutes_saved_per_task) / 60
#   Hourly_Rate    = blended rate across roles that use the tool
#   Total_AI_Cost  = Σ (cost_per_query × queries) + platform_fees + eng_overhead
""", language="python")


# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown("""
<div style='margin-top:48px; padding:20px; border-top:1px solid #1e293b;
            text-align:center; color:#475569; font-size:12px; line-height:2;'>
  Data is simulated for demonstration purposes.<br>
  In production, connect to your <strong>API gateway logs</strong>,
  LLM observability platform (<strong>LangSmith / LangFuse</strong>),
  and HR systems for real-time ROI tracking.<br><br>
  Built with Streamlit · Plotly · Pandas &nbsp;|&nbsp; Unfold Data Science
</div>
""", unsafe_allow_html=True)
