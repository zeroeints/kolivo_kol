from bs4 import BeautifulSoup
from typing import Optional


class HTMLProfileParser:
    """Parser untuk mengekstrak profil dari HTML."""
    
    DEFAULT_PLATFORM = "instagram"
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.soup = self._load_html()
    
    def _load_html(self) -> BeautifulSoup:
        with open(self.file_path, "r", encoding="utf-8") as file:
            return BeautifulSoup(file.read(), "html.parser")
    
    def extract_all(self) -> list[dict]:
        """Ekstrak semua profil dari HTML."""
        profile_elements = self.soup.find_all("div", class_="profile")
        return [self._parse_profile(el) for el in profile_elements]
    
    def _parse_profile(self, element) -> dict:
        """Parse satu elemen profil menjadi dictionary."""
        return {
            "username": self._get_text(element, "username"),
            "followers": self._get_int(element, "followers"),
            "avg_likes": self._get_int(element, "avg_likes"),
            "avg_comments": self._get_int(element, "avg_comments"),
            "topics": self._get_list(element, "topics"),
            "platform": self.DEFAULT_PLATFORM
        }
    
    def _get_text(self, element, class_name: str) -> Optional[str]:
        tag = element.find("span", class_=class_name)
        return tag.text.strip() if tag else None
    
    def _get_int(self, element, class_name: str) -> int:
        text = self._get_text(element, class_name)
        return int(text) if text else 0
    
    def _get_list(self, element, class_name: str) -> list[str]:
        text = self._get_text(element, class_name)
        return text.split(",") if text else []