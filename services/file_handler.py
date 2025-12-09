import json
from pathlib import Path


class JSONFileHandler:
    """Handler untuk operasi file JSON."""
    
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
    
    def save(self, data: list[dict]) -> None:
        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
    
    def load(self) -> list[dict]:
        if not self.file_path.exists():
            return []
        
        with open(self.file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    
    def exists(self) -> bool:
        return self.file_path.exists()