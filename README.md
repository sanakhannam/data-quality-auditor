# AI-Powered Automated Data Quality & Anomaly Auditor

An interactive web application built with Python, Streamlit, and OpenAI API that automatically audits messy CSV/Excel datasets, visualizes anomalies, and generates plain-English explanations along with downloadable cleaning scripts.

## Problem Statement
Data Analysts spend up to 60% of their time manually inspecting and cleaning raw datasets for missing values, duplicates, incorrect data types, and statistical outliers. This tool automates the initial data quality audit and provides ready-to-use cleaning code.

## Key Features
- **Automated Quality Checks:** Detects missing values, duplicate rows, schema/data type mismatches, and statistical anomalies (Z-score / IQR).
- **Visual Analytics:** Generates interactive charts (using Matplotlib/Plotly) to highlight data distributions and outliers.
- **AI-Powered Insights:** Explains detected data issues in plain English.
- **Auto-Fix Downloads:** Provides a cleaned dataset (`.csv`) along with reproducible **Python (Pandas)** and **SQL** cleaning scripts.

## Tech Stack
- **Frontend/UI:** Streamlit
- **Data Processing:** Python, Pandas, NumPy, OpenPyXL
- **Visualization:** Matplotlib, Plotly
- **AI Integration:** OpenAI API (Codex / GPT)

## Project Structure
```text
data-quality-auditor/
├── app.py              # Main Streamlit web interface
├── auditor.py          # Core data quality & anomaly detection logic
├── ai_helper.py        # OpenAI API integration for explanations & scripts
├── requirements.txt    # Python dependencies
├── sample_data.csv     # Sample messy dataset for testing
├── AGENTS.md           # AI agent workflow & lifecycle instructions
└── README.md           # Project documentation
```

## How to Run Locally
1. Clone this repository:
   ```bash
   git clone <your-repo-url>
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