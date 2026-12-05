import os
import json
from openai import OpenAI


def generate_ai_insights(audit_report: dict, columns: list, api_key: str = None) -> dict:
    """
    Uses OpenAI API to generate a plain-English summary, Python cleaning script,
    and SQL cleaning script based on the audit report.
    Includes a smart deterministic fallback if no API key is provided.
    """
    summary_payload = {
        "rows": audit_report["rows"],
        "columns": audit_report["columns"],
        "column_names": columns,
        "health_score": audit_report["health_score"],
        "missing_summary": audit_report["missing_summary"],
        "duplicate_count": audit_report["duplicate_count"],
        "type_issues": audit_report["type_issues"],
        "anomalies": audit_report["anomalies"],
    }

    effective_key = api_key.strip() if api_key else os.getenv("OPENAI_API_KEY", "")

    if effective_key:
        try:
            client = OpenAI(api_key=effective_key)
            prompt = f"""
You are a Senior Data Analyst. Analyze the following data quality audit JSON and provide:
1. A concise, plain-English executive explanation of the data issues and business risks (bullet points).
2. A clean, production-ready Python (Pandas) script to fix missing values, duplicates, and outliers for these exact columns.
3. A clean, production-ready SQL script (Standard SQL / PostgreSQL style) to deduplicate and flag/clean nulls and anomalies for a table named `uploaded_data`.

Audit JSON:
{json.dumps(summary_payload, indent=2)}

Return your response strictly in valid JSON format with exactly three keys:
- "explanation": string (markdown formatted)
- "python_script": string (raw Python code without markdown fences)
- "sql_script": string (raw SQL code without markdown fences)
"""
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                temperature=0.2,
            )
            result = json.loads(response.choices[0].message.content)
            return {
                "source": "OpenAI GPT-4o-mini",
                "explanation": result.get("explanation", "No explanation generated."),
                "python_script": result.get("python_script", "# No Python script generated."),
                "sql_script": result.get("sql_script", "-- No SQL script generated."),
            }
        except Exception as e:
            fallback = _build_fallback_output(summary_payload)
            fallback["explanation"] = f"⚠️ *OpenAI API call failed ({str(e)}). Showing built-in rule-based audit insights:*\n\n" + fallback["explanation"]
            return fallback

    return _build_fallback_output(summary_payload)


def _build_fallback_output(payload: dict) -> dict:
    """Generates reliable plain-English insights and Python/SQL scripts without requiring an API key."""
    lines = [
        f"### Executive Data Quality Summary (Health Score: {payload['health_score']}/100)",
        f"- **Dataset Size:** {payload['rows']} rows across {payload['columns']} columns.",
    ]

    if payload["duplicate_count"] > 0:
        lines.append(f"- **Duplicate Records:** Found **{payload['duplicate_count']} duplicate row(s)**, which can inflate aggregations and distort KPIs.")
    else:
        lines.append("- **Duplicate Records:** No exact duplicate rows detected.")

    if payload["missing_summary"]:
        missing_cols = ", ".join([f"`{k}` ({v['missing_count']} missing)" for k, v in payload["missing_summary"].items()])
        lines.append(f"- **Missing Values:** Incomplete data found in {missing_cols}. Imputation or row filtering is recommended before reporting.")
    else:
        lines.append("- **Missing Values:** Zero missing values across all columns.")

    if payload["type_issues"]:
        for col, msg in payload["type_issues"].items():
            lines.append(f"- **Schema / Type Issue (`{col}`):** {msg}.")

    if payload["anomalies"]:
        for col, details in payload["anomalies"].items():
            parts = []
            if "outlier_count" in details:
                parts.append(f"{details['outlier_count']} statistical outlier(s) outside {details['expected_range']}")
            if "negative_values_count" in details:
                parts.append(f"{details['negative_values_count']} unexpected negative value(s)")
            lines.append(f"- **Anomalies in `{col}`:** {', '.join(parts)}.")

    python_script = """import pandas as pd
import numpy as np

# 1. Load dataset
df = pd.read_csv("your_dataset.csv")

# 2. Remove exact duplicate rows
df = df.drop_duplicates()

# 3. Handle missing values (median for numeric, mode for categorical)
for col in df.columns:
    if pd.api.types.is_numeric_dtype(df[col]):
        df[col] = df[col].fillna(df[col].median())
    else:
        mode_val = df[col].mode()
        df[col] = df[col].fillna(mode_val[0] if not mode_val.empty else "Unknown")

# 4. Cap extreme statistical outliers using IQR
for col in df.select_dtypes(include=[np.number]).columns:
    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    df[col] = df[col].clip(lower=lower, upper=upper)

df.to_csv("cleaned_dataset.csv", index=False)
print("Data cleaning complete! Saved to cleaned_dataset.csv")
"""

    cols_str = ", ".join(payload["column_names"])
    sql_script = f"""-- Step 1: Remove exact duplicate rows using CTE and ROW_NUMBER()
WITH deduplicated_data AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY {cols_str} ORDER BY (SELECT NULL)) AS row_num
    FROM uploaded_data
)
SELECT {cols_str}
INTO cleaned_data
FROM deduplicated_data
WHERE row_num = 1;

-- Step 2: Inspect remaining NULL values before downstream BI reporting
SELECT *
FROM cleaned_data
WHERE {' OR '.join([f"{c} IS NULL" for c in payload['column_names']])};
"""

    return {
        "source": "Built-in Audit Engine (Add OpenAI Key in sidebar for GPT-4o-mini)",
        "explanation": "\n".join(lines),
        "python_script": python_script,
        "sql_script": sql_script,
    }