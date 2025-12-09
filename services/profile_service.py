"""Service untuk business logic profil."""

from datetime import datetime
from typing import Any
from sqlalchemy.orm import Session
from models.profile import Profile
from models.snapshot import Snapshot
from schemas.profile import ProfileImport


class ProfileService:
    """Service untuk operasi profil dan snapshot."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def find_by_username(self, username: str) -> Profile | None:
        """Cari profil berdasarkan username."""
        return self.db.query(Profile).filter(Profile.username == username).first()
    
    def create_profile(self, data: ProfileImport) -> Profile:
        """Buat profil baru."""
        profile = Profile(
            username=data.username,
            platform=data.platform,
            topics=data.topics,
            created_at=datetime.utcnow()
        )
        self.db.add(profile)
        self.db.flush()
        return profile
    
    def create_snapshot(self, profile_id: Any, data: ProfileImport) -> Snapshot:
        """Buat snapshot baru untuk profil."""
        snapshot = Snapshot(
            profile_id=profile_id,
            followers=data.followers,
            avg_like=data.avg_likes,
            avg_comments=data.avg_comments,
            estimated_fee=self._calculate_fee(data.followers, data.avg_likes),
            created_at=datetime.utcnow()
        )
        self.db.add(snapshot)
        return snapshot
    
    def _calculate_fee(self, followers: int, avg_likes: int) -> float:
        """Hitung estimasi fee berdasarkan followers dan likes."""
        engagement_rate = avg_likes / followers if followers > 0 else 0
        base_fee = followers * 0.01
        return round(base_fee * (1 + engagement_rate), 2)
    
    def import_profiles(self, profiles_data: list[ProfileImport]) -> dict:
        """Import batch profil dan snapshot."""
        inserted_profiles = 0
        new_snapshots = 0
        updated_profiles = 0
        
        for data in profiles_data:
            existing_profile = self.find_by_username(data.username)
            
            if existing_profile:
                self.create_snapshot(existing_profile.id, data)
                updated_profiles += 1
            else:
                new_profile = self.create_profile(data)
                self.create_snapshot(new_profile.id, data)
                inserted_profiles += 1
            
            new_snapshots += 1
        
        self.db.commit()
        
        return {
            "inserted_profiles": inserted_profiles,
            "new_snapshots": new_snapshots,
            "updated_profiles": updated_profiles,
            "total": len(profiles_data)
        }