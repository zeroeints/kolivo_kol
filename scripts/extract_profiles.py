from fastapi import APIRouter, HTTPException, Query
from pathlib import Path
from typing import Optional
from services.html_parser import HTMLProfileParser
from services.file_handler import JSONFileHandler

router = APIRouter()

BASE_DIR = Path(__file__).parent.parent
HTML_PATH = BASE_DIR / "data" / "sample_social_profiles.html"
JSON_PATH = BASE_DIR / "profiles" / "profiles.json"


def get_file_handler() -> JSONFileHandler:
    return JSONFileHandler(str(JSON_PATH))


@router.post("/extract")
def extract_profiles():
    """Ekstrak profil dari HTML dan simpan ke JSON."""
    
    if not HTML_PATH.exists():
        raise HTTPException(status_code=404, detail="File HTML tidak ditemukan")
    
    JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    parser = HTMLProfileParser(str(HTML_PATH))
    profiles = parser.extract_all()
    
    file_handler = get_file_handler()
    file_handler.save(profiles)
    
    return {
        "message": "Profil berhasil diekstrak",
        "total": len(profiles),
        "profiles": profiles
    }


@router.get("/")
def get_profiles(
    topic: Optional[str] = Query(None, description="Filter berdasarkan topic")
):
    """Ambil semua profil dari JSON."""
    
    file_handler = get_file_handler()
    
    if not file_handler.exists():
        raise HTTPException(
            status_code=404, 
            detail="Jalankan POST /profiles/extract terlebih dahulu"
        )
    
    profiles = file_handler.load()
    
    if topic:
        profiles = [p for p in profiles if topic in p.get("topics", [])]
    
    return {
        "total": len(profiles),
        "profiles": profiles
    }


@router.get("/{username}")
def get_profile_by_username(username: str):
    """Ambil profil berdasarkan username."""
    
    file_handler = get_file_handler()
    
    if not file_handler.exists():
        raise HTTPException(status_code=404, detail="Data tidak ditemukan")
    
    profiles = file_handler.load()
    
    for profile in profiles:
        if profile["username"] == username or profile["username"] == f"@{username}":
            return profile
    
    raise HTTPException(status_code=404, detail=f"Profil {username} tidak ditemukan")


@router.get("/search/")
def search_profiles(
    min_followers: Optional[int] = Query(None, description="Minimum followers"),
    max_followers: Optional[int] = Query(None, description="Maximum followers"),
    topic: Optional[str] = Query(None, description="Filter berdasarkan topic")
):
    """Cari profil berdasarkan kriteria."""
    
    file_handler = get_file_handler()
    
    if not file_handler.exists():
        raise HTTPException(status_code=404, detail="Data tidak ditemukan")
    
    profiles = file_handler.load()
    results = profiles
    
    if min_followers is not None:
        results = [p for p in results if p["followers"] >= min_followers]
    
    if max_followers is not None:
        results = [p for p in results if p["followers"] <= max_followers]
    
    if topic:
        results = [p for p in results if topic in p.get("topics", [])]
    
    return {
        "total": len(results),
        "profiles": results
    }