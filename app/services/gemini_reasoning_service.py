import google.generativeai as genai
from app.core.config import settings
from typing import Optional, List

# Configure Gemini API
if settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)


def generate_reasoning(
    strategy: str,
    target_metric: str,
    target_period: str,
    matched_metric: str,
    row_idx: int,
    col_idx: int,
    headers: List[str],
    first_column_values: Optional[List[str]] = None
) -> str:
    """
    Generate detailed, human-readable reasoning for value extraction using Gemini AI.
    
    Args:
        strategy: "Matrix" or "Table" - the extraction strategy used
        target_metric: The original metric name requested by user
        target_period: The original reporting period requested by user
        matched_metric: The actual metric label found in the data
        row_idx: Zero-based row index where value was found
        col_idx: Zero-based column index where value was found
        headers: List of column headers
        first_column_values: List of first column values (for Matrix strategy)
    
    Returns:
        Human-readable reasoning string explaining how the value was found
    """
    
    # Fallback reasoning if AI is disabled or fails
    fallback_reasoning = _generate_fallback_reasoning(
        strategy, matched_metric, target_period, row_idx, col_idx, headers
    )
    
    # Check if AI reasoning is enabled and API key is available
    if not settings.USE_AI_REASONING or not settings.GEMINI_API_KEY:
        return fallback_reasoning
    
    try:
        # Construct prompt for Gemini
        prompt = _build_prompt(
            strategy, target_metric, target_period, matched_metric,
            row_idx, col_idx, headers, first_column_values
        )
        
        # Call Gemini API
        model = genai.GenerativeModel(settings.GEMINI_MODEL)
        response = model.generate_content(prompt)
        
        # Extract and return the reasoning
        if response and response.text:
            reasoning = response.text.strip()
            print(f"✨ AI-generated reasoning: {reasoning}")
            return reasoning
        else:
            print("⚠️  Gemini returned empty response, using fallback")
            return fallback_reasoning
            
    except Exception as e:
        print(f"❌ Error generating AI reasoning: {e}")
        print(f"   Using fallback reasoning instead")
        return fallback_reasoning


def _build_prompt(
    strategy: str,
    target_metric: str,
    target_period: str,
    matched_metric: str,
    row_idx: int,
    col_idx: int,
    headers: List[str],
    first_column_values: Optional[List[str]] = None
) -> str:
    """Build the prompt for Gemini to generate reasoning"""
    
    # Convert to 1-based Excel row/column numbering
    excel_row = row_idx + 2  # +1 for 0-index, +1 for header row
    excel_col_letter = chr(65 + col_idx)  # A=65 in ASCII
    
    if strategy == "Matrix":
        # Matrix: dates in columns, metrics in rows
        header_value = headers[col_idx]
        metric_label = first_column_values[row_idx] if first_column_values else matched_metric
        
        prompt = f"""You are analyzing an Excel spreadsheet extraction result. Generate a concise, technical explanation of how a value was found.

Extraction Details:
- Strategy: Matrix layout (dates in column headers, metrics in rows)
- User requested metric: "{target_metric}"
- User requested period: "{target_period}"
- Found column header: "{header_value}" in Column {excel_col_letter}
- Found metric label: "{metric_label}" in Row {excel_row}, Column A

Generate a single-sentence explanation in this exact format:
"Found '[header]' header in Row [X], Column [Y]. Found '[metric]' label in Row [Z], Column [W]."

Be specific about row and column positions. Use the actual values found, not the user's requested values.
Keep it concise and technical."""

    else:  # Table strategy
        # Table: dates in rows, metrics in columns
        header_value = headers[col_idx]
        
        prompt = f"""You are analyzing an Excel spreadsheet extraction result. Generate a concise, technical explanation of how a value was found.

Extraction Details:
- Strategy: Table layout (dates in first column, metrics in column headers)
- User requested metric: "{target_metric}"
- User requested period: "{target_period}"
- Found metric header: "{header_value}" in Column {excel_col_letter}
- Found date in Row {excel_row}, Column A

Generate a single-sentence explanation in this exact format:
"Found '[metric]' header in Row [X], Column [Y]. Found '[date]' in Row [Z], Column [W]."

Be specific about row and column positions. Use the actual values found, not the user's requested values.
Keep it concise and technical."""

    return prompt


def _generate_fallback_reasoning(
    strategy: str,
    matched_metric: str,
    target_period: str,
    row_idx: int,
    col_idx: int,
    headers: List[str]
) -> str:
    """Generate simple template-based reasoning as fallback"""
    
    excel_row = row_idx + 2
    excel_col_letter = chr(65 + col_idx)
    
    if strategy == "Matrix":
        header_value = headers[col_idx]
        return f"Found '{header_value}' header in Row 1, Column {excel_col_letter}. Found '{matched_metric}' label in Row {excel_row}, Column A."
    else:  # Table
        header_value = headers[col_idx]
        return f"Found '{header_value}' header in Row 1, Column {excel_col_letter}. Found date match in Row {excel_row}, Column A."
