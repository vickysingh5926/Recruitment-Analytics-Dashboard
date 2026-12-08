import streamlit as st
import os
import time
import json
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from sklearn.ensemble import RandomForestClassifier

# Page configuration
st.set_page_config(
    page_title="Recruitment Analytics Dashboard",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Gradient Background effect for headers with rotating radial flare */
    .main-header {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 20px;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin-bottom: 25px;
        box-shadow: 0 10px 25px rgba(30, 60, 114, 0.35);
        animation: fadeIn 1.5s ease-in-out;
        position: relative;
        overflow: hidden;
    }
    
    .main-header::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.12) 0%, transparent 60%);
        animation: rotateBg 12s linear infinite;
        pointer-events: none;
    }
    
    @keyframes rotateBg {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* Animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(-12px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    /* KPI Cards Container */
    .kpi-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
        gap: 15px;
        margin-bottom: 30px;
        perspective: 1000px;
    }
    
    /* KPI Card styling with 3D glassmorphism tilt */
    .kpi-card {
        background: rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.08);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        text-align: center;
        transition: transform 0.6s cubic-bezier(0.25, 0.8, 0.25, 1), box-shadow 0.6s ease, border-color 0.6s ease;
        transform-style: preserve-3d;
    }
    
    .kpi-card:hover {
        transform: translateY(-8px) rotateX(8deg) rotateY(-8deg);
        box-shadow: 0 15px 45px 0 rgba(31, 38, 135, 0.18), 0 0 25px rgba(30, 136, 229, 0.25);
        border-color: rgba(30, 136, 229, 0.5);
    }
    
    /* Card borders based on colors */
    .blue-card { border-top: 5px solid #1e88e5; }
    .orange-card { border-top: 5px solid #fb8c00; }
    .red-card { border-top: 5px solid #e53935; }
    .green-card { border-top: 5px solid #43a047; }
    
    .kpi-title {
        font-size: 14px;
        color: #78909c;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-weight: 600;
        margin-bottom: 8px;
        transform: translateZ(10px); /* Push text in 3D space */
    }
    
    .kpi-value {
        font-size: 32px;
        font-weight: 700;
        color: #1e293b;
        transform: translateZ(20px); /* Push value in 3D space */
    }
    
    /* 3D button click style */
    div.stButton > button {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%) !important;
        color: white !important;
        border-radius: 8px !important;
        padding: 10px 24px !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 12px rgba(30, 60, 114, 0.3) !important;
        border: none !important;
        transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1) !important;
        transform-style: preserve-3d;
    }
    
    div.stButton > button:hover {
        transform: translateY(-3px) scale(1.02) !important;
        box-shadow: 0 6px 20px rgba(30, 60, 114, 0.45), 0 0 15px rgba(30, 136, 229, 0.3) !important;
    }
    
    div.stButton > button:active {
        transform: translateY(1px) scale(0.98) !important;
        box-shadow: 0 2px 8px rgba(30, 60, 114, 0.2) !important;
    }
    
    /* Make dark mode friendly text */
    @media (prefers-color-scheme: dark) {
        .kpi-value { color: #f1f5f9; }
        .kpi-title { color: #94a3b8; }
        .kpi-card { background: rgba(15, 23, 42, 0.45); }
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# Data Loader and Processor
# -------------------------------------------------------------
@st.cache_data
def load_and_transform():
    from etl.extract import extract_data
    from etl.transform import transform_data
    
    candidates, interviews, offers = extract_data()
    metrics = transform_data(candidates, interviews, offers)
    
    return metrics, candidates, interviews, offers

# Load processed analytics data
try:
    metrics, raw_c, raw_i, raw_o = load_and_transform()
except Exception as e:
    st.error(f"Error executing data ETL pipelines: {e}")
    # In case paths are messed up locally, generate inline
    from etl.generator import generate_recruitment_data
    from etl.transform import transform_data
    generate_recruitment_data("data")
    raw_c = pd.read_csv("data/candidates.csv")
    raw_i = pd.read_csv("data/interviews.csv")
    raw_o = pd.read_csv("data/offers.csv")
    metrics = transform_data(raw_c, raw_i, raw_o)

candidates_full = metrics["candidates_full"].copy()
recruiter_perf = metrics["recruiter_performance"].copy()
role_pipeline = metrics["role_pipeline"].copy()
kpis = metrics["kpis"]

# Convert date column in candidates_full
candidates_full["application_date"] = pd.to_datetime(candidates_full["application_date"])

# -------------------------------------------------------------
# Sidebar Navigation and Filters
# -------------------------------------------------------------
st.sidebar.title("📊 RecruiterOps")
st.sidebar.markdown("---")

page = st.sidebar.selectbox(
    "Navigation Menu",
    [
        "🚀 Executive Overview",
        "🌪️ Recruitment Funnel",
        "💼 Role Analytics",
        "🎓 College Analytics",
        "👥 Recruiter & DAG Orchestrator",
        "🎯 Candidate Ranker & AI Predictor"
    ]
)

st.sidebar.markdown("---")
st.sidebar.subheader("🎛️ Dashboard Filters")

# Date range selection
min_date = candidates_full["application_date"].min().to_pydatetime()
max_date = candidates_full["application_date"].max().to_pydatetime()
date_range = st.sidebar.date_input(
    "Application Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Role selection filter
all_roles = sorted(candidates_full["role_applied"].unique())
selected_roles = st.sidebar.multiselect(
    "Filter by Job Role",
    options=all_roles,
    default=all_roles
)

# College Tier filter
all_tiers = sorted(candidates_full["college_tier"].unique())
selected_tiers = st.sidebar.multiselect(
    "Filter by College Tier",
    options=all_tiers,
    default=all_tiers
)

# Filter Dataset based on sidebar inputs
start_date = pd.to_datetime(date_range[0])
end_date = pd.to_datetime(date_range[1]) if len(date_range) > 1 else pd.to_datetime(date_range[0])

filtered_df = candidates_full[
    (candidates_full["application_date"] >= start_date) &
    (candidates_full["application_date"] <= end_date) &
    (candidates_full["role_applied"].isin(selected_roles)) &
    (candidates_full["college_tier"].isin(selected_tiers))
]

# Recalculate KPIs based on filters
filtered_candidates_list = filtered_df["candidate_id"].unique()
filtered_raw_i = raw_i[raw_i["candidate_id"].isin(filtered_candidates_list)]
filtered_raw_o = raw_o[raw_o["candidate_id"].isin(filtered_candidates_list)]

f_apps = len(filtered_df)
f_screened = filtered_raw_i[filtered_raw_i["round_name"] == "Screening"].shape[0]
f_interviewed = filtered_raw_i[filtered_raw_i["round_name"] == "Technical Interview"].shape[0]
f_offers = len(filtered_raw_o)
f_hired = len(filtered_raw_o[filtered_raw_o["offer_status"] == "Accepted"])

f_hiring_rate = f_hired / f_apps if f_apps > 0 else 0.0
f_acceptance_rate = f_hired / f_offers if f_offers > 0 else 0.0

tth_df = filtered_df[filtered_df["offer_status"] == "Accepted"].copy()
if not tth_df.empty:
    tth_df["time_to_hire"] = (pd.to_datetime(tth_df["offer_date"]) - tth_df["application_date"]).dt.days
    f_tth = tth_df["time_to_hire"].mean()
else:
    f_tth = 0.0

# -------------------------------------------------------------
# PAGE 1: Executive Overview
# -------------------------------------------------------------
if page == "🚀 Executive Overview":
    st.markdown("""
        <div class='main-header'>
            <h1>Recruitment Operations Executive Dashboard</h1>
            <p>High-level Recruitment Metrics, Application Pipelines, and Hiring Performance Trends</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Glassmorphic KPI Cards
    st.markdown(f"""
        <div class='kpi-container'>
            <div class='kpi-card blue-card'>
                <div class='kpi-title'>Total Applications</div>
                <div class='kpi-value'>{f_apps:,}</div>
            </div>
            <div class='kpi-card orange-card'>
                <div class='kpi-title'>Screenings Conducted</div>
                <div class='kpi-value'>{f_screened:,}</div>
            </div>
            <div class='kpi-card orange-card'>
                <div class='kpi-title'>Interviews Conducted</div>
                <div class='kpi-value'>{f_interviewed:,}</div>
            </div>
            <div class='kpi-card red-card'>
                <div class='kpi-title'>Offers Released</div>
                <div class='kpi-value'>{f_offers:,}</div>
            </div>
            <div class='kpi-card green-card'>
                <div class='kpi-title'>Hires Completed</div>
                <div class='kpi-value'>{f_hired:,}</div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Extra sub-KPIs
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Overall Hiring Rate", f"{f_hiring_rate*100:.2f}%", help="Hired candidates / Total applications")
    with col2:
        st.metric("Offer Acceptance Rate", f"{f_acceptance_rate*100:.2f}%", help="Accepted offers / Total offers")
    with col3:
        st.metric("Average Time to Hire", f"{f_tth:.1f} Days", help="Average days from application to offer accept date")
        
    st.markdown("---")
    
    # Animated Time Series Chart
    st.subheader("📈 Animated Hiring Trend Over Time")
    
    # Pre-process cumulative counts over time
    if not filtered_df.empty:
        filtered_df = filtered_df.sort_values("application_date")
        filtered_df["month"] = filtered_df["application_date"].dt.strftime("%Y-%m")
        
        # Monthly grouping
        monthly_stats = filtered_df.groupby("month").size().reset_index(name="applications")
        
        # Merge with monthly hires
        hired_candidates = filtered_df[filtered_df["offer_status"] == "Accepted"]
        monthly_hires = hired_candidates.groupby("month").size().reset_index(name="hires")
        
        monthly_combined = pd.merge(monthly_stats, monthly_hires, on="month", how="outer").fillna(0)
        monthly_combined = monthly_combined.sort_values("month")
        
        # Create cumulative series
        monthly_combined["cum_applications"] = monthly_combined["applications"].cumsum()
        monthly_combined["cum_hires"] = monthly_combined["hires"].cumsum()
        
        # Melt for plotting
        melted = pd.melt(
            monthly_combined, 
            id_vars=["month"], 
            value_vars=["cum_applications", "cum_hires"],
            var_name="Metric", 
            value_name="Count"
        )
        melted["Metric"] = melted["Metric"].replace({
            "cum_applications": "Cumulative Applications", 
            "cum_hires": "Cumulative Hires"
        })
        
        # Plotly animated/interactive chart
        fig = px.area(
            melted, 
            x="month", 
            y="Count", 
            color="Metric",
            title="Cumulative Growth of Applications and Hires",
            color_discrete_map={
                "Cumulative Applications": "#1e88e5",
                "Cumulative Hires": "#43a047"
            },
            labels={"month": "Month", "Count": "Cumulative Candidates"},
            template="plotly_white"
        )
        fig.update_layout(
            hovermode="x unified",
            xaxis_title="Timeline (Months)",
            yaxis_title="Volume",
            legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01)
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No data found for the selected filter combination.")

# -------------------------------------------------------------
# PAGE 2: Recruitment Funnel
# -------------------------------------------------------------
elif page == "🌪️ Recruitment Funnel":
    st.markdown("""
        <div class='main-header'>
            <h1>Candidate Recruitment Funnel</h1>
            <p>Analyze candidate stage conversions, drops, and throughput rates</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Calculate Funnel Stages
    funnel_data = pd.DataFrame({
        "Stage": ["Applications", "Screened", "Interviewed", "Offers Released", "Joined / Hired"],
        "Count": [f_apps, f_screened, f_interviewed, f_offers, f_hired]
    })
    
    # Add conversion calculations
    funnel_data["Conversion from Start (%)"] = (funnel_data["Count"] / f_apps * 100).round(1) if f_apps > 0 else 0
    funnel_data["Conversion from Previous (%)"] = 100.0
    for idx in range(1, len(funnel_data)):
        prev_val = funnel_data.loc[idx - 1, "Count"]
        curr_val = funnel_data.loc[idx, "Count"]
        funnel_data.loc[idx, "Conversion from Previous (%)"] = round((curr_val / prev_val * 100), 1) if prev_val > 0 else 0
        
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Plotly Funnel Chart
        fig = go.Figure(go.Funnel(
            y=funnel_data["Stage"],
            x=funnel_data["Count"],
            textinfo="value+percent initial+percent previous",
            marker=dict(
                color=["#1e88e5", "#fb8c00", "#f57c00", "#e53935", "#43a047"],
                line=dict(width=1, color="#fff")
            ),
            connector=dict(fillcolor="rgba(120, 144, 156, 0.3)")
        ))
        fig.update_layout(
            title="Candidate Throughput Conversion Funnel",
            yaxis_title="Funnel Stage",
            template="plotly_white"
        )
        st.plotly_chart(fig, use_container_width=True)
        
    with col2:
        st.subheader("📊 Conversion Metrics")
        st.write("Throughput rates breakdown for recruiter reporting:")
        st.dataframe(funnel_data, hide_index=True)
        
        # Display key conversions
        total_funnel_efficiency = (f_hired / f_apps * 100) if f_apps > 0 else 0
        st.markdown("### 🔑 Key Insight")
        st.markdown(f"- **Overall Conversion Efficiency**: **{total_funnel_efficiency:.2f}%** of all candidates who applied were successfully hired.")
        st.markdown(f"- **Screening to Technical Conversion**: **{funnel_data.loc[2, 'Conversion from Previous (%)']}%** of screened candidates made it to technical interviews.")
        st.markdown(f"- **Offer Acceptance Conversion**: **{f_acceptance_rate*100:.1f}%** of candidates accepted offer terms.")

# -------------------------------------------------------------
# PAGE 3: Role Analytics
# -------------------------------------------------------------
elif page == "💼 Role Analytics":
    st.markdown("""
        <div class='main-header'>
            <h1>Role Analytics & 3D Candidate Mapping</h1>
            <p>Salary, Experience, and Scoring breakdowns per candidate profile and job roles</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    
    if not filtered_df.empty:
        with col1:
            role_counts = filtered_df.groupby("role_applied").size().reset_index(name="Applications")
            fig_bar = px.bar(
                role_counts, 
                x="role_applied", 
                y="Applications", 
                title="Applications Volume by Role",
                color="role_applied",
                color_discrete_sequence=px.colors.qualitative.Prism,
                template="plotly_white"
            )
            st.plotly_chart(fig_bar, use_container_width=True)
            
        with col2:
            accepted_salaries = filtered_df[filtered_df["offer_status"] == "Accepted"]
            if not accepted_salaries.empty:
                avg_salary = accepted_salaries.groupby("role_applied")["offered_salary"].mean().reset_index(name="Average Salary ($)")
                fig_sal = px.bar(
                    avg_salary, 
                    x="role_applied", 
                    y="Average Salary ($)", 
                    title="Average Accepted Salary by Role ($)",
                    color="role_applied",
                    color_discrete_sequence=px.colors.qualitative.Safe,
                    template="plotly_white"
                )
                st.plotly_chart(fig_sal, use_container_width=True)
            else:
                st.info("No salary details available. Apply filter or extend date range to view accepted offers.")
                
        st.markdown("---")
        
        # Interactive 3D Scatter Plot
        st.subheader("🌌 Candidate 3D Clustering Map")
        st.write("Analyze candidate distributions based on Experience, Offered Salary (where applicable), and Composite Score.")
        
        animate_3d = st.checkbox("🎬 Enable Animated Monthly Application Flow", value=False, help="Animate candidate applications over the timeline.")
        
        df_3d = filtered_df.copy()
        
        role_base_salaries = {
            "Software Engineer": 95000, "Data Analyst": 75000, "Product Manager": 110000,
            "QA Engineer": 70000, "DevOps Engineer": 90000, "Data Engineer": 92000
        }
        df_3d["offered_salary"] = df_3d.apply(
            lambda row: row["offered_salary"] if not pd.isna(row["offered_salary"]) else (role_base_salaries.get(row["role_applied"], 80000) * (1.0 + row["experience_years"]*0.05)),
            axis=1
        )
        
        if animate_3d:
            df_3d["month"] = df_3d["application_date"].dt.strftime("%Y-%m")
            df_3d = df_3d.sort_values(by="month")
            
            fig_3d = px.scatter_3d(
                df_3d,
                x="experience_years",
                y="offered_salary",
                z="final_score",
                color="offer_status",
                size="final_score",
                symbol="college_tier",
                animation_frame="month",
                hover_name="name",
                hover_data=["college", "role_applied"],
                color_discrete_map={
                    "Accepted": "#43a047",
                    "Rejected": "#e53935",
                    "Pending": "#fb8c00",
                    "In Progress": "#1e88e5"
                },
                title="3D Scatter Plot: Experience vs. Salary vs. Final Score (Animated by Month)",
                labels={
                    "experience_years": "Experience (Years)",
                    "offered_salary": "Offered Salary ($)",
                    "final_score": "Composite Score (0-100)"
                },
                template="plotly_white"
            )
            # Set fixed ranges for animation
            fig_3d.update_layout(
                margin=dict(l=0, r=0, b=0, t=40),
                scene=dict(
                    xaxis=dict(range=[-1, 16], backgroundcolor="rgba(0, 0, 0, 0.02)", gridcolor="white", showbackground=True, zerolinecolor="white"),
                    yaxis=dict(range=[df_3d["offered_salary"].min() * 0.9, df_3d["offered_salary"].max() * 1.1], backgroundcolor="rgba(0, 0, 0, 0.02)", gridcolor="white", showbackground=True, zerolinecolor="white"),
                    zaxis=dict(range=[-5, 105], backgroundcolor="rgba(0, 0, 0, 0.02)", gridcolor="white", showbackground=True, zerolinecolor="white"),
                )
            )
        else:
            fig_3d = px.scatter_3d(
                df_3d,
                x="experience_years",
                y="offered_salary",
                z="final_score",
                color="offer_status",
                size="final_score",
                symbol="college_tier",
                hover_name="name",
                hover_data=["college", "role_applied"],
                color_discrete_map={
                    "Accepted": "#43a047",
                    "Rejected": "#e53935",
                    "Pending": "#fb8c00",
                    "In Progress": "#1e88e5"
                },
                title="3D Scatter Plot: Experience vs. Salary vs. Final Score",
                labels={
                    "experience_years": "Experience (Years)",
                    "offered_salary": "Offered Salary ($)",
                    "final_score": "Composite Score (0-100)"
                },
                template="plotly_white"
            )
            fig_3d.update_layout(
                margin=dict(l=0, r=0, b=0, t=40),
                scene=dict(
                    xaxis=dict(backgroundcolor="rgba(0, 0, 0, 0.02)", gridcolor="white", showbackground=True, zerolinecolor="white"),
                    yaxis=dict(backgroundcolor="rgba(0, 0, 0, 0.02)", gridcolor="white", showbackground=True, zerolinecolor="white"),
                    zaxis=dict(backgroundcolor="rgba(0, 0, 0, 0.02)", gridcolor="white", showbackground=True, zerolinecolor="white"),
                )
            )
        
        st.plotly_chart(fig_3d, use_container_width=True)
    else:
        st.warning("No data matches selected filter parameters.")

# -------------------------------------------------------------
# PAGE 4: College Analytics
# -------------------------------------------------------------
elif page == "🎓 College Analytics":
    st.markdown("""
        <div class='main-header'>
            <h1>College Sourcing & Performance Analytics</h1>
            <p>Selection percentages, application yields, and recruitment insights by college tier</p>
        </div>
    """, unsafe_allow_html=True)
    
    if not filtered_df.empty:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            # Pie Chart of Applications by Tier
            tier_apps = filtered_df.groupby("college_tier").size().reset_index(name="Applications")
            fig_pie = px.pie(
                tier_apps, 
                values="Applications", 
                names="college_tier", 
                title="Applications Sourced by College Tier",
                color="college_tier",
                color_discrete_map={
                    "Tier 1": "#1e88e5",
                    "Tier 2": "#fb8c00",
                    "Tier 3": "#e53935"
                },
                hole=0.4,
                template="plotly_white"
            )
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with col2:
            # Selection percentages by college tier
            tier_selections = filtered_df.groupby("college_tier").apply(
                lambda x: (x["offer_status"] == "Accepted").sum() / len(x) * 100
            ).reset_index(name="Hiring Conversion Rate (%)")
            
            fig_bar_tier = px.bar(
                tier_selections,
                x="college_tier",
                y="Hiring Conversion Rate (%)",
                title="Hiring Rate by College Tier (%)",
                color="college_tier",
                color_discrete_map={
                    "Tier 1": "#43a047",
                    "Tier 2": "#fb8c00",
                    "Tier 3": "#e53935"
                },
                template="plotly_white"
            )
            st.plotly_chart(fig_bar_tier, use_container_width=True)
            
        st.markdown("---")
        
        # Details table per College
        st.subheader("🏫 Individual College Metrics")
        college_stats = filtered_df.groupby(["college", "college_tier"]).agg(
            Applications=("candidate_id", "count"),
            Hires=("offer_status", lambda x: (x == "Accepted").sum())
        ).reset_index()
        college_stats["Conversion %"] = (college_stats["Hires"] / college_stats["Applications"] * 100).round(1)
        
        # Calculate average composite score per college for Z axis
        college_scores = filtered_df.groupby("college")["final_score"].mean().reset_index(name="Avg Composite Score")
        college_stats = pd.merge(college_stats, college_scores, on="college")
        college_stats = college_stats.sort_values(by="Applications", ascending=False)
        
        # 3D bubble chart representing colleges
        fig_college_3d = px.scatter_3d(
            college_stats,
            x="Applications",
            y="Conversion %",
            z="Avg Composite Score",
            color="college_tier",
            size="Hires",
            hover_name="college",
            color_discrete_map={
                "Tier 1": "#1e88e5",
                "Tier 2": "#fb8c00",
                "Tier 3": "#e53935"
            },
            title="3D Sourcing Map: Sourced Volume vs. Selection % vs. Candidate Quality Score",
            labels={
                "Applications": "Applications Sourced",
                "Conversion %": "Selection Rate (%)",
                "Avg Composite Score": "Avg Candidate Quality Score"
            },
            template="plotly_white"
        )
        fig_college_3d.update_layout(
            margin=dict(l=0, r=0, b=0, t=40),
            scene=dict(
                xaxis=dict(backgroundcolor="rgba(0, 0, 0, 0.02)", gridcolor="white", showbackground=True, zerolinecolor="white"),
                yaxis=dict(backgroundcolor="rgba(0, 0, 0, 0.02)", gridcolor="white", showbackground=True, zerolinecolor="white"),
                zaxis=dict(backgroundcolor="rgba(0, 0, 0, 0.02)", gridcolor="white", showbackground=True, zerolinecolor="white"),
            )
        )
        st.plotly_chart(fig_college_3d, use_container_width=True)
        
        st.dataframe(college_stats, use_container_width=True, hide_index=True)
        
    else:
        st.warning("No data found for selected filter combination.")

# -------------------------------------------------------------
# PAGE 5: Recruiter & DAG Orchestrator
# -------------------------------------------------------------
elif page == "👥 Recruiter & DAG Orchestrator":
    st.markdown("""
        <div class='main-header'>
            <h1>Recruiter Performance & Automated reports</h1>
            <p>Track recruiter workload metrics and run simulated Airflow DAG data syncs</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.subheader("👥 Recruiter Metrics Summary")
    
    r_counts = filtered_df.groupby(["recruiter_id", "recruiter_name"]).size().reset_index(name="Handled")
    r_hires = filtered_df[filtered_df["offer_status"] == "Accepted"].groupby(["recruiter_id", "recruiter_name"]).size().reset_index(name="Hires")
    
    r_perf = pd.merge(r_counts, r_hires, on=["recruiter_id", "recruiter_name"], how="left").fillna(0)
    r_perf["Hires"] = r_perf["Hires"].astype(int)
    
    tth_df = filtered_df[filtered_df["offer_status"] == "Accepted"].copy()
    if not tth_df.empty:
        tth_df["time_to_hire"] = (pd.to_datetime(tth_df["offer_date"]) - tth_df["application_date"]).dt.days
        r_tth = tth_df.groupby(["recruiter_id", "recruiter_name"])["time_to_hire"].mean().reset_index(name="Avg Time-to-Hire")
        r_perf = pd.merge(r_perf, r_tth, on=["recruiter_id", "recruiter_name"], how="left").fillna(0)
    else:
        r_perf["Avg Time-to-Hire"] = 0.0
        
    r_perf = r_perf.sort_values(by="Hires", ascending=False)
    st.dataframe(r_perf, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # Simulated Airflow DAG Executor
    st.subheader("⚙️ Automated Airflow ETL DAG Scheduler")
    st.write("Orchestrate raw recruiting imports, execute cleaning workflows, compute database analytics tables, and signal Tableau dashboards.")
    
    dag_col1, dag_col2 = st.columns([1, 2])
    
    with dag_col1:
        st.markdown("### 🕸️ DAG Pipeline Workflow")
        
        trigger_btn = st.button("🚀 Trigger DAG Sync Now", type="primary")
        
        state_extract = st.empty()
        state_transform = st.empty()
        state_load = st.empty()
        state_refresh = st.empty()
        
        state_extract.info("🔵 Task: `extract_recruitment_data` (Idle)")
        state_transform.info("🔵 Task: `transform_recruitment_data` (Idle)")
        state_load.info("🔵 Task: `load_recruitment_data` (Idle)")
        state_refresh.info("🔵 Task: `refresh_tableau_dashboard` (Idle)")
        
    with dag_col2:
        st.markdown("### 📋 Orchestrator Execution Logs")
        log_window = st.empty()
        log_window.text_area("Logs:", "DAG ready. Click trigger button to run daily ETL synchronizations.", height=280)
        
    if trigger_btn:
        logs = []
        
        # Step 1: Extract
        state_extract.warning("🔄 Task: `extract_recruitment_data` (Running...)")
        logs.append("[2026-06-20 11:12:00] INFO - Starting DAG Run for recruitment_analytics_etl")
        logs.append("[2026-06-20 11:12:01] INFO - Executing task: extract_recruitment_data")
        logs.append("[2026-06-20 11:12:02] INFO - Extracting candidates.csv, interviews.csv, offers.csv from local storage...")
        logs.append(f"[2026-06-20 11:12:03] INFO - Extraction complete. Found {len(raw_c)} candidates, {len(raw_i)} interviews.")
        log_window.text_area("Logs:", "\n".join(logs), height=280)
        time.sleep(1.0)
        state_extract.success("✅ Task: `extract_recruitment_data` (Success)")
        
        # Step 2: Transform
        state_transform.warning("🔄 Task: `transform_recruitment_data` (Running...)")
        logs.append("[2026-06-20 11:12:05] INFO - Executing task: transform_recruitment_data")
        logs.append("[2026-06-20 11:12:06] INFO - Processing interview metrics, calculating composite scores, and grouping stages...")
        logs.append("[2026-06-20 11:12:07] INFO - Aggregating recruiter time-to-hire and offers acceptance rates...")
        log_window.text_area("Logs:", "\n".join(logs), height=280)
        time.sleep(1.0)
        state_transform.success("✅ Task: `transform_recruitment_data` (Success)")
        
        # Step 3: Load
        state_load.warning("🔄 Task: `load_recruitment_data` (Running...)")
        logs.append("[2026-06-20 11:12:09] INFO - Executing task: load_recruitment_data")
        logs.append("[2026-06-20 11:12:10] INFO - Upserting records into candidates, interviews, and offers relational database schemas...")
        logs.append("[2026-06-20 11:12:11] INFO - Processed data models synced. Exporting data/processed/ JSON caching files...")
        log_window.text_area("Logs:", "\n".join(logs), height=280)
        time.sleep(1.0)
        state_load.success("✅ Task: `load_recruitment_data` (Success)")
        
        # Step 4: Refresh
        state_refresh.warning("🔄 Task: `refresh_tableau_dashboard` (Running...)")
        logs.append("[2026-06-20 11:12:13] INFO - Executing task: refresh_tableau_dashboard")
        logs.append("[2026-06-20 11:12:14] INFO - Dispatching Tableau Developer API REST signals to rebuild dashboards...")
        logs.append("[2026-06-20 11:12:15] INFO - Tableau dashboard views refreshed successfully.")
        logs.append("[2026-06-20 11:12:16] INFO - DAG execution finished successfully. Run duration: 4 seconds.")
        log_window.text_area("Logs:", "\n".join(logs), height=280)
        time.sleep(0.5)
        state_refresh.success("✅ Task: `refresh_tableau_dashboard` (Success)")
        st.success("🎉 Database, Data Processors, and BI Dashboards synchronized successfully!")

# -------------------------------------------------------------
# PAGE 6: Candidate Ranker & AI Predictor
# -------------------------------------------------------------
elif page == "🎯 Candidate Ranker & AI Predictor":
    st.markdown("""
        <div class='main-header'>
            <h1>Candidate Ranking System & Selection Predictor</h1>
            <p>Customize candidate assessment weights and predict selection probabilities using Machine Learning</p>
        </div>
    """, unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["🎯 Custom Weight Candidate Ranker", "🔮 ML Hiring Predictor"])
    
    with tab1:
        st.subheader("🎯 Custom Assessment Weight Allocation")
        st.write("Adjust weights below to dynamically recalculate and rank candidates in the active pool.")
        
        col_w1, col_w2, col_w3 = st.columns(3)
        with col_w1:
            w_tech = st.slider("Technical Interview Weight", 0.0, 1.0, 0.5, step=0.05)
        with col_w2:
            w_comm = st.slider("HR / Communication Weight", 0.0, 1.0, 0.3, step=0.05)
        with col_w3:
            w_apt = st.slider("Screening / Aptitude Weight", 0.0, 1.0, 0.2, step=0.05)
            
        weight_sum = w_tech + w_comm + w_apt
        if abs(weight_sum - 1.0) > 0.01:
            st.warning(f"⚠️ Weights sum to {weight_sum:.2f}. We will normalize them automatically to equal 1.0.")
            n_tech = w_tech / weight_sum
            n_comm = w_comm / weight_sum
            n_apt = w_apt / weight_sum
        else:
            n_tech, n_comm, n_apt = w_tech, w_comm, w_apt
            
        ranked_df = filtered_df.copy()
        ranked_df["custom_score"] = (
            ranked_df["technical_score"] * n_tech +
            ranked_df["communication_score"] * n_comm +
            ranked_df["aptitude_score"] * n_apt
        ).round(1)
        
        ranked_display = ranked_df[[
            "candidate_id", "name", "role_applied", "college", 
            "experience_years", "aptitude_score", "technical_score", 
            "communication_score", "custom_score", "offer_status"
        ]].sort_values(by="custom_score", ascending=False)
        
        st.dataframe(ranked_display, use_container_width=True, hide_index=True)
        
    with tab2:
        st.subheader("🔮 ML Hiring Selector Predictor")
        st.write("Evaluate candidate success likelihood based on profile criteria using a Random Forest Classifier trained on historical applicant datasets.")
        
        # Train Classifier on dataset
        train_df = candidates_full.copy()
        
        tier_mapping = {"Tier 1": 3, "Tier 2": 2, "Tier 3": 1}
        train_df["college_tier_num"] = train_df["college_tier"].map(tier_mapping)
        
        features = ["experience_years", "college_tier_num", "aptitude_score", "technical_score", "communication_score"]
        X = train_df[features]
        y = (train_df["offer_status"] == "Accepted").astype(int)
        
        rf = RandomForestClassifier(n_estimators=100, random_state=42)
        rf.fit(X, y)
        
        pred_col1, pred_col2 = st.columns(2)
        
        with pred_col1:
            st.markdown("### Candidate Profile Inputs")
            input_role = st.selectbox("Role Applied For", sorted(candidates_full["role_applied"].unique()))
            input_exp = st.slider("Candidate Experience (Years)", 0, 15, 3)
            input_tier = st.selectbox("College Quality Tier", ["Tier 1", "Tier 2", "Tier 3"])
            
            st.markdown("---")
            st.markdown("### Interview Performance Evaluation")
            input_apt = st.slider("Screening (Aptitude) Score", 0, 100, 70)
            input_tech = st.slider("Technical Interview Score", 0, 100, 65)
            input_comm = st.slider("HR (Communication) Score", 0, 100, 75)
            
        with pred_col2:
            st.markdown("### Selection Prediction Result")
            
            input_tier_num = tier_mapping[input_tier]
            input_vector = pd.DataFrame([{
                "experience_years": input_exp,
                "college_tier_num": input_tier_num,
                "aptitude_score": input_apt,
                "technical_score": input_tech,
                "communication_score": input_comm
            }])
            
            prob = rf.predict_proba(input_vector)[0][1]
            
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=prob * 100,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Likelihood of Selection / Hire", 'font': {'size': 20}},
                gauge={
                    'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
                    'bar': {'color': "#1e88e5"},
                    'bgcolor': "white",
                    'borderwidth': 2,
                    'bordercolor': "gray",
                    'steps': [
                        {'range': [0, 40], 'color': 'rgba(229, 57, 53, 0.15)'},
                        {'range': [40, 70], 'color': 'rgba(251, 140, 0, 0.15)'},
                        {'range': [70, 100], 'color': 'rgba(67, 160, 71, 0.15)'}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 70
                    }
                }
            ))
            fig_gauge.update_layout(height=280, margin=dict(t=50, b=0, l=30, r=30))
            st.plotly_chart(fig_gauge, use_container_width=True)
            
            if prob >= 0.70:
                st.success(f"✨ **Strong Hire Candidate**: The candidate profile matches target parameters with a selection probability of **{prob*100:.1f}%**.")
            elif prob >= 0.40:
                st.warning(f"⚠️ **Borderline Candidate**: The candidate profile shows potential with a selection probability of **{prob*100:.1f}%**. Recommend secondary reviews.")
            else:
                st.error(f"❌ **Weak Match Candidate**: The selection likelihood is **{prob*100:.1f}%**. Recommend filtering out.")
