from app.services.metric_match_service import match_metric
from app.services.date_normalization_service import normalize_date
from app.services.gemini_reasoning_service import generate_reasoning
from app.utils.excel_utils import excel_cell

def extract_value(csv_data, target_metric, reporting_period):
    # Get column headers (already parsed by csv_reader_service)
    headers = csv_data.columns.astype(str).tolist()
    
    print(f"🔍 DEBUG: Normalizing headers with debug mode:")
    normalized_headers = [normalize_date(h, debug=True) for h in headers]

    print(f"\n🔍 DEBUG: Target metric: '{target_metric}'")
    print(f"🔍 DEBUG: Target period: '{reporting_period}'")
    target_period_norm = normalize_date(reporting_period, debug=True)
    print(f"🔍 DEBUG: Target period normalized: '{target_period_norm}'")
    
    print(f"\n🔍 DEBUG: Headers: {headers}")
    print(f"🔍 DEBUG: Normalized headers: {normalized_headers}")

    # ---- Strategy A: Matrix (dates in columns, metrics in rows) ----
    if target_period_norm in normalized_headers:
        print(f"✅ Strategy A: Found target period in headers")
        col_idx = normalized_headers.index(target_period_norm)
        col_name = headers[col_idx]

        # Get first column values (metric labels)
        first_col_name = csv_data.columns[0]
        label_column = csv_data[first_col_name].astype(str).tolist()
        print(f"🔍 DEBUG: First column (metrics): {label_column[:10]}")  # Show first 10
        row_idx, matched_metric = match_metric(target_metric, label_column)

        if row_idx is not None:
            value = csv_data.iloc[row_idx, col_idx]
            print(f"✅ Found value: {value} at row {row_idx}, col {col_idx}")
            
            # Generate AI-powered reasoning
            reasoning = generate_reasoning(
                strategy="Matrix",
                target_metric=target_metric,
                target_period=reporting_period,
                matched_metric=matched_metric,
                row_idx=row_idx,
                col_idx=col_idx,
                headers=headers,
                first_column_values=label_column
            )
            
            return {
                "found": True,
                "value": str(value),
                "cell_address": excel_cell(row_idx, col_idx),
                "confidence": "high",
                "strategy_used": "Matrix",
                "reasoning": reasoning
            }
        else:
            print(f"❌ Strategy A: Metric not found in first column")

    # ---- Strategy B: Table (dates in rows, metrics in columns) ----
    print(f"🔄 Trying Strategy B: Looking for date in first column")
    first_col_name = csv_data.columns[0]
    first_col_values = csv_data[first_col_name].astype(str).tolist()
    print(f"🔍 DEBUG: First column values (first 10): {first_col_values[:10]}")
    
    for row_idx, row in csv_data.iterrows():
        # Use .iloc to access by position to avoid the FutureWarning
        first_col_value = csv_data.iloc[row_idx, 0]
        normalized_row_date = normalize_date(str(first_col_value))
        if row_idx < 5:  # Show first 5 for debugging
            print(f"  Row {row_idx}: '{first_col_value}' → Normalized: '{normalized_row_date}'")
        if normalized_row_date == target_period_norm:
            print(f"✅ Strategy B: Found target period in row {row_idx}")
            col_idx, matched_metric = match_metric(target_metric, headers)
            if col_idx is not None:
                value = csv_data.iloc[row_idx, col_idx]
                print(f"✅ Found value: {value} at row {row_idx}, col {col_idx}")
                
                # Generate AI-powered reasoning
                reasoning = generate_reasoning(
                    strategy="Table",
                    target_metric=target_metric,
                    target_period=reporting_period,
                    matched_metric=matched_metric,
                    row_idx=row_idx,
                    col_idx=col_idx,
                    headers=headers,
                    first_column_values=None
                )
                
                return {
                    "found": True,
                    "value": str(value),
                    "cell_address": excel_cell(row_idx, col_idx),
                    "confidence": "medium",
                    "strategy_used": "Table",
                    "reasoning": reasoning
                }

    print(f"❌ Both strategies failed")
    return {
        "found": False,
        "value": None,
        "cell_address": None,
        "confidence": "low",
        "strategy_used": None,
        "reasoning": "Target metric or reporting period not found"
    }
