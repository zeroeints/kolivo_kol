
from pydantic import BaseModel


class KOLRecommendation(BaseModel):
    username: str
    followers: int
    avg_likes: int
    avg_comments: int
    engagement_rate: float
    score: float
    topics: list[str]
    estimated_fee: float