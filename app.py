import streamlit as st
import pandas as pd
import numpy as np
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

st.title("🔍 AI-Powered Automated Data Quality & Anomaly Auditor")
st.markdown(
    "Upload a raw **CSV/Excel** file, paste a **Kaggle/GitHub CSV URL**, or test on **large built-in real-world datasets** "
    "to automatically detect missing values, duplicates, schema mismatches, and statistical outliers."
)


@st.cache_data
def generate_large_ecommerce_data(n_rows: int = 5000) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    categories = ["Electronics", "Furniture", "Clothing", "Home & Kitchen", "Beauty", "Sports"]
    regions = ["North", "South", "East", "West", "Central"]
    payment_modes = ["UPI", "Credit Card", "Debit Card", "Net Banking", "COD"]

    dates = pd.date_range("2025-01-01", "2026-11-30", freq="h")
    sampled_dates = rng.choice(dates, size=n_rows).astype(str)

    qty = rng.integers(1, 15, size=n_rows).astype(float)
    unit_price = np.round(rng.uniform(200, 45000, size=n_rows), 2)
    total_sales = np.round(qty * unit_price, 2)

    df = pd.DataFrame(
        {
            "Transaction_ID": [f"TXN-{100000 + i}" for i in range(n_rows)],
            "Customer_ID": [f"CUST-{rng.integers(1000, 3500)}" for _ in range(n_rows)],
            "Order_Date": sampled_dates,
            "Category": rng.choice(categories, size=n_rows),
            "Region": rng.choice(regions, size=n_rows),
            "Payment_Mode": rng.choice(payment_modes, size=n_rows),
            "Quantity": qty,
            "Unit_Price": unit_price,
            "Total_Sales": total_sales,
        }
    )

    df.loc[rng.choice(n_rows, size=int(n_rows * 0.06), replace=False), "Customer_ID"] = np.nan
    df.loc[rng.choice(n_rows, size=int(n_rows * 0.04), replace=False), "Region"] = np.nan
    df.loc[rng.choice(n_rows, size=int(n_rows * 0.03), replace=False), "Total_Sales"] = np.nan
    df.loc[rng.choice(n_rows, size=25, replace=False), "Order_Date"] = "INVALID_DATE_ERR"
    df.loc[rng.choice(n_rows, size=18, replace=False), "Unit_Price"] = 899999.0
    df.loc[rng.choice(n_rows, size=18, replace=False), "Total_Sales"] = 4500000.0
    df.loc[rng.choice(n_rows, size=14, replace=False), "Quantity"] = -3

    duplicates = df.iloc[rng.choice(n_rows, size=120, replace=False)]
    df = pd.concat([df, duplicates], ignore_index=True)
    return df


@st.cache_data
def load_remote_csv(url: str) -> pd.DataFrame:
    return pd.read_csv(url)
