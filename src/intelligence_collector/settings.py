from __future__ import annotations

DEFAULT_RSS_FEEDS: tuple[tuple[str, str], ...] = (
    ("Healthcare IT News", "https://www.healthcareitnews.com/rss.xml"),
    ("MobiHealthNews", "https://www.mobihealthnews.com/content-feed/all"),
    ("Fierce Healthcare", "https://www.fiercehealthcare.com/rss/xml"),
    ("MedCity News", "https://medcitynews.com/feed/"),
    ("HIT Consultant", "https://hitconsultant.net/feed/"),
    ("Rock Health", "https://rockhealth.com/feed/"),
    ("HealthTech Magazine", "https://healthtechmagazine.net/rss.xml"),
)

DEFAULT_DAYS = 7
DEFAULT_MAX_PAPERS = 8
DEFAULT_MAX_NEWS = 8
USER_AGENT = "intelligence-collector/0.1 (+https://local.notebooklm.workflow)"
