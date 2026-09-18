"""
Automated Test Suite for Real Instagram Data Provider Backend MVP
"""

import os
from unittest.mock import patch
from fastapi.testclient import TestClient
from main import app
from database import init_db
from schemas import ProfileData

client = TestClient(app)


def test_health():
    """Test GET /api/health"""
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    print("✓ test_health passed")


def test_sample_profiles():
    """Test GET /api/sample-profiles"""
    response = client.get("/api/sample-profiles")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list) and len(data) >= 5
    print(f"✓ test_sample_profiles passed ({len(data)} demo scenarios available)")


def test_demo_scenario_explicit():
    """Test that explicit demo scenarios return data_source = 'demo_preset'"""
    payload = {
        "profile_url": "https://instagram.com/peakperformance_fit",
        "mock_scenario": "fitness",
    }
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    data = response.json()
    assert data["data_source"] == "demo_preset"
    assert data["profile"]["username"] == "peakperformance_fit"
    assert data["profile"]["followers"] == 34200
    assert "analysis" in data
    print("✓ test_demo_scenario_explicit passed (properly marked as demo_preset)")


def test_real_scraper_missing_token_error():
    """Test that querying without mock_scenario when APIFY_API_TOKEN is missing returns clear error and does NOT fake data"""
    with patch.dict(os.environ, {"APIFY_API_TOKEN": ""}):
        payload = {
            "profile_url": "https://www.instagram.com/mrbeast/",
        }
        response = client.post("/api/analyze", json=payload)
        assert response.status_code == 400
        detail = response.json()["detail"]
        assert "APIFY_API_TOKEN is not configured" in detail
        print("✓ test_real_scraper_missing_token_error passed (no silent fake data generated)")


def test_real_scraper_with_apify_mock():
    """Test end-to-end processing with real Apify scraper response format"""
    mock_scraped_profile = {
        "profile": ProfileData(
            username="mrbeast",
            businessName="MrBeast",
            bio="I want to make the world a better place before I die",
            category="Verified Creator & Entertainment Brand",
            followers=61200000,
            following=410,
            posts=380,
            profilePicUrl="https://instagram.com/p/pic.jpg",
            isVerified=True,
            isBusinessAccount=True,
            externalUrl="https://mrbeast.com",
            latestPosts=[
                {
                    "caption": "I gave away a private island to the last person to leave the circle!",
                    "likesCount": 4200000,
                    "commentsCount": 85000,
                    "url": "https://instagram.com/p/123",
                }
            ],
        ),
        "context": {
            "services": ["Global Entertainment Videos", "Feastables Brand", "Philanthropy Ventures"],
            "sampleCaptions": ["I gave away a private island to the last person to leave the circle!"],
            "contentThemes": ["High-Stakes Challenges", "Philanthropy & Giving Back"],
        },
        "data_source": "instagram_public_scraper",
    }

    with patch("adapter.InstagramDataProvider.fetch_profile_data", return_value=mock_scraped_profile):
        payload = {
            "profile_url": "https://www.instagram.com/mrbeast/",
        }
        response = client.post("/api/analyze", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["data_source"] == "instagram_public_scraper"
        assert data["profile"]["username"] == "mrbeast"
        assert data["profile"]["followers"] == 61200000
        assert data["profile"]["isVerified"] is True
        assert data["profile"]["isBusinessAccount"] is True
        assert len(data["profile"]["latestPosts"]) > 0
        assert 0 <= data["analysis"]["businessScore"] <= 100
        print("✓ test_real_scraper_with_apify_mock passed (verified real schema contract and AI analysis)")


def test_invalid_urls():
    """Test error handling for non-instagram / invalid URLs"""
    response = client.post("/api/analyze", json={"profile_url": "https://twitter.com/elonmusk"})
    assert response.status_code in (400, 422)
    print("✓ test_invalid_urls error handling passed")


if __name__ == "__main__":
    init_db()
    print("\n--- Running Real Scraper API Test Suite ---\n")
    test_health()
    test_sample_profiles()
    test_demo_scenario_explicit()
    test_real_scraper_missing_token_error()
    test_real_scraper_with_apify_mock()
    test_invalid_urls()
    print("\n🎉 ALL TESTS PASSED SUCCESSFULLY! 🎉\n")
