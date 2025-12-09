
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from database.database import get_db
from schemas.profile import ProfileImport, ImportSummary
from schemas.recommendation import KOLRecommendation
from services.profile_service import ProfileService
from services.recommendation_service import RecommendationService

router = APIRouter()


@router.post("/kols/import", response_model=ImportSummary)
def import_kols(
    profiles: list[ProfileImport],
    db: Session = Depends(get_db)
):
    """
    Import profil KOL dari array JSON.
    
    """
    
    if not profiles:
        raise HTTPException(status_code=400, detail="Data profil kosong")
    
    service = ProfileService(db)
    result = service.import_profiles(profiles)
    
    return result


@router.get("/kols/recommendations", response_model=list[KOLRecommendation])
def get_recommendations(
    min_followers: Optional[int] = Query(None, description="Minimum followers"),
    max_followers: Optional[int] = Query(None, description="Maximum followers"),
    topic: Optional[str] = Query(None, description="Filter berdasarkan topic"),
    limit: int = Query(10, ge=1, le=100, description="Jumlah hasil (default 10)"),
    db: Session = Depends(get_db)
):
    """
    Ambil rekomendasi KOL berdasarkan score.
    """
    
    service = RecommendationService(db)
    recommendations = service.get_recommendations(
        min_followers=min_followers,
        max_followers=max_followers,
        topic=topic,
        limit=limit
    )
    
    return recommendations