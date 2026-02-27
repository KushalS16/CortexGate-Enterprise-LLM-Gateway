from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging
from sqlalchemy import inspect

from services.api_gateway.core.auth import engine
from shared.models.database import Base
from services.api_gateway.routes import auth, workflows


# =============================
# LOGGING
# =============================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# =============================
# FASTAPI APP
# =============================

app = FastAPI(title="Enterprise AI Platform - API Gateway")


# =============================
# CORS
# =============================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # keep simple for now
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============================
# ROUTERS
# =============================

app.include_router(auth.router)
app.include_router(workflows.router, prefix="/api/v1")


# =============================
# STARTUP EVENT
# =============================

@app.on_event("startup")
async def startup_event():
    inspector = inspect(engine)

    # SQLite does NOT use schema="public"
    if not inspector.has_table("users"):
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables created on startup")

    logger.info("🚀 API Gateway started successfully")


# =============================
# HEALTH CHECK
# =============================

@app.get("/health")
async def health():
    return {"status": "healthy"}


# =============================
# RUN DIRECTLY
# =============================

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)