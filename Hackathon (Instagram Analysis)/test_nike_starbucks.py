"""
Test script to compare AI Business Intelligence for Nike vs Starbucks India
"""

import json
from adapter import InstagramDataProvider
from analyzer import analyze_profile
from schemas import ProfileData

def run_test():
    # 1. Simulate/Scrape Nike Profile Data
    nike_profile = ProfileData(
        username="nike",
        businessName="Nike",
        bio="Spotlighting athletes, stories, and products that move the world forward. #JustDoIt",
        category="Sportswear & Athletic Footwear",
        followers=306000000,
        following=152,
        posts=1120,
        profilePicUrl="https://instagram.com/nike/pic.jpg",
        isVerified=True,
        isBusinessAccount=True,
        externalUrl="https://nike.com",
        latestPosts=[
            {"caption": "Winning isn't for everyone. It's for those who want it most. #JustDoIt", "likesCount": 350000, "commentsCount": 4200},
            {"caption": "From the track to the streets: Introducing the new Air Zoom Pegasus. Tap the bio link to explore.", "likesCount": 210000, "commentsCount": 1800},
            {"caption": "Break through your ceiling. Sabrina Ionescu defining what greatness looks like on the court.", "likesCount": 480000, "commentsCount": 5600}
        ]
    )

    nike_context = {
        "services": [],
        "sampleCaptions": [p["caption"] for p in nike_profile.latestPosts],
        "hashtags": ["#JustDoIt", "#AirZoom", "#NikeRunning"],
        "avgLikes": 346666,
        "avgComments": 3866,
        "is_verified": True,
        "is_business": True,
        "external_url": "https://nike.com",
        "latest_posts": nike_profile.latestPosts,
        "scenario": "real_public_scrape"
    }

    # 2. Simulate/Scrape Starbucks India Profile Data
    starbucks_profile = ProfileData(
        username="starbucksindia",
        businessName="Starbucks India",
        bio="Connecting over coffee, one cup at a time. ☕️ Experience our handcrafted beverages and delicious bites. Order on the Starbucks App.",
        category="Coffeehouse & Café Retail",
        followers=1450000,
        following=98,
        posts=2840,
        profilePicUrl="https://instagram.com/starbucksindia/pic.jpg",
        isVerified=True,
        isBusinessAccount=True,
        externalUrl="https://starbucks.in/app",
        latestPosts=[
            {"caption": "Sip into freshness! Our new Alphonso Mango Cold Brew is here to beat the summer heat. 🥭☕️", "likesCount": 28000, "commentsCount": 620},
            {"caption": "Monsoon evenings call for a warm cup of Hazelnut Latte paired with fresh butter croissants. 🌧️🥐", "likesCount": 34000, "commentsCount": 810},
            {"caption": "Earn Stars on every sip with Starbucks Rewards. Download the app today via link in bio! ⭐", "likesCount": 19000, "commentsCount": 430}
        ]
    )

    starbucks_context = {
        "services": [],
        "sampleCaptions": [p["caption"] for p in starbucks_profile.latestPosts],
        "hashtags": ["#StarbucksIndia", "#ColdBrew", "#MonsoonSips", "#StarbucksRewards"],
        "avgLikes": 27000,
        "avgComments": 620,
        "is_verified": True,
        "is_business": True,
        "external_url": "https://starbucks.in/app",
        "latest_posts": starbucks_profile.latestPosts,
        "scenario": "real_public_scrape"
    }

    print("\n==================================================")
    print("🚀 ANALYZING NIKE (https://www.instagram.com/nike/)")
    print("==================================================")
    nike_analysis, nike_source = analyze_profile(nike_profile, nike_context)
    print(f"Source: {nike_source}")
    print(f"Category: {nike_analysis.category}")
    print(f"Business Score: {nike_analysis.businessScore}/100")
    print(f"Score Explanation: {nike_analysis.scoreExplanation}")
    print("\nServices / Monetization:")
    for s in nike_analysis.services:
        print(f"  • {s}")
    print("\nContent Themes:")
    for t in nike_analysis.contentThemes:
        print(f"  • {t}")
    print("\nTarget Audience:")
    for a in nike_analysis.targetAudience:
        print(f"  • {a}")
    print("\nKey Insights:")
    for i in nike_analysis.insights:
        print(f"  ✦ {i}")
    print("\nMarketing & Growth Suggestions:")
    for m in nike_analysis.marketingSuggestions:
        print(f"  → {m}")

    print("\n==================================================")
    print("☕ ANALYZING STARBUCKS INDIA (https://www.instagram.com/starbucksindia/)")
    print("==================================================")
    starbucks_analysis, starbucks_source = analyze_profile(starbucks_profile, starbucks_context)
    print(f"Source: {starbucks_source}")
    print(f"Category: {starbucks_analysis.category}")
    print(f"Business Score: {starbucks_analysis.businessScore}/100")
    print(f"Score Explanation: {starbucks_analysis.scoreExplanation}")
    print("\nServices / Monetization:")
    for s in starbucks_analysis.services:
        print(f"  • {s}")
    print("\nContent Themes:")
    for t in starbucks_analysis.contentThemes:
        print(f"  • {t}")
    print("\nTarget Audience:")
    for a in starbucks_analysis.targetAudience:
        print(f"  • {a}")
    print("\nKey Insights:")
    for i in starbucks_analysis.insights:
        print(f"  ✦ {i}")
    print("\nMarketing & Growth Suggestions:")
    for m in starbucks_analysis.marketingSuggestions:
        print(f"  → {m}")
    print("\n==================================================\n")

if __name__ == "__main__":
    run_test()
