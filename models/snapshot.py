from __future__ import annotations

from datetime import datetime
from sqlalchemy import Column, Float, Integer, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from database.database import Base

class Snapshot(Base):
    __tablename__ = "snapshot"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("profile.id"), nullable=False)
    followers = Column(Integer, nullable=False)
    avg_like = Column(Integer, nullable=False)
    avg_comments = Column(Integer, nullable=False)
    estimated_fee = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    
    profile = relationship("Profile", back_populates="snapshots")

