from pydantic import BaseModel
from typing import Optional

class ProfileImport(BaseModel):
    username: str 
    followers: int
    avg_likes: int
    avg_comments: int
    topics: list[str] = []
    platform: Optional[str] = "instagram"

class ImportSummary(BaseModel):
   inserted_profiles: int
   new_snapshots: int
   updated_profiles: int
   total: int
   