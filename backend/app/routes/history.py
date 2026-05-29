from fastapi import APIRouter, HTTPException

from app.database import get_analysis, list_analyses
from app.schemas import AnalysisRecord, HistoryItem

router = APIRouter(prefix="/history", tags=["history"])


@router.get("", response_model=list[HistoryItem])
def history() -> list[HistoryItem]:
    return [HistoryItem(**item) for item in list_analyses()]


@router.get("/{analysis_id}", response_model=AnalysisRecord)
def history_detail(analysis_id: int) -> AnalysisRecord:
    payload = get_analysis(analysis_id)
    if payload is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return AnalysisRecord(**payload)
