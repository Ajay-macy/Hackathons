"""
Instagram Data Provider Module
Fetches REAL public Instagram profile data using Apify's Instagram Profile Scraper API.
Provides optional demo scenario presets only when explicitly requested.
"""

import json
import logging
import os
import re
from typing import Any, Dict, List, Optional
from dotenv import load_dotenv
import httpx

from schemas import ProfileData, SampleProfileItem

load_dotenv()
logger = logging.getLogger("adapter")

# Pre-configured demo profiles ONLY for explicit demo mode testing
DEMO_SCENARIOS: Dict[str, Dict[str, Any]] = {
    "fitness": {
        "username": "peakperformance_fit",
        "businessName": "Peak Performance Fitness & Coaching",
        "bio": "Transform your body & mind 🔥 | 1-on-1 Online Strength & Conditioning 🏋️‍♂️ | Science-based nutrition plans 🥗 | DM 'READY' to start your transformation!",
        "category": "Fitness Coach & Gym",
        "followers": 34200,
        "following": 480,
        "posts": 612,
        "isVerified": False,
        "isBusinessAccount": True,
        "externalUrl": "https://peakperformance.fit/start",
        "services": [
            "1-on-1 Online Fitness Coaching",
            "Custom Meal & Nutrition Plans",
            "Strength Training Programs",
            "Form Assessment & Mobility Workshops",
        ],
        "sampleCaptions": [
            "5 form mistakes you're making on the barbell deadlift ❌ Swipe to fix them!",
            "Client Spotlight: Marcus down 18 lbs in 12 weeks while eating high-protein pasta 💪",
            "Full Day of Eating as a strength coach: 2,400 kcal, 180g protein 🥗",
            "Why consistency beats intensity every single time. Save this for Monday!",
        ],
        "contentThemes": [
            "Workout Form & Technique Tutorials",
            "Client Before/After Transformations",
            "High-Protein Meal Prep & Nutrition Tips",
            "Mindset & Daily Motivation Reels",
        ],
    },
    "cafe": {
        "username": "artisanbrew_cafe",
        "businessName": "Artisan Brew & Bakery Co.",
        "bio": "Specialty Single-Origin Coffee ☕️ | Fresh Organic Sourdough & Pastries Baked Daily 🥐 | Plant-filled co-working space 🌿 | Open Mon-Sun 7am-6pm",
        "category": "Café & Artisan Bakery",
        "followers": 18900,
        "following": 310,
        "posts": 425,
        "isVerified": False,
        "isBusinessAccount": True,
        "externalUrl": "https://artisanbrew.cafe/menu",
        "services": [
            "Specialty Coffee & Pour-Over Bar",
            "Fresh Artisan Bakery & Sourdough",
            "Private Event & Catering Bookings",
            "Weekend Barista Brewing Masterclasses",
        ],
        "sampleCaptions": [
            "Meet our new seasonal pour-over: Ethiopian Yirgacheffe with notes of jasmine & bergamot ☕️",
            "Fresh batch of cardamom cinnamon buns just out of the oven! Grab yours before 11am 🥐",
            "Sunday morning light hitting our favorite reading corner 🌿 Book your table via link in bio.",
            "Behind the machine: How our baristas calibrate espresso grind sizes every morning ⚙️",
        ],
        "contentThemes": [
            "Coffee Brewing Science & Origins",
            "Fresh Bakery Production Timelapses",
            "Cozy Café Ambience & Customer Moments",
            "Weekly Specials & Menu Launches",
        ],
    },
    "ecommerce": {
        "username": "nordicliving_home",
        "businessName": "Nordic Living Décor",
        "bio": "Minimalist Scandinavian Home Goods & Sustainable Ceramics 🪴 | Ethically crafted with love | Free carbon-neutral worldwide shipping over $75 📦 | Tap link below to shop ↓",
        "category": "Home Goods & Sustainable E-commerce",
        "followers": 76400,
        "following": 220,
        "posts": 890,
        "isVerified": True,
        "isBusinessAccount": True,
        "externalUrl": "https://nordicliving.store/shop",
        "services": [
            "Sustainable Home Décor & Ceramics",
            "Handcrafted Stoneware Tableware",
            "Virtual Interior Styling Consultations",
            "Eco-friendly Gift Boxes & Subscriptions",
        ],
        "sampleCaptions": [
            "Transform your workspace with our hand-thrown stoneware planters 🌿",
            "Earth Tones Collection is officially live! Limited quantities available online now 🛍️",
            "How we pack every single order 100% plastic-free with compostable cornstarch mailers 📦",
            "3 interior styling rules to make small living rooms feel spacious and peaceful ✨",
        ],
        "contentThemes": [
            "Minimalist Room Styling Inspirations",
            "Handmade Crafting & Ceramic Workshops",
            "Sustainable Eco-friendly Packaging Stories",
            "Customer Home Aesthetic Setups",
        ],
    },
    "tech_agency": {
        "username": "nexus_digital_labs",
        "businessName": "Nexus Digital Studio",
        "bio": "We design & engineer high-converting web apps & AI digital products 🚀 | UI/UX Design & Next.js Architecture | Helping startups scale from Seed to Series A | Inquire below ⚡️",
        "category": "Technology & Product Design Agency",
        "followers": 12800,
        "following": 195,
        "posts": 240,
        "isVerified": False,
        "isBusinessAccount": True,
        "externalUrl": "https://nexusdigital.studio/portfolio",
        "services": [
            "Full-Stack Web & Mobile App Development",
            "UI/UX Product Design & Design Systems",
            "AI Agent & LLM Workflow Integrations",
            "SaaS Conversion Rate Optimization",
        ],
        "sampleCaptions": [
            "Case Study: How we redesigned a fintech dashboard to increase user retention by 38% 📈",
            "Why TypeScript + Tailwind is our team's go-to baseline for enterprise prototypes 💻",
            "3 UX micro-interactions that make your web app feel instantaneous ⚡️",
            "From Figma wireframe to production deployment in 14 days: The modern MVP playbook 🚀",
        ],
        "contentThemes": [
            "Startup Case Studies & Metrics",
            "UI/UX Design Breakdowns & Audits",
            "Engineering Architecture & Tech Stacks",
            "Founder Advice & Digital Product Strategy",
        ],
    },
    "skincare": {
        "username": "glowbotanics_skin",
        "businessName": "Glow Botanics Skincare",
        "bio": "Clean, dermatologist-approved botanical skincare ✨ | 100% Vegan & Leaping Bunny Cruelty-Free 🐰 | Recyclable glass packaging 🌿 | Discover your glow ↓",
        "category": "Beauty & Clean Skincare",
        "followers": 52100,
        "following": 350,
        "posts": 510,
        "isVerified": True,
        "isBusinessAccount": True,
        "externalUrl": "https://glowbotanics.com/quiz",
        "services": [
            "Clean Botanical Skincare Formulations",
            "Personalized Skin Routine Assessment Quiz",
            "Dermatologist Virtual Q&A Sessions",
            "Zero-Waste Refill Subscription Club",
        ],
        "sampleCaptions": [
            "The 3-step evening routine for dewy, hydrated morning skin ✨ Swipe for the ingredients breakdown!",
            "Why Hyaluronic Acid + Niacinamide are the ultimate barrier-repair power couple 💧",
            "Real skin has pores, texture, and stories. Celebrating unfiltered beauty today and every day 💕",
            "Refill day! See how our zero-waste aluminium pump refills work 🌿",
        ],
        "contentThemes": [
            "Skincare Ingredient Science & Fact-checks",
            "Step-by-step Morning & Night Routine Tutorials",
            "Customer Before/After Skin Journey Reviews",
            "Sustainable Beauty & Eco-Packaging Transparency",
        ],
    },
}


