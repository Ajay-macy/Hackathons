"""
Pydantic Schemas for Request and Response Models
"""

import re
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator


class AnalyzeRequest(BaseModel):
    """Request payload for profile analysis."""
    profile_url: str = Field(
        ...,
        description="Instagram profile URL (e.g. https://instagram.com/mrbeast or https://www.instagram.com/nike/)",
        examples=["https://instagram.com/mrbeast", "https://www.instagram.com/nike/"],
    )
    mock_scenario: Optional[str] = Field(
        None,
        description="Optional scenario override for DEMO mode: fitness, cafe, ecommerce, tech_agency, skincare",
        examples=["fitness", "cafe"],
    )

    @field_validator("profile_url")
    @classmethod
    def validate_profile_url(cls, v: str) -> str:
        url = v.strip()
        if not url:
            raise ValueError("profile_url cannot be empty")

        # Allow full URLs (http/https), domain-relative, or @username handles
        pattern = r"^(https?:\/\/)?(www\.)?(instagram\.com\/)?(@)?([a-zA-Z0-9_\.]{1,30})\/?(\?.*)?$"
        match = re.match(pattern, url, re.IGNORECASE)
        if not match:
            # If it's a direct URL to another domain (e.g. twitter.com)
            if "http://" in url or "https://" in url:
                if "instagram.com" not in url.lower():
                    raise ValueError("Only Instagram profile URLs are supported (e.g., https://instagram.com/username)")
            raise ValueError("Invalid Instagram profile URL or handle format")

        return url


class ProfileData(BaseModel):
    """Instagram Profile metrics extracted from live scraping or demo adapter."""
    username: str
    businessName: str
    bio: str
    category: str
    followers: int
    following: int
    posts: int
    profilePicUrl: Optional[str] = Field(None, description="HD profile picture URL if available")
    isVerified: bool = Field(False, description="Whether the profile is verified on Instagram")
    isBusinessAccount: bool = Field(False, description="Whether the profile is a professional/business account")
    externalUrl: Optional[str] = Field(None, description="External bio link or website")
    latestPosts: List[Dict[str, Any]] = Field(default_factory=list, description="Recent post captions and metrics")


class BusinessAnalysis(BaseModel):
    """Structured AI business intelligence output."""
    category: str
    services: List[str]
    contentThemes: List[str]
    targetAudience: List[str]
    businessScore: int = Field(..., ge=0, le=100, description="Business effectiveness score from 0-100")
    scoreExplanation: str
    insights: List[str]
    marketingSuggestions: List[str]


class AnalyzeResponse(BaseModel):
    """Standardized response contract for frontend consumption."""
    profile: ProfileData
    analysis: BusinessAnalysis
    source: str = Field(..., description="Origin of the AI analysis: 'gemini' or 'mock'")
    data_source: str = Field(
        "instagram_public_scraper",
        description="Origin of profile data: 'instagram_public_scraper' (real Apify scraper) or 'demo_preset' (demo mode)"
    )


class SampleProfileItem(BaseModel):
    """Metadata item for sample/demo profiles."""
    scenario: str
    businessName: str
    username: str
    category: str
    sampleUrl: str
    description: str
