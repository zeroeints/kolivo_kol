"""Service untuk rekomendasi KOL."""

from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc
from models.profile import Profile
from models.snapshot import Snapshot
from services.scoring_service import ScoringService


class RecommendationService:
    """Service untuk mendapatkan rekomendasi KOL."""
    
    def __init__(self, db: Session):
        self.db = db
        self.scoring = ScoringService()
    
    def get_recommendations(
        self,
        min_followers: Optional[int] = None,
        max_followers: Optional[int] = None,
        topic: Optional[str] = None,
        limit: int = 10
    ) -> list[dict]:
        """Ambil rekomendasi KOL berdasarkan filter dan score."""
        
        # Ambil semua profil dengan snapshot terbaru
        kols = self._get_kols_with_latest_snapshot()
        
        # Filter berdasarkan kriteria
        filtered_kols = self._apply_filters(kols, min_followers, max_followers, topic)
        
        # Hitung score dan urutkan
        scored_kols = self._calculate_scores(filtered_kols)
        sorted_kols = sorted(scored_kols, key=lambda x: x["score"], reverse=True)
        
        return sorted_kols[:limit]
    
    def _get_kols_with_latest_snapshot(self) -> list[dict]:
        """Ambil semua KOL dengan snapshot terbaru."""
        
        # Subquery untuk snapshot terbaru per profile
        from sqlalchemy import func
        
        latest_snapshot_subq = (
            self.db.query(
                Snapshot.profile_id,
                func.max(Snapshot.created_at).label("latest_date")
            )
            .group_by(Snapshot.profile_id)
            .subquery()
        )
        
        # Join profile dengan snapshot terbaru
        results = (
            self.db.query(Profile, Snapshot)
            .join(Snapshot, Profile.id == Snapshot.profile_id)
            .join(
                latest_snapshot_subq,
                (Snapshot.profile_id == latest_snapshot_subq.c.profile_id) &
                (Snapshot.created_at == latest_snapshot_subq.c.latest_date)
            )
            .all()
        )
        
        kols = []
        for profile, snapshot in results:
            kols.append({
                "profile": profile,
                "snapshot": snapshot
            })
        
        return kols
    
    def _apply_filters(
        self,
        kols: list[dict],
        min_followers: Optional[int],
        max_followers: Optional[int],
        topic: Optional[str]
    ) -> list[dict]:
        """Filter KOL berdasarkan kriteria."""
        
        filtered = kols
        
        if min_followers is not None:
            filtered = [k for k in filtered if k["snapshot"].followers >= min_followers]
        
        if max_followers is not None:
            filtered = [k for k in filtered if k["snapshot"].followers <= max_followers]
        
        if topic:
            filtered = [
                k for k in filtered 
                if k["profile"].topics and topic in k["profile"].topics
            ]
        
        return filtered
    
    def _calculate_scores(self, kols: list[dict]) -> list[dict]:
        """Hitung score untuk setiap KOL."""
        
        scored = []
        for kol in kols:
            profile = kol["profile"]
            snapshot = kol["snapshot"]
            
            engagement_rate = ScoringService.calculate_engagement_rate(
                snapshot.avg_like,
                snapshot.avg_comments,
                snapshot.followers
            )
            
            score = ScoringService.calculate_score(
                snapshot.avg_like,
                snapshot.avg_comments,
                snapshot.followers
            )
            
            estimated_fee = ScoringService.calculate_estimated_fee(
                snapshot.followers,
                snapshot.avg_like
            )
            
            scored.append({
                "username": profile.username,
                "followers": snapshot.followers,
                "avg_likes": snapshot.avg_like,
                "avg_comments": snapshot.avg_comments,
                "engagement_rate": round(engagement_rate, 4),
                "score": score,
                "topics": profile.topics or [],
                "estimated_fee": estimated_fee
            })
        
        return scored