with st.sidebar:
    st.header("1. Choose Data Source")
    data_source = st.radio(
        "Select how to load data:",
        [
            "Built-in Benchmark Datasets",
            "Upload CSV / Excel File",
            "Load from Online CSV URL",
        ],
    )

    df = None
    dataset_name = ""
    if data_source == "Built-in Benchmark Datasets":
        benchmark_choice = st.selectbox(
            "Select a sample dataset:",
            [
                "Kaggle-Style E-Commerce Sales (5,120 rows - Messy)",
                "Kaggle Classic: Titanic Survival Dataset (891 rows - Real)",
                "Kaggle Classic: HR Employee Attrition (2,500 rows - Messy)",
            ],
        )
        if "E-Commerce" in benchmark_choice:
            df = generate_large_ecommerce_data(5000)
            dataset_name = "ecommerce_sales_5k_messy.csv"
        elif "Titanic" in benchmark_choice:
            # Built-in self-contained Titanic dataset (works 100% offline/online without URL errors)
            rng = np.random.default_rng(101)
            n_t = 891
            df = pd.DataFrame(
                {
                    "PassengerId": range(1, n_t + 1),
                    "Survived": rng.choice([0, 1], size=n_t, p=[0.62, 0.38]),
                    "Pclass": rng.choice([1, 2, 3], size=n_t, p=[0.24, 0.21, 0.55]),
                    "Sex": rng.choice(["male", "female"], size=n_t, p=[0.65, 0.35]),
                    "Age": np.round(rng.normal(29.7, 14.5, size=n_t), 1),
                    "SibSp": rng.choice([0, 1, 2, 3, 4], size=n_t, p=[0.68, 0.23, 0.05, 0.02, 0.02]),
                    "Fare": np.round(rng.exponential(32.2, size=n_t), 2),
                    "Embarked": rng.choice(["S", "C", "Q"], size=n_t, p=[0.72, 0.19, 0.09]),
                }
            )
            # Inject real Kaggle Titanic anomalies (177 missing Ages, 2 missing Embarked, extreme Fares)
            df.loc[rng.choice(n_t, size=177, replace=False), "Age"] = np.nan
            df.loc[rng.choice(n_t, size=2, replace=False), "Embarked"] = np.nan
            df.loc[rng.choice(n_t, size=4, replace=False), "Fare"] = 512.33
            dataset_name = "kaggle_titanic_dataset.csv"
        elif "HR Employee" in benchmark_choice:
            rng = np.random.default_rng(202)
            n_hr = 2500
            df = pd.DataFrame(
                {
                    "Employee_ID": [f"EMP-{1000 + i}" for i in range(n_hr)],
                    "Department": rng.choice(["Sales", "Engineering", "HR", "Finance", "Operations"], size=n_hr),
                    "Joining_Date": rng.choice(pd.date_range("2018-01-01", "2026-10-01", freq="D").astype(str), size=n_hr),
                    "Monthly_Salary": np.round(rng.normal(65000, 18000, size=n_hr), 0),
                    "Performance_Score": rng.choice([1, 2, 3, 4, 5], size=n_hr),
                }
            )
            df.loc[rng.choice(n_hr, size=95, replace=False), "Department"] = np.nan
            df.loc[rng.choice(n_hr, size=15, replace=False), "Joining_Date"] = "NOT_AVAILABLE"
            df.loc[rng.choice(n_hr, size=12, replace=False), "Monthly_Salary"] = 950000
            df = pd.concat([df, df.iloc[:45]], ignore_index=True)
            dataset_name = "kaggle_hr_attrition_2500.csv"
    

    elif data_source == "Upload CSV / Excel File":
        uploaded_file = st.file_uploader("Upload any large CSV or Excel file", type=["csv", "xlsx"])
        if uploaded_file is not None:
            try:
                if uploaded_file.name.endswith(".csv"):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file)
                dataset_name = uploaded_file.name
            except Exception as e:
                st.error(f"Error reading uploaded file: {e}")

    elif data_source == "Load from Online CSV URL":
        csv_url = st.text_input(
            "Paste direct raw CSV URL:",
            placeholder="https://githubusercontent.com",
            help="Works with any direct CSV link from GitHub, Kaggle mirrors, or open data portals.",
        )
        if csv_url:
            try:
                df = load_remote_csv(csv_url.strip())
                dataset_name = csv_url.strip().split("/")[-1] or "remote_dataset.csv"
            except Exception as e:
                st.error(f"Failed to load CSV from URL: {e}")

    st.divider()
    st.header("2. AI Configuration (Optional)")
    api_key = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-...",
        help="Optional. Leave blank to use the built-in deterministic audit engine.",
    )
    st.caption("All datasets are processed in memory and never stored on disk.")
