import pandas as pd
import numpy as np


def run_data_audit(df: pd.DataFrame) -> dict:
    """
    Runs a high-speed, vectorized data quality and anomaly audit on a Pandas DataFrame.
    Capable of handling large Kaggle-scale datasets (100k+ rows) efficiently.
    """
    total_rows, total_cols = df.shape
    total_cells = total_rows * total_cols

    # 1. Missing Values Check
    missing_per_col = df.isnull().sum()
    missing_summary = {}
    for col, count in missing_per_col.items():
        if count > 0:
            missing_summary[col] = {
                "missing_count": int(count),
                "missing_pct": round((count / total_rows) * 100, 2) if total_rows > 0 else 0.0,
            }
    total_missing = int(missing_per_col.sum())

    # 2. Duplicate Rows Check
    dup_mask = df.duplicated()
    duplicate_count = int(dup_mask.sum())
    # Cap preview to first 100 duplicate rows so UI remains fast on huge datasets
    duplicate_rows = df[df.duplicated(keep=False)].head(100)

    # 3. Data Type & Date Parsing Anomalies
    type_issues = {}
    for col in df.columns:
        if df[col].dtype == "object":
            non_null = df[col].dropna().astype(str)
            if len(non_null) == 0:
                continue

            # Sample up to 10,000 rows for fast schema inference on massive files
            sample_series = non_null.head(10000)

            if "date" in col.lower() or "time" in col.lower():
                parsed_dates = pd.to_datetime(sample_series, errors="coerce")
                invalid_date_count = int(parsed_dates.isnull().sum())
                if invalid_date_count > 0:
                    type_issues[col] = f"{invalid_date_count} invalid date format(s) detected in sample"
            else:
                numeric_converted = pd.to_numeric(sample_series, errors="coerce")
                num_count = int(numeric_converted.notnull().sum())
                if 0 < num_count < len(sample_series):
                    type_issues[col] = f"Mixed data types: {num_count} numeric and {len(sample_series) - num_count} text values"

    # 4. Statistical Outliers (IQR Method) & Negative Values on Numeric Columns
    anomalies = {}
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

    for col in numeric_cols:
        series = df[col].dropna()
        if len(series) < 4:
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            continue

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        outlier_mask = (series < lower_bound) | (series > upper_bound)
        outlier_count = int(outlier_mask.sum())
        outlier_samples = series[outlier_mask].head(5).tolist()

        neg_count = int((series < 0).sum())

        col_issues = {}
        if outlier_count > 0:
            col_issues["outlier_count"] = outlier_count
            col_issues["outlier_samples"] = [round(float(x), 2) for x in outlier_samples]
            col_issues["expected_range"] = f"[{round(float(lower_bound), 2)}, {round(float(upper_bound), 2)}]"

        if neg_count > 0 and any(k in col.lower() for k in ["price", "qty", "quantity", "sales", "amount", "age", "cost", "salary", "fare"]):
            col_issues["negative_values_count"] = neg_count

        if col_issues:
            anomalies[col] = col_issues

    # 5. Calculate Overall Data Health Score (0 to 100)
    if total_cells == 0:
        health_score = 0.0
    else:
        missing_penalty = (total_missing / total_cells) * 40
        dup_penalty = (duplicate_count / total_rows) * 30 if total_rows > 0 else 0
        type_penalty = min(len(type_issues) * 5, 15)
        anomaly_penalty = min(len(anomalies) * 5, 15)
        health_score = max(0.0, round(100.0 - (missing_penalty + dup_penalty + type_penalty + anomaly_penalty), 1))

    # 6. Auto-Generate Cleaned DataFrame
    cleaned_df = df.drop_duplicates().copy()

    for col in cleaned_df.columns:
        if pd.api.types.is_numeric_dtype(cleaned_df[col]):
            median_val = cleaned_df[col].median()
            cleaned_df[col] = cleaned_df[col].fillna(median_val)
        else:
            mode_series = cleaned_df[col].mode()
            fill_val = mode_series[0] if not mode_series.empty else "Unknown"
            cleaned_df[col] = cleaned_df[col].fillna(fill_val)

    return {
        "rows": total_rows,
        "columns": total_cols,
        "health_score": health_score,
        "total_missing": total_missing,
        "missing_summary": missing_summary,
        "duplicate_count": duplicate_count,
        "duplicate_rows": duplicate_rows,
        "type_issues": type_issues,
        "anomalies": anomalies,
        "numeric_cols": numeric_cols,
        "cleaned_df": cleaned_df,
    }