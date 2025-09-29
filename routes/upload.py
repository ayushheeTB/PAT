from fastapi import APIRouter, UploadFile, File, HTTPException
from core import parser, storage
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/upload")
async def upload_portfolio(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")

    try:
        contents = await file.read()
        contents = contents.decode("utf-8", errors="ignore")

        # Parse CSV → portfolios
        parsed = parser.parse_portfolio_csv(contents)

        # Convert to storage-ready format
        storage_ready = parser.prepare_portfolio_storage(parsed)
        
        storage.portfolio_storage = storage_ready

        return {"status": "success", "data": storage_ready}

    except Exception as e:
        logger.exception("Upload failed")
        raise HTTPException(status_code=500, detail=f"Error parsing CSV: {str(e)}")