def extract_username_from_url(url: str) -> str:
    """
    Extract clean Instagram username handle from URL or handle input.
    """
    cleaned = url.strip().rstrip("/")
    cleaned = cleaned.split("?")[0].split("#")[0]
    
    pattern = r"(?:https?:\/\/)?(?:www\.)?(?:instagram\.com\/)?(?:@)?([a-zA-Z0-9_\.]+)"
    match = re.search(pattern, cleaned, re.IGNORECASE)
    if match and match.group(1):
        username = match.group(1).lower()
        if username not in ("instagram.com", "www.instagram.com", "instagram"):
            return username
            
    fallback = re.sub(r"[^a-zA-Z0-9_\.]", "", cleaned).lower()
    return fallback


def fetch_real_instagram_profile(username: str, apify_token: str) -> Dict[str, Any]:
    """
    Fetch real public Instagram profile data using Apify's Instagram Profile Scraper.
    Actor: apify/instagram-profile-scraper
    """
    logger.info("Executing Apify Instagram scraper for @%s...", username)

    # Method 1: Use official apify-client if available
    try:
        from apify_client import ApifyClient
        client = ApifyClient(apify_token)
        run_input = {
            "usernames": [username]
        }
        # Run actor with a reasonable timeout for interactive API response
        run = client.actor("apify/instagram-profile-scraper").call(run_input=run_input, timeout_secs=50)
        if not run or not run.get("defaultDatasetId"):
            raise ValueError(f"Apify actor run failed to initialize for @{username}.")

        dataset_items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    except Exception as client_err:
        logger.warning("apify-client call encountered issue (%s). Retrying with synchronous REST API...", client_err)
        # Method 2: Synchronous REST endpoint fallback
        endpoint = f"https://api.apify.com/v2/acts/apify~instagram-profile-scraper/run-sync-get-dataset-items?token={apify_token}&timeout=55"
        try:
            with httpx.Client(timeout=60.0) as http_client:
                response = http_client.post(
                    endpoint,
                    json={"usernames": [username]},
                    headers={"Content-Type": "application/json"}
                )
                if response.status_code != 200 and response.status_code != 201:
                    raise ValueError(f"Apify API returned HTTP {response.status_code}: {response.text[:200]}")
                dataset_items = response.json()
        except Exception as rest_err:
            raise RuntimeError(f"Unable to retrieve Instagram profile from Apify: {rest_err}") from rest_err

    if not dataset_items or not isinstance(dataset_items, list):
        raise ValueError(f"No profile data returned for Instagram user '@{username}'. The account may not exist or could be restricted.")

    item = dataset_items[0]

    # Check for error flags reported by scraper
    if item.get("error"):
        raise ValueError(f"Instagram profile error for '@{username}': {item.get('error')}")

    # Extract real fields from Apify Instagram Profile Scraper schema
    scraped_username = item.get("username") or username
    full_name = (item.get("fullName") or item.get("name") or "").strip()
    business_category = (item.get("businessCategoryName") or item.get("categoryName") or "").strip()
    
    # Clean business name
    if full_name:
        business_name = full_name
    elif business_category:
        business_name = f"@{scraped_username} ({business_category})"
    else:
        business_name = scraped_username.replace("_", " ").replace(".", " ").title()

    bio = item.get("biography") or item.get("bio") or ""
    followers = int(item.get("followersCount") or item.get("followers") or 0)
    following = int(item.get("followsCount") or item.get("following") or 0)
    posts = int(item.get("postsCount") or item.get("posts") or 0)
    profile_pic = item.get("profilePicUrlHD") or item.get("profilePicUrl") or None
    is_verified = bool(item.get("isVerified") or False)
    is_business = bool(item.get("isBusinessAccount") or item.get("isProfessional") or False)
    external_url = item.get("externalUrl") or item.get("url") or None

    # Determine real category
    if business_category:
        category = business_category
    elif is_business:
        category = "Verified Business Account" if is_verified else "Professional Business"
    elif is_verified:
        category = "Public Figure / Creator"
    else:
        category = "Instagram Business & Creator"

    # Extract real post captions, hashtags, and latest post metrics
    raw_posts = item.get("latestPosts") or item.get("posts") or []
    extracted_captions = []
    extracted_hashtags = set()
    latest_posts = []
    total_likes = 0
    total_comments = 0
    sampled_posts_count = 0

    if isinstance(raw_posts, list):
        for post in raw_posts[:12]:
            if isinstance(post, dict):
                caption = (post.get("caption") or post.get("text") or "").strip()
                likes = int(post.get("likesCount") or post.get("likes") or 0)
                comments = int(post.get("commentsCount") or post.get("comments") or 0)
                if caption:
                    extracted_captions.append(caption)
                    # Extract hashtags from caption
                    found_tags = re.findall(r"#\w+", caption)
                    for tag in found_tags:
                        extracted_hashtags.add(tag)
                total_likes += likes
                total_comments += comments
                sampled_posts_count += 1
                latest_posts.append({
                    "caption": caption[:160],
                    "likesCount": likes,
                    "commentsCount": comments,
                    "url": post.get("url") or post.get("postUrl"),
                    "timestamp": post.get("timestamp"),
                })

    profile_data = ProfileData(
        username=scraped_username,
        businessName=business_name,
        bio=bio,
        category=category,
        followers=followers,
        following=following,
        posts=posts,
        profilePicUrl=profile_pic,
        isVerified=is_verified,
        isBusinessAccount=is_business,
        externalUrl=external_url,
        latestPosts=latest_posts,
    )

    context = {
        "services": [],
        "sampleCaptions": extracted_captions,
        "hashtags": list(extracted_hashtags)[:15],
        "avgLikes": round(total_likes / max(1, sampled_posts_count)) if sampled_posts_count > 0 else 0,
        "avgComments": round(total_comments / max(1, sampled_posts_count)) if sampled_posts_count > 0 else 0,
        "is_verified": is_verified,
        "is_business": is_business,
        "external_url": external_url,
        "latest_posts": latest_posts,
        "scenario": "real_public_scrape",
    }

    return {
        "profile": profile_data,
        "context": context,
        "data_source": "instagram_public_scraper",
    }


