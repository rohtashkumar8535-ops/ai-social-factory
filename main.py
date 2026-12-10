import json
from pathlib import Path

from agents.trend_agent import pick_content_topic
from agents.script_agent import generate_video_script
from agents.visual_agent import generate_scene_images
from agents.voice_subtitle_agent import generate_voice_and_subtitles
from agents.video_editor_agent import render_vertical_video


def run_pipeline(niche: str = "Rochak Tathya, Mystery aur History") -> dict:
    Path("output").mkdir(parents=True, exist_ok=True)

    print("1/5 Picking topic...")
    topic = pick_content_topic(niche=niche)

    print("2/5 Generating Hindi script & scene prompts...")
    script_data = generate_video_script(topic)

    print("3/5 Generating vertical scene visuals...")
    scenes_with_images = generate_scene_images(script_data.get("scenes", []))

    print("4/5 Generating Hindi voiceover & subtitles...")
    narration = script_data.get("full_narration_hindi", "")
    voice_out = generate_voice_and_subtitles(
        text=narration,
        audio_path="output/voiceover.mp3",
        srt_path="output/captions.srt",
    )

    print("5/5 Rendering final 9:16 MP4 video...")
    video_path = render_vertical_video(
        scenes=scenes_with_images,
        audio_path=voice_out["audio_path"],
        output_video_path="output/final_short.mp4",
    )

    package = {
        "topic": topic,
        "script": script_data,
        "voice": voice_out,
        "video_path": video_path,
    }
    package_file = Path("output/content_package.json")
    with open(package_file, "w", encoding="utf-8") as f:
        json.dump(package, f, ensure_ascii=False, indent=2)

    print(f"Done! Video saved at: {video_path}")
    return package


if __name__ == "__main__":
    run_pipeline()