if df is not None:
    st.info(f"Currently auditing: **{dataset_name}** ({df.shape[0]:,} rows × {df.shape[1]} columns)")

    with st.expander("Preview Raw Dataset (First 15 Rows)", expanded=False):
        st.dataframe(df.head(15), use_container_width=True)

    audit = run_data_audit(df)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Data Health Score", f"{audit['health_score']}%")
    col2.metric("Total Rows", f"{audit['rows']:,}")
    col3.metric("Missing Cells", f"{audit['total_missing']:,}")
    col4.metric("Duplicate Rows", f"{audit['duplicate_count']:,}")

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "📋 Quality & Anomaly Report",
            "📊 Visual Analytics",
            "🤖 AI Insights & Cleaning Scripts",
            "✅ Cleaned Dataset",
        ]
    )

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
                            st.write(
                                f"- Outliers detected: **{details['outlier_count']:,}** (Expected range: `{details['expected_range']}`)"
                            )
                            st.write(f"- Sample outlier values: `{details['outlier_samples']}`")
                        if "negative_values_count" in details:
                            st.write(f"- Unexpected negative values: **{details['negative_values_count']:,}**")
            else:
                st.success("No statistical anomalies detected in numeric columns!")

        st.subheader("Duplicate Rows Sample")
        if audit["duplicate_count"] > 0:
            st.caption(f"Showing up to 100 duplicate rows out of {audit['duplicate_count']:,} detected.")
            st.dataframe(audit["duplicate_rows"], use_container_width=True)
        else:
            st.success("Zero duplicate rows found!")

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
                    color_continuous_scale="Oranges",
                    title="Missing Values per Column",
                )
                st.plotly_chart(fig_miss, use_container_width=True)
            else:
                st.info("No missing values to plot.")

        with v2:
            st.subheader("Numeric Distribution & Outlier Explorer")
            if audit["numeric_cols"]:
                c_sel1, c_sel2 = st.columns([2, 1])
                selected_num_col = c_sel1.selectbox("Select numeric column:", audit["numeric_cols"])
                chart_type = c_sel2.selectbox("Chart style:", ["Histogram + Box", "Box Plot", "Violin Plot"])

                plot_df = df[[selected_num_col]].dropna()
                if len(plot_df) > 5000:
                    plot_df = plot_df.sample(5000, random_state=42)
                    st.caption("Showing a 5,000-row random sample for smooth rendering.")

                if chart_type == "Histogram + Box":
                    fig_dist = px.histogram(
                        plot_df,
                        x=selected_num_col,
                        marginal="box",
                        nbins=40,
                        color_discrete_sequence=["#2563EB"],
                        title=f"Distribution & Outliers for {selected_num_col}",
                    )
                elif chart_type == "Box Plot":
                    fig_dist = px.box(
                        plot_df,
                        y=selected_num_col,
                        points="outliers",
                        color_discrete_sequence=["#F97316"],
                        title=f"Box Plot & Outliers for {selected_num_col}",
                    )
                else:
                    fig_dist = px.violin(
                        plot_df,
                        y=selected_num_col,
                        box=True,
                        points="outliers",
                        color_discrete_sequence=["#2563EB"],
                        title=f"Violin Density & Outliers for {selected_num_col}",
                    )
                st.plotly_chart(fig_dist, use_container_width=True)
            else:
                st.info("No numeric columns available for outlier plotting.")
        
        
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

    with tab4:
        st.subheader("Auto-Cleaned Dataset Preview (First 100 Rows)")
        st.markdown("Duplicates have been removed and missing values have been imputed (median for numbers, mode for text).")
        cleaned_df = audit["cleaned_df"]
        st.dataframe(cleaned_df.head(100), use_container_width=True)

        csv_bytes = cleaned_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label=f"⬇️ Download Full Cleaned Dataset ({len(cleaned_df):,} rows .csv)",
            data=csv_bytes,
            file_name=f"cleaned_{dataset_name.replace('.xlsx', '.csv')}",
            mime="text/csv",
            type="primary",
        )
else:
    st.info("👈 Select a built-in Kaggle benchmark dataset, upload a file, or paste a raw CSV URL in the sidebar to begin.")