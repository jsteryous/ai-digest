import os
import asyncio
from datetime import datetime
from contextlib import asynccontextmanager
from dotenv import load_dotenv

from fastapi import FastAPI, BackgroundTasks, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import resend

from scrapers.fetcher import fetch_rss_articles, scrape_article, get_og_image
from scrapers.claude import score_article, write_entry
from templates.email import render_email

load_dotenv()

RESEND_API_KEY = os.getenv("RESEND_API_KEY")
DIGEST_EMAIL = os.getenv("DIGEST_EMAIL")
DIGEST_FROM = os.getenv("DIGEST_FROM", "digest@yourdomain.com")
DASHBOARD_SECRET = os.getenv("DASHBOARD_SECRET", "changeme")

resend.api_key = RESEND_API_KEY

scheduler = AsyncIOScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Run digest at 7am every day
    scheduler.add_job(run_digest, "cron", hour=7, minute=0)
    scheduler.start()
    print("Scheduler started — digest runs at 7am daily")
    yield
    scheduler.shutdown()

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

async def build_digest() -> list:
    print("Fetching RSS articles...")
    articles = fetch_rss_articles(max_per_source=3)
    print(f"Found {len(articles)} articles across all sources")

    scored = []
    for article in articles:
        try:
            content = scrape_article(article["url"]) or article["summary"]
            result = await score_article(article["title"], content)
            if result["score"] >= 7:
                scored.append({
                    **article,
                    "content": content,
                    "score": result["score"],
                    "reason": result["reason"],
                })
                print(f"✓ [{result['score']}/10] {article['title'][:60]}")
            else:
                print(f"✗ [{result['score']}/10] {article['title'][:60]}")
        except Exception as e:
            print(f"Error scoring {article['title'][:40]}: {e}")

    # Sort by score, take top 6
    scored.sort(key=lambda x: x["score"], reverse=True)
    top = scored[:6]

    # Write digest entries + fetch images
    stories = []
    for article in top:
        try:
            entry = await write_entry(article["title"], article["content"])
            image = get_og_image(article["url"])
            stories.append({
                "source": article["source"],
                "headline": entry["headline"],
                "body": entry["body"],
                "url": article["url"],
                "image": image,
                "score": article["score"],
            })
        except Exception as e:
            print(f"Error writing entry: {e}")

    return stories

async def run_digest():
    print(f"\n=== Running digest at {datetime.now()} ===")
    try:
        stories = await build_digest()
        if not stories:
            print("No stories passed the quality bar today")
            return

        date_str = datetime.now().strftime("%B %d, %Y")
        html = render_email(stories, date_str)

        resend.Emails.send({
            "from": DIGEST_FROM,
            "to": DIGEST_EMAIL,
            "subject": f"AI Digest — {date_str}",
            "html": html,
        })
        print(f"Digest sent with {len(stories)} stories")
    except Exception as e:
        print(f"Digest failed: {e}")

@app.get("/")
def root():
    return {"status": "running", "next_digest": "7am daily"}

@app.post("/send-now")
async def send_now(
    background_tasks: BackgroundTasks,
    x_secret: str = Header(None)
):
    if x_secret != DASHBOARD_SECRET:
        raise HTTPException(status_code=401, detail="Unauthorized")
    background_tasks.add_task(run_digest)
    return {"status": "digest building in background — check your email in ~2 minutes"}

@app.get("/health")
def health():
    return {"ok": True}