class InstagramDataProvider:
    """
    Main Instagram Data Provider.
    Extracts REAL public profile data using Apify.
    Uses demo presets ONLY if an explicit demo scenario is passed.
    """

    def fetch_profile_data(
        self, profile_url: str, scenario_override: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Fetch profile data.
        Default: Real Apify Instagram Scraper.
        Demo: Triggered ONLY if scenario_override is explicitly set (e.g. 'fitness', 'cafe').
        """
        username = extract_username_from_url(profile_url)
        if not username:
            raise ValueError(f"Could not parse valid Instagram username from URL: '{profile_url}'")

        # Check for explicit DEMO mode
        if scenario_override and scenario_override.strip().lower() in DEMO_SCENARIOS:
            scenario_key = scenario_override.strip().lower()
            preset = DEMO_SCENARIOS[scenario_key]
            logger.info("Explicit demo mode requested (%s) for @%s", scenario_key, username)
            return {
                "profile": ProfileData(
                    username=preset["username"],
                    businessName=preset["businessName"],
                    bio=preset["bio"],
                    category=preset["category"],
                    followers=preset["followers"],
                    following=preset["following"],
                    posts=preset["posts"],
                    profilePicUrl=None,
                    isVerified=preset.get("isVerified", False),
                    isBusinessAccount=preset.get("isBusinessAccount", True),
                    externalUrl=preset.get("externalUrl"),
                    latestPosts=[],
                ),
                "context": {
                    "services": preset["services"],
                    "sampleCaptions": preset["sampleCaptions"],
                    "contentThemes": preset["contentThemes"],
                    "scenario": scenario_key,
                },
                "data_source": "demo_preset",
            }

        # DEFAULT: REAL PUBLIC INSTAGRAM PROFILE SCRAPING VIA APIFY
        apify_token = os.getenv("APIFY_API_TOKEN", "").strip()
        if not apify_token:
            raise RuntimeError(
                f"APIFY_API_TOKEN is not configured in .env. "
                f"Please add APIFY_API_TOKEN to .env to analyze real Instagram profile '@{username}', "
                f"or click one of the Demo Profiles for simulated testing."
            )

        return fetch_real_instagram_profile(username, apify_token)

    def list_sample_profiles(self) -> List[SampleProfileItem]:
        """Return the list of curated sample profiles for frontend testing."""
        samples = []
        for key, data in DEMO_SCENARIOS.items():
            samples.append(
                SampleProfileItem(
                    scenario=key,
                    businessName=data["businessName"],
                    username=data["username"],
                    category=data["category"],
                    sampleUrl=f"https://instagram.com/{data['username']}",
                    description=f"Curated {data['category']} business profile (Demo Mode).",
                )
            )
        return samples


# Singleton provider instance
data_adapter = InstagramDataProvider()
