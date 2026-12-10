import os
import json
import xml.etree.ElementTree as ET
import requests
from google import genai


def fetch_india_news_headlines(limit: int = 8) -> list[str]:
    url = "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en"
    headlines: list[str] = []
    try:
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        root = ET.fromstring(resp.content)
        for item in root.findall(".//item")[:limit]:
            title_el = item.find("title")
            if title_el is not None and title_el.text:
                headlines.append(title_el.text.strip())
    except Exception as exc:
        print(f"[trend_agent] Warning: Could not fetch RSS headlines: {exc}")
    return headlines


def pick_content_topic(niche: str = "Funny Hindi Story, Comedy aur Trending Masti") -> dict:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is missing.")

    headlines = fetch_india_news_headlines()
    client = genai.Client(api_key=api_key)

    prompt = f"""
You are a creative short-video strategist for an Indian Hindi/Hinglish Reels & Shorts channel.
Niche: {niche}
Style goal: Lighthearted, funny, relatable Indian humor and playful storytelling (never harmful, abusive, or defamatory).
Recent India headlines for trend context (use only if funny/relevant, otherwise create a funny relatable story):
{json.dumps(headlines, ensure_ascii=False)}

Return ONLY valid JSON with these exact keys:
{{
  "mode": "trending_or_funny_story",
  "topic_title_hindi": "Catchy funny Hindi title",
  "core_fact_or_story": "2-3 sentence funny relatable situation",
  "target_duration_sec": 38
}}
"""
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    raw = (response.text or "").strip()
    if raw.startswith("```"):
        raw = raw.split("```", 2)[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip().rstrip("`").strip()

    data = json.loads(raw)
    data["source_headlines_count"] = len(headlines)
    return data


if __name__ == "__main__":
    print(json.dumps(pick_content_topic(), ensure_ascii=False, indent=2))
    
