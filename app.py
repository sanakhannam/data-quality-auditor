import streamlit as st
import pandas as pd
import plotly.express as px
from auditor import run_data_audit
from ai_helper import generate_ai_insights

st.set_page_config(
    page_title="AI Data Quality & Anomaly Auditor",
    page_icon="🔍",
    layout="wide",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 1rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Header
st.title("🔍 AI-Powered Automated Data Quality & Anomaly Auditor")
st.markdown(
    "Upload a raw **CSV** or **Excel** dataset to automatically detect missing values, duplicates, "
    "schema mismatches, and statistical outliers—complete with visual diagnostics and AI-generated Python/SQL cleaning scripts."
)

# Sidebar Controls
with st.sidebar:
    st.header("1. Upload Dataset")
    uploaded_file = st.file_uploader("Choose a CSV or Excel file", type=["csv", "xlsx"])
    use_sample = st.checkbox("Use built-in sample messy dataset (`sample_data.csv`)", value=True)

    st.divider()
    st.header("2. AI Configuration (Optional)")
    api_key = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-...",
        help="Optional. If left blank, the built-in deterministic audit engine will generate explanations and scripts.",
    )
    st.caption("Your data is processed strictly in memory and never saved to disk.")

# Load Data
df = None
dataset_name = ""

if uploaded_file is not None:
    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        dataset_name = uploaded_file.name
    except Exception as e:
        st.error(f"Error reading uploaded file: {e}")
elif use_sample:
    try:
        df = pd.read_csv("sample_data.csv")
        dataset_name = "sample_data.csv"
    except FileNotFoundError:
        st.warning("`sample_data.csv` not found. Please upload a file from the sidebar.")

# Main Dashboard
if df is not None:
    st.info(f"Currently auditing: **{dataset_name}** ({df.shape[0]} rows × {df.shape[1]} columns)")

    with st.expander("Preview Raw Dataset (First 10 Rows)", expanded=False):
        st.dataframe(df.head(10), use_container_width=True)

    # Run Core Audit
    audit = run_data_audit(df)

    # Top KPI Metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Data Health Score", f"{audit['health_score']}%")
    col2.metric("Total Rows", f"{audit['rows']:,}")
    col3.metric("Missing Cells", f"{audit['total_missing']:,}")
    col4.metric("Duplicate Rows", f"{audit['duplicate_count']:,}")

    st.divider()

    # Interactive Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Quality & Anomaly Report",
        "📊 Visual Analytics",
        "🤖 AI Insights & Cleaning Scripts",
        "✅ Cleaned Dataset",
    ])

    # TAB 1: Quality Report
    with tab1:
        c1, c2 = st.columns(2)

        with c1:
            st.subheader("Missing Values by Column")
            if audit["missing_summary"]:
                miss_df = pd.DataFrame.from_dict(audit["missing_summary"], orient="index").reset_index()
                miss_df.columns = ["Column", "Missing Count", "Missing %"]
                st.dataframe(miss_df, use_container_width=True, hide_index=True)
            else:
                st.success("No missing values detected!")

            st.subheader("Data Type & Schema Issues")
            if audit["type_issues"]:
                for col, issue in audit["type_issues"].items():
                    st.warning(f"**{col}:** {issue}")
            else:
                st.success("All column data types look consistent!")

        with c2:
            st.subheader("Statistical Outliers & Negative Values (IQR)")
            if audit["anomalies"]:
                for col, details in audit["anomalies"].items():
                    with st.container(border=True):
                        st.markdown(f"**Column: `{col}`**")
                        if "outlier_count" in details:
                            st.write(f"- Outliers detected: **{details['outlier_count']}** (Expected range: `{details['expected_range']}`)")
                            st.write(f"- Sample outlier values: `{details['outlier_samples']}`")
                        if "negative_values_count" in details:
                            st.write(f"- Unexpected negative values: **{details['negative_values_count']}**")
            else:
                st.success("No statistical anomalies detected in numeric columns!")

        st.subheader("Duplicate Rows Detected")
        if audit["duplicate_count"] > 0:
            st.dataframe(audit["duplicate_rows"], use_container_width=True)
        else:
            st.success("Zero duplicate rows found!")

    # TAB 2: Visual Analytics
    with tab2:
        v1, v2 = st.columns(2)

        with v1:
            st.subheader("Missing Values Distribution")
            if audit["missing_summary"]:
                miss_chart_df = pd.DataFrame.from_dict(audit["missing_summary"], orient="index").reset_index()
                miss_chart_df.columns = ["Column", "Missing Count", "Missing %"]
                fig_miss = px.bar(
                    miss_chart_df,
                    x="Column",
                    y="Missing Count",
                    text="Missing %",
                    color="Missing Count",
                    color_continuous_scale="Reds",
                    title="Missing Values per Column",
                )
                st.plotly_chart(fig_miss, use_container_width=True)
            else:
                st.info("No missing values to plot.")

        with v2:
            st.subheader("Numeric Outlier Explorer (Box Plot)")
            if audit["numeric_cols"]:
                selected_num_col = st.selectbox("Select numeric column to inspect outliers:", audit["numeric_cols"])
                fig_box = px.box(
                    df,
                    y=selected_num_col,
                    points="all",
                    title=f"Distribution & Outliers for {selected_num_col}",
                )
                st.plotly_chart(fig_box, use_container_width=True)
            else:
                st.info("No numeric columns available for outlier plotting.")

    # TAB 3: AI Insights & Scripts
    with tab3:
        with st.spinner("Generating plain-English insights and remediation scripts..."):
            ai_output = generate_ai_insights(audit, df.columns.tolist(), api_key=api_key)

        st.caption(f"Engine: {ai_output['source']}")
        st.markdown(ai_output["explanation"])

        st.divider()
        s1, s2 = st.columns(2)

        with s1:
            st.subheader("🐍 Python (Pandas) Cleaning Script")
            st.code(ai_output["python_script"], language="python")
            st.download_button(
                label="Download Python Script (.py)",
                data=ai_output["python_script"],
                file_name="clean_data.py",
                mime="text/x-python",
            )

        with s2:
            st.subheader("🗄️ SQL Cleaning Script")
            st.code(ai_output["sql_script"], language="sql")
            st.download_button(
                label="Download SQL Script (.sql)",
                data=ai_output["sql_script"],
                file_name="clean_data.sql",
                mime="application/sql",
            )

    # TAB 4: Cleaned Data
    with tab4:
        st.subheader("Auto-Cleaned Dataset Preview")
        st.markdown("Duplicates have been removed and missing values have been imputed (median for numbers, mode for text).")
        cleaned_df = audit["cleaned_df"]
        st.dataframe(cleaned_df, use_container_width=True)

        csv_bytes = cleaned_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Cleaned Dataset (.csv)",
            data=csv_bytes,
            file_name=f"cleaned_{dataset_name.replace('.xlsx', '.csv')}",
            mime="text/csv",
            type="primary",
        )
else:
    st.info("👈 Upload a CSV/Excel file or check 'Use built-in sample messy dataset' in the sidebar to start.")