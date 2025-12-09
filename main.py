from fastapi import FastAPI
from database.database import engine, Base
from models.profile import Profile
from models.snapshot import Snapshot
from routers import profile, kol

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="KOL Profile API",
    description="API untuk mengelola data Key Opinion Leader (KOL)",
    version="1.0.0"
)


app.include_router(profile.router, prefix="/profiles", tags=["Profiles"])
app.include_router(kol.router, prefix="/kolivo", tags=["KOL Import"])
# app.include_router(snapshot.router, prefix="/snapshots", tags=["Snapshots"])