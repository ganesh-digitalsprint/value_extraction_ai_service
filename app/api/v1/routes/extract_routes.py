from fastapi import APIRouter, UploadFile, File, Depends
from app.api.v1.controllers.extract_controller import extract_from_csv

router = APIRouter(prefix="/extract", tags=["Extraction"])

@router.post("/csv")
async def extract_csv(
    file: UploadFile = File(...),
    target_metric: str = "",
    reporting_period: str = "",
    sheet_name: str = None
):
    return await extract_from_csv(file, target_metric, reporting_period, sheet_name)
