"""
FastAPI application entry point.
Sets up CORS for the Vite dev server and includes all API routers.
"""

from pathlib import Path

# Load environment variables from .env before anything else.
# This ensures GOOGLE_API_KEY is available when uvicorn starts the app.
try:
    from dotenv import load_dotenv
    _env_path = Path(__file__).parent.parent / ".env"
    load_dotenv(_env_path)
except ImportError:
    pass  # python-dotenv not installed; rely on env vars being set externally

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import analytics, booking, chat

app = FastAPI(
    title="Northstar Homes AI Sales Bot",
    description="AI sales assistant chatbot for Northstar One, Sector 79 Gurugram.",
    version="1.0.0",
)

# Allow the Vite dev server to call the backend.
# In production you would restrict this to your actual domain.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers under /api prefix.
app.include_router(chat.router, prefix="/api")
app.include_router(booking.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "service": "northstar-bot"}
