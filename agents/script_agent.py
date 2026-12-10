import os
import json
from google import genai


def generate_video_script(topic_data: dict) -> dict:
    """Generate a 35-50s Hindi voiceover script, 4-5 scene prompts, and metadata."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is missing.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are a viral Hindi/Hinglish scriptwriter and visual director for 9:16 vertical Shorts/Reels.
Topic info:
{json.dumps(topic_data, ensure_ascii=False)}

Rules:
- Language: Natural spoken Hindi (Devanagari script for voiceover so Hindi TTS pronounces words cleanly).
- Hook: First 1-2 sentences must create instant curiosity.
- Length: Around 95-125 Hindi words (fits ~38-48 seconds spoken at normal pace).
- Factuality: Keep strictly accurate and non-misleading.
- Scenes: Provide 4 or 5 scenes. Each scene must have a detailed English image prompt in a consistent cinematic illustration / 2D digital art style (no copyrighted character names).

Return ONLY valid JSON with this exact structure:
{{
  "hook_line": "...",
  "full_narration_hindi": "...",
  "scenes": [
    {{
      "scene_number": 1,
      "duration_sec": 9,
      "narration_part": "...",
      "image_prompt": "Vertical 9:16 cinematic digital illustration, ..."
    }}
  ],
  "youtube_title": "...",
  "youtube_description": "...",
  "instagram_caption": "...",
  "facebook_caption": "...",
  "hashtags": ["#RochakTathya", "#HindiFacts", "#Shorts"]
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
        "mode": "evergreen",
        "topic_title_hindi": "प्राचीन भारत की अनोखी बावड़ियां",
        "core_fact_or_story": "Stepwells in Rajasthan and Gujarat stored water and cooled surrounding air naturally.",
        "target_duration_sec": 42,
    }
    print(json.dumps(generate_video_script(sample), ensure_ascii=False, indent=2))
  
