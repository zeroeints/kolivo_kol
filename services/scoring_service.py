"""Service untuk scoring dan rekomendasi KOL."""


class ScoringService:
    """Service untuk menghitung score KOL."""
    
    MAX_FOLLOWERS_NORM = 100000
    ER_WEIGHT = 0.7
    FOLLOWERS_WEIGHT = 0.3
    
    @staticmethod
    def calculate_engagement_rate(avg_likes: int, avg_comments: int, followers: int) -> float:
        """Hitung engagement rate: ER = (avg_likes + 4 * avg_comments) / followers"""
        if followers <= 0:
            return 0.0
        return (avg_likes + 4 * avg_comments) / followers
    
    @staticmethod
    def normalize_followers(followers: int) -> float:
        """Normalisasi followers: normalized_f = min(1, followers / 100000)"""
        return min(1.0, followers / ScoringService.MAX_FOLLOWERS_NORM)
    
    @classmethod
    def calculate_score(cls, avg_likes: int, avg_comments: int, followers: int) -> float:
        """Hitung final score: score = (ER * 0.7) + (normalized_f * 0.3)"""
        er = cls.calculate_engagement_rate(avg_likes, avg_comments, followers)
        normalized_f = cls.normalize_followers(followers)
        return round((er * cls.ER_WEIGHT) + (normalized_f * cls.FOLLOWERS_WEIGHT), 4)
    
    @staticmethod
    def calculate_estimated_fee(followers: int, avg_likes: int) -> float:
        """Hitung estimasi fee."""
        base_fee = followers * 10  # Rp 10 per follower
        engagement_bonus = avg_likes * 100  # Rp 100 per like
        return round(base_fee + engagement_bonus, 2)