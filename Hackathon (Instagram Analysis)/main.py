"""
FastAPI Backend MVP: AI-Based Instagram Business Profile Analyzer
"""

import logging
from contextlib import asynccontextmanager
from typing import Any, Dict, List

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from adapter import data_adapter
from analyzer import analyze_profile
from database import get_recent_analyses, init_db, save_analysis
from schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    SampleProfileItem,
)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context to initialize database on startup."""
    logger.info("Initializing SQLite database schema...")
    init_db()
    logger.info("Database initialized successfully.")
    yield
    logger.info("Shutting down API server.")


# Initialize FastAPI App
app = FastAPI(
    title="Instagram Business Profile AI Analyzer API",
    description="2-Hour Hackathon MVP Backend for extracting and analyzing Instagram business profile data using AI.",
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

FRONTEND_DIR = Path(__file__).parent / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

    @app.get("/", include_in_schema=False)
    async def serve_root():
        """Serve the single-page frontend dashboard."""
        return FileResponse(str(FRONTEND_DIR / "index.html"))

    @app.get("/index.html", include_in_schema=False)
    async def serve_index():
        return FileResponse(str(FRONTEND_DIR / "index.html"))

    @app.get("/style.css", include_in_schema=False)
    async def serve_css():
        return FileResponse(str(FRONTEND_DIR / "style.css"))

    @app.get("/script.js", include_in_schema=False)
    async def serve_js():
        return FileResponse(str(FRONTEND_DIR / "script.js"))


@app.get(
    "/api/health",
    summary="Health check",
    tags=["System"],
)
async def health_check() -> Dict[str, str]:
    """Health check endpoint to verify backend service readiness."""
    return {"status": "ok"}


@app.get(
    "/api/sample-profiles",
    response_model=List[SampleProfileItem],
    summary="List demo profiles",
    tags=["Demo & Testing"],
)
async def list_sample_profiles() -> List[SampleProfileItem]:
    """Return curated sample profiles for quick frontend testing and demo dropdowns."""
    try:
        return data_adapter.list_sample_profiles()
    except Exception as e:
        logger.error("Failed to retrieve sample profiles: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve sample profiles",
        )


@app.post(
    "/api/analyze",
    response_model=AnalyzeResponse,
    summary="Analyze Instagram Business Profile",
    tags=["Analysis"],
)
async def analyze_instagram_profile(request: AnalyzeRequest) -> AnalyzeResponse:
    """
    Core Hackathon Endpoint:
    1. Validates Instagram profile URL.
    2. Extracts profile metrics and context via Data Adapter.
    3. Analyzes business context using Gemini AI (with resilient mock fallback).
    4. Persists results in SQLite.
    5. Returns structured JSON for frontend presentation.
    """
    url = request.profile_url.strip()
    if not url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Profile URL cannot be empty.",
        )

    # Step 1: Extract data via Adapter / Real Scraper
    try:
        extracted = data_adapter.fetch_profile_data(
            profile_url=url,
            scenario_override=request.mock_scenario,
        )
        profile_data = extracted["profile"]
        profile_context = extracted["context"]
        data_source = extracted.get("data_source", "instagram_public_scraper")
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unable to retrieve this Instagram profile: {str(ve)}",
        )
    except RuntimeError as re:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(re),
        )
    except Exception as e:
        logger.error("Scraper / Adapter error for URL '%s': %s", url, e)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Unable to retrieve this Instagram profile: {str(e)}",
        )

    # Step 2: Run AI Analysis (Gemini / Heuristic Engine)
    try:
        analysis_result, source = analyze_profile(profile_data, profile_context)
    except Exception as e:
        logger.error("Unexpected analyzer error: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected error occurred during profile analysis.",
        )

    # Step 3: Persist record to SQLite
    try:
        save_analysis(
            profile_url=url,
            username=profile_data.username,
            business_name=profile_data.businessName,
            category=profile_data.category,
            analysis_data=analysis_result.model_dump(),
            source=source,
            data_source=data_source,
        )
    except Exception as e:
        logger.error("Failed to save analysis to DB: %s", e)

    # Step 4: Construct and return structured response
    return AnalyzeResponse(
        profile=profile_data,
        analysis=analysis_result,
        source=source,
        data_source=data_source,
    )


@app.get(
    "/api/recent-analyses",
    summary="Get recent analyses",
    tags=["History"],
)
async def get_recent(limit: int = 10) -> List[Dict[str, Any]]:
    """Convenience endpoint to view recently analyzed profiles from SQLite."""
    try:
        return get_recent_analyses(limit=limit)
    except Exception as e:
        logger.error("Failed to fetch recent analyses: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch history.",
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
