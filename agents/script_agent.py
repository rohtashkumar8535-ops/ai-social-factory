import os
import json
from google import genai


def generate_video_script(topic_data: dict) -> dict:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is missing.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are a funny Hindi/Hinglish comedy scriptwriter and cartoon scene planner for 9:16 vertical Reels/Shorts.
Topic info:
{json.dumps(topic_data, ensure_ascii=False)}

Rules:
- Language: Natural, punchy spoken Hindi (Devanagari script) with light comedic timing.
- Hook: First 1-2 sentences must grab attention immediately with humor or twist.
- Length: Around 85-115 Hindi words (~32-42 seconds).
- Scenes: Provide 4 or 5 scenes. Each scene must have an "image_prompt" describing a colorful funny 2D cartoon illustration with exaggerated expressions and bright comedy mood (original characters only, no copyrighted names).

Return ONLY valid JSON with this exact structure:
{{
  "hook_line": "...",
  "full_narration_hindi": "...",
  "scenes": [
    {{
      "scene_number": 1,
      "duration_sec": 8,
      "narration_part": "...",
      "image_prompt": "Funny 2D cartoon illustration, expressive character, bright vibrant colors, vertical 9:16 composition, ..."
    }}
  ],
  "youtube_title": "...",
  "youtube_description": "...",
  "instagram_caption": "...",
  "facebook_caption": "...",
  "hashtags": ["#ComedyReels", "#HindiFunny", "#DesiHumor"]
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

    return json.loads(raw)


if __name__ == "__main__":
    sample = {
        "mode": "funny_story",
        "topic_title_hindi": "जब दोस्त ने बोला 2 मिनट में पहुंच रहा हूँ",
        "core_fact_or_story": "Friend says 2 minutes away while still in bed, leading to a funny wait.",
        "target_duration_sec": 38,
    }
    print(json.dumps(generate_video_script(sample), ensure_ascii=False, indent=2))
    
