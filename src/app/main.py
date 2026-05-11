from fastapi import FastAPI
from app.routers import words, discovery, adoption
from app.database import engine, Base
import sys
import os

# Add ml folder to path to allow imports inside services
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

app = FastAPI(title="Press Platform API", version="1.0.0")

app.include_router(words.router)
app.include_router(discovery.router)
app.include_router(adoption.router)

@app.on_event("startup")
async def startup():
    # Sync recreate (For demo purposes only)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/health")
async def health_check():
    return {"status": "ok"}
