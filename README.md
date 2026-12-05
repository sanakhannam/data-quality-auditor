# 🔍 AI-Powered Automated Data Quality & Anomaly Auditor

🚀 **Live App:** [https://streamlit.app](https://streamlit.app)

An interactive web application built with **Python, Streamlit, Plotly, and OpenAI API** that automatically audits messy CSV/Excel datasets, visualizes anomalies, and generates plain-English explanations along with downloadable Python and SQL cleaning scripts.

---

## 📸 Application Preview

### 1. Automated Quality & Anomaly Audit Dashboard
![Dashboard Overview](screenshots/dashboard_overview.png)

### 2. Interactive Visual Analytics & Outlier Detection
![Visual Analytics](screenshots/visual_analytics.png)

---

## 🎯 Problem Statement
Data Analysts spend up to 60% of their time manually inspecting and cleaning raw datasets for missing values, duplicates, incorrect data types, and statistical outliers. This tool automates the initial data quality audit and provides ready-to-use remediation code in seconds.

## ✨ Key Features
- **Automated Quality Checks:** Detects missing values, duplicate rows, schema/date mismatches, and statistical anomalies (IQR outliers & unexpected negative values).
- **Data Health Scoring:** Calculates an instant `0–100%` Data Health Score based on completeness, uniqueness, and validity.
- **Interactive Visual Analytics:** Generates dynamic Plotly bar charts and box plots to inspect missing distributions and numeric outliers.
- **AI-Powered Insights & Auto-Fix Scripts:** Explains detected data issues in plain English and generates downloadable **Python (Pandas)** and **SQL** cleaning scripts (with built-in deterministic fallback when no API key is supplied).
- **1-Click Cleaned Dataset Export:** Produces a deduplicated, imputed `.csv` file ready for downstream BI dashboards.

## 🛠️ Tech Stack
- **Frontend / UI:** Streamlit
- **Data Processing:** Python, Pandas, NumPy, OpenPyXL
- **Visualization:** Plotly Express
- **AI Integration:** OpenAI API (`gpt-4o-mini`) + Built-in Rule-Based Audit Engine

## 📂 Project Structure
```text
data-quality-auditor/
├── app.py                  # Main Streamlit web interface & interactive tabs
├── auditor.py              # Core data quality, IQR anomaly detection & auto-cleaning logic
├── ai_helper.py            # OpenAI API integration & deterministic fallback script generator
├── requirements.txt        # Python dependencies for local & cloud deployment
├── sample_data.csv         # Synthetic messy dataset for instant testing
├── screenshots/            # Application UI previews
├── AGENTS.md               # AI agent workflow & architecture guidelines
└── README.md               # Project documentation
```

## 💻 How to Run Locally
1. Clone this repository:
   ```bash
   git clone https://github.com/sanakhannam/data-quality-auditor.git
   cd data-quality-auditor
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```