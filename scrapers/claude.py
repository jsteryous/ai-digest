import httpx
import json
import os

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
MODEL = "claude-sonnet-4-20250514"

SCORE_PROMPT = """You are a sharp AI news editor. Given an article, decide if it's worth including in a daily digest about AI developments.

Score it 1-10 on genuine interestingness. High scores go to:
- Real developments with concrete details (numbers, companies, actual products)
- Things that change how industries or jobs work
- Genuinely surprising or counterintuitive findings
- Wild or fascinating implications most people haven't considered

Low scores go to:
- Vague announcements with no substance
- Pure hype with no evidence
- Incremental updates nobody cares about
- Press releases disguised as news

Respond ONLY in valid JSON: { "score": <1-10>, "reason": "<one sentence why>" }"""

WRITE_PROMPT = """You find AI genuinely fascinating and slightly terrifying. Write a short digest entry about this story.

Format:
- One punchy headline (not a rewrite of the article title — your own take)
- 2-3 sentences of substance. Tell the story bluntly. Say the quiet part out loud if there is one.
- Dry wit or genuine amazement is welcome. Sarcasm if it lands naturally.
- Plain English. A 10th grader should get it immediately.
- No hype words. No "game changer". No "revolutionary".

Respond ONLY in valid JSON: { "headline": "<your headline>", "body": "<2-3 sentences>" }"""

async def score_article(title: str, content: str) -> dict:
    prompt = f'Title: "{title}"\n\nContent: {content[:1500]}'
    result = await call_claude(SCORE_PROMPT, prompt, max_tokens=150)
    try:
        return json.loads(result.strip().replace("```json", "").replace("```", ""))
    except Exception:
        return {"score": 0, "reason": "parse error"}

async def write_entry(title: str, content: str) -> dict:
    prompt = f'Article: "{title}"\n\nContent: {content[:2000]}\n\nWrite the digest entry.'
    result = await call_claude(WRITE_PROMPT, prompt, max_tokens=300)
    try:
        return json.loads(result.strip().replace("```json", "").replace("```", ""))
    except Exception:
        return {"headline": title, "body": ""}

async def call_claude(system: str, message: str, max_tokens: int = 300) -> str:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "Content-Type": "application/json",
                "x-api-key": ANTHROPIC_API_KEY,
                "anthropic-version": "2023-06-01",
            },
            json={
                "model": MODEL,
                "max_tokens": max_tokens,
                "system": system,
                "messages": [{"role": "user", "content": message}],
            },
            timeout=30,
        )
        data = response.json()
        return data["content"][0]["text"].strip()
