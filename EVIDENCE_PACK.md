# Codex & AI Build Challenge — Evidence Pack

- **Project Name:** AI-Powered Automated Data Quality & Anomaly Auditor
- **Builder:** Sana Khannam
- **Live Deployed App:** [https://streamlit.app](https://streamlit.app)
- **GitHub Repository:** [https://github.com](https://github.com)

---

## 1. End-to-End 8-Stage Lifecycle Execution

| Stage | Activity Completed | Proof / Artifact in Repo |
| :--- | :--- | :--- |
| **1. Understand** | Defined problem statement (automating manual data cleaning for Data Analysts) and user persona. | `README.md` |
| **2. Explore** | Designed modular 3-layer architecture separating UI, statistical auditing, and LLM generation. | `AGENTS.md` |
| **3. Plan** | Established coding standards, in-memory privacy rules, and synthetic test cases. | `AGENTS.md`, `sample_data.csv` |
| **4. Build** | Developed core IQR/missing/duplicate engine (`auditor.py`), OpenAI + fallback script generator (`ai_helper.py`), and Streamlit dashboard (`app.py`). | `auditor.py`, `ai_helper.py`, `app.py` |
| **5. Test** | Validated audit accuracy against synthetic messy dataset (`sample_data.csv` with intentional nulls, duplicates, invalid dates, and `9999999` outliers; verified 80.9% health score output). | `sample_data.csv`, CLI test logs |
| **6. Explain** | Integrated plain-English executive summaries and downloadable Python/SQL cleaning scripts. | `ai_helper.py` (Tab 3 in live app) |
| **7. Deploy** | Deployed public web application on Streamlit Community Cloud with GitHub CI/CD sync. | [Live App URL](https://streamlit.app) |
| **8. Automate** | Added 1-click auto-cleaned CSV download and reproducible Python/SQL remediation scripts. | `app.py` (Tab 4 in live app) |

---

## 2. Key AI Collaboration Prompts & Iterations
1. **Architecture & Scaffolding Prompt:**
   > *"Design a modular Python + Streamlit data quality auditing app with separate modules for statistical anomaly detection (`auditor.py`), OpenAI explanation + SQL/Python code generation (`ai_helper.py`), and UI (`app.py`), following `AGENTS.md` guidelines."*
2. **Core Engine & Edge-Case Handling Prompt:**
   > *"Implement IQR outlier detection, negative value checks on business metrics, date format validation, and a composite 0–100 Data Health Score in `auditor.py`, then test on `sample_data.csv`."*
3. **Resilience & Fallback Prompt:**
   > *"Add a deterministic rule-based fallback engine inside `ai_helper.py` so users and reviewers without an OpenAI API key can still generate full plain-English audit reports and executable Python/SQL scripts."*
4. **UI Polish & Deployment Prompt:**
   > *"Optimize Streamlit top container padding for a compact executive layout and deploy to Streamlit Community Cloud."*

---

## 3. Visual Verification Proof
- **Dashboard & Quality Report:** `screenshots/dashboard_overview.png`
- **Visual Analytics & Box-Plot Outlier Explorer:** `screenshots/visual_analytics.png`