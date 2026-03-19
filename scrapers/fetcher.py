import feedparser
import httpx
from bs4 import BeautifulSoup
from scrapling import Fetcher
import re

RSS_SOURCES = [
    {"name": "Import AI", "url": "https://importai.substack.com/feed"},
    {"name": "The Batch", "url": "https://www.deeplearning.ai/the-batch/feed/"},
    {"name": "Ben's Bites", "url": "https://bensbites.beehiiv.com/feed"},
    {"name": "TechCrunch AI", "url": "https://techcrunch.com/category/artificial-intelligence/feed/"},
    {"name": "VentureBeat AI", "url": "https://venturebeat.com/category/ai/feed/"},
    {"name": "Hugging Face Blog", "url": "https://huggingface.co/blog/feed.xml"},
    {"name": "One Useful Thing", "url": "https://www.oneusefulthing.org/feed"},
    {"name": "SemiAnalysis", "url": "https://www.semianalysis.com/feed"},
]

def fetch_rss_articles(max_per_source=3):
    articles = []
    for source in RSS_SOURCES:
        try:
            feed = feedparser.parse(source["url"])
            for entry in feed.entries[:max_per_source]:
                articles.append({
                    "title": entry.get("title", ""),
                    "url": entry.get("link", ""),
                    "summary": entry.get("summary", entry.get("description", "")),
                    "source": source["name"],
                    "published": entry.get("published", ""),
                })
        except Exception as e:
            print(f"RSS error for {source['name']}: {e}")
    return articles

def get_og_image(url: str) -> str | None:
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        r = httpx.get(url, headers=headers, timeout=8, follow_redirects=True)
        soup = BeautifulSoup(r.text, "html.parser")

        # Try OG image first
        og = soup.find("meta", property="og:image")
        if og and og.get("content"):
            return og["content"]

        # Try twitter:image
        tw = soup.find("meta", attrs={"name": "twitter:image"})
        if tw and tw.get("content"):
            return tw["content"]

        return None
    except Exception:
        return None

def scrape_article(url: str) -> str | None:
    try:
        fetcher = Fetcher()
        page = fetcher.get(url)
        
        # Remove noise elements
        for tag in page.find_all(["script", "style", "nav", "footer", "header", "aside", "form"]):
            tag.decompose()

        # Get main content
        main = page.find("article") or page.find("main") or page.find(class_=re.compile(r"content|article|post|body", re.I))
        
        if main:
            text = main.get_text(separator=" ", strip=True)
        else:
            text = page.get_text(separator=" ", strip=True)

        # Clean up whitespace
        text = re.sub(r"\s+", " ", text).strip()
        
        # Return first 3000 chars to keep token cost low
        return text[:3000] if text else None
    except Exception as e:
        print(f"Scrape error for {url}: {e}")
        return None
