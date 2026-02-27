from sqlalchemy import create_engine
from shared.models.database import Base
from services.api_gateway.core.config import settings

print(f"Using DB: {settings.database_url}")

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False}
)

Base.metadata.create_all(bind=engine)

print("✅ Database tables created successfully")