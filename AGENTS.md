# AGENTS.md — AI Collaboration & Architecture Guidelines

## Project Context
- **Project Name:** AI-Powered Automated Data Quality & Anomaly Auditor
- **Goal:** Build and deploy an end-to-end data auditing web application covering all 8 lifecycle stages (Understand, Explore, Plan, Build, Test, Explain, Deploy, Automate).
- **Target User:** Data Analysts and small teams working with raw CSV/Excel files.

## Architecture & File Responsibilities
- `app.py`: Handles Streamlit UI, file uploads (`.csv`, `.xlsx`), dashboard metrics, charts, and download buttons. Must remain free of heavy data-cleaning logic.
- `auditor.py`: Pure Python/Pandas module responsible for computing missing values, duplicate counts, data type anomalies, and IQR/Z-score outliers. Returns structured dictionaries and cleaned DataFrames.
- `ai_helper.py`: Handles OpenAI API calls. Takes the audit summary JSON from `auditor.py` and generates plain-English diagnostics plus Python and SQL remediation scripts.
- `sample_data.csv`: Synthetic dataset containing intentional anomalies (nulls, duplicates, type errors, outliers) for automated and manual testing.

## Coding & Safety Standards
1. **Modularity:** Keep UI (`app.py`), analytics (`auditor.py`), and LLM prompts (`ai_helper.py`) strictly separated.
2. **Error Handling:** Gracefully handle empty files, corrupt encodings, and missing OpenAI API keys without crashing the Streamlit UI.
3. **Data Privacy:** Never log or permanently store uploaded user datasets on disk; process all files in memory (`io.BytesIO` / Pandas DataFrames).
4. **Reproducibility:** All generated SQL and Python cleaning scripts must be valid, readable, and directly executable on the uploaded schema.