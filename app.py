import subprocess
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(page_title="Telecom Dashboard", layout="wide")

BASE_DIR = Path(__file__).resolve().parent
PALETTE = ["#7C3AED", "#06B6D4", "#F43F5E", "#F59E0B", "#22C55E"]


def apply_custom_css() -> None:
    st.markdown(
        """
        <style>
        :root {
            --bg-main: #070B14;
            --bg-surface: #0F172A;
            --bg-card: #111827;
            --bg-card-hover: #1A2436;
            --text-primary: #E6EAF2;
            --text-secondary: #9AA4B2;
            --line-soft: rgba(230,234,242,0.10);
            --shadow-strong: 0 16px 40px rgba(0,0,0,0.45);
        }
        .stApp {
            background-color: var(--bg-main);
            color: var(--text-primary);
        }
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2rem;
        }
        section[data-testid="stSidebar"] {
            background-color: #0C1322;
            border-right: 1px solid var(--line-soft);
        }
        .stButton>button {
            border-radius: 12px;
            border: 1px solid rgba(124, 58, 237, 0.45);
            background: linear-gradient(135deg, #7C3AED, #06B6D4);
            color: #F8FAFC;
            font-weight: 600;
            padding: 0.45rem 1rem;
            transition: all 0.2s ease-in-out;
            box-shadow: 0 8px 20px rgba(6, 182, 212, 0.20);
        }
        .stButton>button:hover {
            filter: brightness(1.06);
            border: 1px solid rgba(6, 182, 212, 0.8);
            transform: translateY(-1px);
        }
        div[data-testid="stDataFrame"] {
            border: 1px solid var(--line-soft);
            border-radius: 12px;
            overflow: hidden;
            background-color: var(--bg-card);
            box-shadow: var(--shadow-strong);
        }
        .main-title {
            font-size: 2.35rem;
            font-weight: 800;
            line-height: 1.2;
            color: #F8FAFC;
            margin: 0.25rem 0 0.45rem 0;
            letter-spacing: 0.2px;
            text-shadow: 0 2px 12px rgba(0, 0, 0, 0.55);
            padding: 0.45rem 0.65rem;
            background: rgba(17, 24, 39, 0.35);
            border-radius: 10px;
            display: inline-block;
        }
        .subtitle {
            color: var(--text-secondary);
            margin-bottom: 1rem;
            font-size: 1rem;
            text-shadow: 0 1px 8px rgba(0, 0, 0, 0.45);
        }
        .card {
            background-color: #1C1F26;
            padding: 20px;
            border-radius: 15px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.6);
            text-align: center;
            color: #EAEAEA;
        }
        .kpi-card {
            border-radius: 16px;
            padding: 1rem 0.95rem;
            text-align: center;
            color: var(--text-primary);
            box-shadow: var(--shadow-strong);
            border: 1px solid rgba(255, 255, 255, 0.05);
            margin-bottom: 0.4rem;
            background-color: var(--bg-card);
            transition: transform 0.18s ease, background-color 0.18s ease;
        }
        .kpi-card:hover {
            transform: translateY(-2px);
            background-color: var(--bg-card-hover);
        }
        .kpi-title {
            font-size: 0.92rem;
            opacity: 0.92;
            color: var(--text-secondary);
        }
        .kpi-value {
            font-size: 1.45rem;
            font-weight: 700;
            margin-top: 0.25rem;
            color: var(--text-primary);
        }
        .provider-badge {
            border-radius: 12px;
            padding: 0.8rem 1rem;
            text-align: center;
            font-weight: 600;
            margin-bottom: 0.7rem;
        }
        .good {
            background: rgba(16, 185, 129, 0.18);
            border: 1px solid rgba(16, 185, 129, 0.45);
            color: #bbf7d0;
        }
        .bad {
            background: rgba(239, 68, 68, 0.18);
            border: 1px solid rgba(239, 68, 68, 0.45);
            color: #fecaca;
        }
        hr {
            border: none;
            height: 1px;
            background: var(--line-soft);
            margin: 1rem 0 1.2rem;
        }
        h1, h2, h3 {
            color: var(--text-primary);
        }
        p, label, .stCaption {
            color: var(--text-secondary);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def resolve_path(*candidates: str) -> Path | None:
    for candidate in candidates:
        p = BASE_DIR / candidate
        if p.exists():
            return p
    return None


def safe_run_script(script_name: str) -> bool:
    script_path = BASE_DIR / script_name
    if not script_path.exists():
        st.error(f"`{script_name}` not found in project root.")
        return False
    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=str(BASE_DIR),
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        st.success(f"{script_name} executed successfully.")
        if result.stdout.strip():
            with st.expander("Execution log"):
                st.code(result.stdout)
        return True

    st.error(f"{script_name} failed with exit code {result.returncode}.")
    error_log = "\n".join(part for part in [result.stdout.strip(), result.stderr.strip()] if part)
    if error_log:
        with st.expander("Failure details"):
            st.code(error_log)
    return False


def display_images_from_folder(folder_path: Path) -> None:
    if not folder_path.exists():
        st.info("No plots folder found yet. Run the script first.")
        return

    image_files = sorted([p for p in folder_path.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}])
    if not image_files:
        st.info("No images found in plots folder.")
        return

    for image_path in image_files:
        st.image(str(image_path), caption=image_path.name, width="stretch")


def style_figure(fig):
    fig.update_layout(
        template="plotly_dark",
        font=dict(size=14),
        font_color="#E6EAF2",
        plot_bgcolor="#0F172A",
        paper_bgcolor="#070B14",
        margin=dict(l=20, r=20, t=60, b=20),
        showlegend=False,
        colorway=PALETTE,
    )
    fig.update_xaxes(showgrid=False, color="#9AA4B2")
    fig.update_yaxes(showgrid=True, gridcolor="rgba(154,164,178,0.16)", color="#9AA4B2")
    return fig


def render_kpi_card(title: str, value: str, icon: str, bg_color: str) -> None:
    st.markdown(
        f"""
        <div class="kpi-card" style="border-left:4px solid {bg_color};">
            <div class="kpi-title">{icon} {title}</div>
            <div class="kpi-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def get_dashboard_df() -> pd.DataFrame | None:
    data_path = resolve_path("data/final_provider_month_dataset.csv", "final_provider_month_dataset.csv")
    if data_path is None:
        return None
    return pd.read_csv(data_path)


def get_cleaned_df() -> pd.DataFrame | None:
    cleaned_candidates = [
        "data/final_review_dataset_cleaned.csv",
        "data/clean_reviews.csv",
        "data/final_review_dataset.csv",
        "final_review_dataset_cleaned.csv",
        "clean_reviews.csv",
        "final_review_dataset.csv",
    ]
    cleaned_path = resolve_path(*cleaned_candidates)
    if cleaned_path is None:
        return None
    return pd.read_csv(cleaned_path)


def get_forecast_insights(provider_name: str) -> dict | None:
    forecast_path = BASE_DIR / f"{provider_name.lower()}_future_forecast.csv"
    if not forecast_path.exists():
        return None

    forecast_df = pd.read_csv(forecast_path)
    if forecast_df.empty or "yhat" not in forecast_df.columns:
        return None

    forecast_df["ds"] = pd.to_datetime(forecast_df["ds"], errors="coerce")
    forecast_df = forecast_df.dropna(subset=["ds", "yhat"]).sort_values("ds")
    if forecast_df.empty:
        return None

    tail = forecast_df.tail(7) if len(forecast_df) >= 7 else forecast_df.copy()
    start_val = float(tail["yhat"].iloc[0])
    end_val = float(tail["yhat"].iloc[-1])
    avg_pred = float(tail["yhat"].mean())
    change = end_val - start_val
    threshold = max(abs(start_val) * 0.08, 0.05)

    if change > threshold:
        trend = "Increasing"
        message = "Churn is rising in the latest forecast window."
        level = "error"
    elif change < -threshold:
        trend = "Decreasing"
        message = "Churn is improving with a downward forecast trend."
        level = "success"
    else:
        trend = "Stable"
        message = "Churn is relatively stable over the recent forecast period."
        level = "warning"

    peak_row = tail.loc[tail["yhat"].idxmax()]
    peak_period = peak_row["ds"].strftime("%Y-%m-%d")

    return {
        "trend": trend,
        "message": message,
        "level": level,
        "avg_predicted_churn": avg_pred,
        "peak_period": peak_period,
    }


apply_custom_css()

st.markdown('<div class="main-title">📊 Telecom Churn Analysis Dashboard</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Interactive end-to-end UI for cleaning, EDA, modeling, forecasting, and business insights.</div>',
    unsafe_allow_html=True,
)
st.markdown("---")

section = st.sidebar.radio(
    "Navigation",
    ["Data Cleaning", "EDA", "Model", "Forecasting", "Business Dashboard"],
)

if section == "Data Cleaning":
    st.header("🧹 Data Cleaning")
    if not (BASE_DIR / "data_cleaning.py").exists():
        st.warning("`data_cleaning.py` is missing. Add it to run this step.")

    if st.button("Run Data Cleaning"):
        safe_run_script("data_cleaning.py")

    st.markdown("---")
    st.subheader("Cleaned Dataset Preview")
    cleaned_df = get_cleaned_df()
    if cleaned_df is None:
        st.info("No cleaned dataset found yet.")
    else:
        st.dataframe(cleaned_df.head(10), width="stretch")

elif section == "EDA":
    st.header("📈 Exploratory Data Analysis")
    if st.button("Run EDA"):
        safe_run_script("eda.py")

    st.markdown("---")
    st.subheader("🖼️ EDA Plots")
    display_images_from_folder(BASE_DIR / "plots")

elif section == "Model":
    st.header("🤖 Machine Learning Models")
    if st.button("Run Models"):
        safe_run_script("model.py")

    st.markdown("---")
    scores_path = resolve_path("outputs/model_scores.csv", "model_scores.csv")
    if scores_path is not None:
        st.subheader("📊 Model Scores")
        scores_df = pd.read_csv(scores_path)
        st.dataframe(scores_df, width="stretch")
    else:
        st.info("`model_scores.csv` not found yet.")

    st.markdown("---")
    st.subheader("🧠 Model Visualizations")
    model_img_1 = BASE_DIR / "plots" / "model_accuracy_comparison.png"
    model_img_2 = BASE_DIR / "plots" / "confusion_matrix.png"
    col1, col2 = st.columns(2)
    with col1:
        if model_img_1.exists():
            st.image(str(model_img_1), caption="Model Accuracy Comparison", width="stretch")
        else:
            st.info("`plots/model_accuracy_comparison.png` not found.")
    with col2:
        if model_img_2.exists():
            st.image(str(model_img_2), caption="Confusion Matrix", width="stretch")
        else:
            st.info("`plots/confusion_matrix.png` not found.")

elif section == "Forecasting":
    st.header("📈 Provider Forecasting")
    provider = st.selectbox("Select Provider", ["Airtel", "Jio", "Vi"])

    if st.button("Run Forecast"):
        with st.spinner("Running forecasting..."):
            try:
                from project import run_forecasting
            except ModuleNotFoundError as exc:
                st.error(f"Missing dependency: {exc.name}. Install forecasting dependencies and retry.")
                st.stop()

            metrics = run_forecasting(provider)
            st.session_state["forecast_metrics"] = metrics

        st.success(f"Forecast completed for {provider}.")

    if "forecast_metrics" in st.session_state:
        st.subheader("Forecast Metrics")
        st.json(st.session_state["forecast_metrics"])

    st.markdown("---")
    st.subheader("🖼️ Forecast Visuals")
    provider_slug = provider.lower()
    trend_img = BASE_DIR / f"{provider_slug}_trend.png"
    prophet_img = BASE_DIR / f"{provider_slug}_prophet_forecast.png"
    avf_img = BASE_DIR / f"{provider_slug}_actual_vs_forecast.png"
    c1, c2, c3 = st.columns(3)
    with c1:
        if trend_img.exists():
            st.image(str(trend_img), caption="Trend Plot", width="stretch")
        else:
            st.info("Trend plot not found yet.")
    with c2:
        if prophet_img.exists():
            st.image(str(prophet_img), caption="Prophet Forecast", width="stretch")
        else:
            st.info("Prophet forecast plot not found yet.")
    with c3:
        if avf_img.exists():
            st.image(str(avf_img), caption="Actual vs Forecast", width="stretch")
        else:
            st.info("Actual vs forecast plot not found yet.")

    st.markdown("---")
    st.subheader("📈 Forecast Insights")
    insights = get_forecast_insights(provider)
    if insights is None:
        st.info("Run forecast first to generate insight-ready files.")
    else:
        if insights["level"] == "success":
            st.success(insights["message"])
        elif insights["level"] == "warning":
            st.warning(insights["message"])
        else:
            st.error(insights["message"])

        i1, i2, i3 = st.columns(3)
        i1.metric("Trend Direction", insights["trend"])
        i2.metric("Avg Predicted Churn", f'{insights["avg_predicted_churn"]:.2f}')
        i3.metric("Peak Churn Period", insights["peak_period"])

elif section == "Business Dashboard":
    st.header("📊 Business Dashboard")
    df = get_dashboard_df()
    if df is None:
        st.error("`final_provider_month_dataset.csv` not found.")
        st.stop()

    st.sidebar.subheader("Dashboard Filters")
    provider_values = sorted(df["provider"].dropna().unique().tolist())
    selected_providers = st.sidebar.multiselect("Select Providers", provider_values, default=provider_values)
    filtered_df = df[df["provider"].isin(selected_providers)].copy() if selected_providers else df.copy()

    if filtered_df.empty:
        st.warning("No records for selected provider filters.")
        st.stop()

    st.subheader("⚡ KPI Overview")
    total_reviews = int(filtered_df["total_reviews"].sum()) if "total_reviews" in filtered_df else 0
    avg_rating = float(filtered_df["avg_rating"].mean()) if "avg_rating" in filtered_df else 0.0
    avg_sentiment = float(filtered_df["avg_sentiment"].mean()) if "avg_sentiment" in filtered_df else 0.0
    strong_churn_pct = float(filtered_df["strong_churn_ratio"].mean() * 100) if "strong_churn_ratio" in filtered_df else 0.0
    complaint_rate = float(filtered_df["complaint_rate_per_100k"].mean()) if "complaint_rate_per_100k" in filtered_df else 0.0

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        render_kpi_card("Total Reviews", f"{total_reviews:,}", "📊", "#06B6D4")
    with k2:
        render_kpi_card("Avg Rating", f"{avg_rating:.2f}", "⭐", "#22C55E")
    with k3:
        render_kpi_card("Avg Sentiment", f"{avg_sentiment:.3f}", "🙂", "#7C3AED")
    with k4:
        render_kpi_card("Strong Churn %", f"{strong_churn_pct:.2f}%", "📉", "#F43F5E")
    with k5:
        render_kpi_card("Complaint Rate/100k", f"{complaint_rate:.2f}", "⚠️", "#F59E0B")

    st.markdown("---")
    st.subheader("🏆 Best vs Worst Provider")
    if {"provider", "avg_rating", "strong_churn_ratio"}.issubset(filtered_df.columns):
        rank_df = filtered_df.copy()
        rank_df["composite_score"] = rank_df["avg_rating"] - (rank_df["strong_churn_ratio"] * 5.0)
        best_provider = rank_df.loc[rank_df["composite_score"].idxmax(), "provider"]
        worst_provider = rank_df.loc[rank_df["composite_score"].idxmin(), "provider"]
        b1, b2 = st.columns(2)
        with b1:
            st.markdown(
                f'<div class="provider-badge good">✅ Best Performing Provider: {best_provider}</div>',
                unsafe_allow_html=True,
            )
        with b2:
            st.markdown(
                f'<div class="provider-badge bad">⚠️ Needs Attention: {worst_provider}</div>',
                unsafe_allow_html=True,
            )

    st.markdown("---")
    st.subheader("📌 Provider Comparison")
    c1, c2 = st.columns(2)
    with c1:
        if {"provider", "avg_rating"}.issubset(filtered_df.columns):
            fig_rating = px.bar(filtered_df, x="provider", y="avg_rating", color="provider", color_discrete_sequence=PALETTE, title="Avg Rating by Provider")
            st.plotly_chart(style_figure(fig_rating), width="stretch")
        if {"provider", "strong_churn_ratio"}.issubset(filtered_df.columns):
            fig_churn = px.bar(filtered_df, x="provider", y="strong_churn_ratio", color="provider", color_discrete_sequence=PALETTE, title="Strong Churn Ratio")
            st.plotly_chart(style_figure(fig_churn), width="stretch")
    with c2:
        if {"provider", "avg_sentiment"}.issubset(filtered_df.columns):
            fig_sent = px.bar(filtered_df, x="provider", y="avg_sentiment", color="provider", color_discrete_sequence=PALETTE, title="Avg Sentiment by Provider")
            st.plotly_chart(style_figure(fig_sent), width="stretch")
        if {"provider", "complaint_rate_per_100k"}.issubset(filtered_df.columns):
            fig_complaint = px.bar(filtered_df, x="provider", y="complaint_rate_per_100k", color="provider", color_discrete_sequence=PALETTE, title="Complaint Rate per 100k")
            st.plotly_chart(style_figure(fig_complaint), width="stretch")

    st.caption("Insight: Jio currently shows stronger sentiment and lower churn pressure in this snapshot.")

    st.markdown("---")
    st.subheader("⚠️ Issue Analysis")
    issue_cols = ["network_issue_ratio", "billing_issue_ratio", "support_issue_ratio", "app_issue_ratio"]
    available_issue_cols = [c for c in issue_cols if c in filtered_df.columns]
    if {"provider"}.issubset(filtered_df.columns) and available_issue_cols:
        issue_long = filtered_df.melt(
            id_vars=["provider"],
            value_vars=available_issue_cols,
            var_name="Issue Type",
            value_name="Ratio",
        )
        fig_issues = px.bar(
            issue_long,
            x="provider",
            y="Ratio",
            color="Issue Type",
            barmode="group",
            color_discrete_sequence=PALETTE,
            title="Issue Ratios by Provider",
        )
        fig_issues.update_layout(showlegend=True)
        st.plotly_chart(style_figure(fig_issues), width="stretch")
    else:
        st.info("Issue columns not available in dataset.")

    st.markdown("---")
    st.subheader("📄 Summary Table")
    st.dataframe(filtered_df.copy(), width="stretch")

    st.markdown("---")
    st.subheader("🧠 Dynamic Insights")
    insights_col1, insights_col2, insights_col3 = st.columns(3)
    if {"provider", "strong_churn_ratio"}.issubset(filtered_df.columns):
        top_churn = filtered_df.loc[filtered_df["strong_churn_ratio"].idxmax(), "provider"]
        insights_col1.error(f"Highest Churn Provider: **{top_churn}**")
    if {"provider", "avg_rating"}.issubset(filtered_df.columns):
        low_rating = filtered_df.loc[filtered_df["avg_rating"].idxmin(), "provider"]
        insights_col2.warning(f"Lowest Rated Provider: **{low_rating}**")
    if {"provider", "complaint_rate_per_100k"}.issubset(filtered_df.columns):
        high_complaint = filtered_df.loc[filtered_df["complaint_rate_per_100k"].idxmax(), "provider"]
        insights_col3.info(f"Highest Complaint Rate: **{high_complaint}**")

    st.markdown("---")
    st.subheader("🔍 Churn Risk Classification")
    churn_threshold = st.slider("Churn Risk Threshold (%)", 1, 100, 10)
    if {"provider", "strong_churn_ratio"}.issubset(filtered_df.columns):
        risk_df = filtered_df[["provider", "strong_churn_ratio"]].copy()
        risk_df["strong_churn_pct"] = risk_df["strong_churn_ratio"] * 100
        high_cutoff = churn_threshold
        medium_cutoff = churn_threshold / 2

        def classify_risk(churn_pct: float) -> str:
            if churn_pct >= high_cutoff:
                return "High"
            if churn_pct >= medium_cutoff:
                return "Medium"
            return "Low"

        risk_df["risk_level"] = risk_df["strong_churn_pct"].apply(classify_risk)
        st.dataframe(risk_df, width="stretch")
