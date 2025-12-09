"""Router untuk endpoint profil."""

from fastapi import APIRouter, HTTPException
from pathlib import Path
from services.html_parser import HTMLProfileParser
from services.file_handler import JSONFileHandler

router = APIRouter()

BASE_DIR = Path(__file__).parent.parent
HTML_PATH = BASE_DIR / "data" / "sample_social_profiles.html"
JSON_PATH = BASE_DIR / "profiles" / "profiles.json"


@router.post("/extract")
def extract_profiles():
    """Ekstrak profil dari HTML dan simpan ke JSON."""
    
    if not HTML_PATH.exists():
        raise HTTPException(status_code=404, detail="File HTML tidak ditemukan")
    
    parser = HTMLProfileParser(str(HTML_PATH))
    profiles = parser.extract_all()
    
    file_handler = JSONFileHandler(str(JSON_PATH))
    file_handler.save(profiles)
    
    return {
        "message": "Profil berhasil diekstrak",
        "total": len(profiles),
        "profiles": profiles
    }


@router.get("/")
def get_profiles():
    """Ambil semua profil dari JSON."""
    
    file_handler = JSONFileHandler(str(JSON_PATH))
    
    if not file_handler.exists():
        raise HTTPException(
            status_code=404, 
            detail="Jalankan POST /profiles/extract terlebih dahulu"
        )
    
    profiles = file_handler.load()
    
    return {
        "total": len(profiles),
        "profiles": profiles
    }