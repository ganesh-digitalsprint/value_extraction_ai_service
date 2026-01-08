from fastapi import UploadFile, HTTPException
from app.services.csv_reader_service import read_tabular_file
from app.services.extraction_service import extract_value

async def extract_from_csv(
    file: UploadFile,
    target_metric: str,
    reporting_period: str,
    sheet_name: str = None
):
    if not target_metric or not reporting_period:
        raise HTTPException(status_code=400, detail="Missing parameters")

    csv_data = await read_tabular_file(file, sheet_name=sheet_name)

    result = extract_value(
        csv_data=csv_data,
        target_metric=target_metric,
        reporting_period=reporting_period
    )

    return result
