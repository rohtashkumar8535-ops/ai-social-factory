import subprocess
from pathlib import Path


def _run_cmd(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg command failed:\nCMD: {' '.join(cmd)}\nSTDERR: {proc.stderr}")


def render_vertical_video(
    scenes: list[dict],
    audio_path: str = "output/voiceover.mp3",
    output_video_path: str = "output/final_short.mp4",
) -> str:
    """Create a 1080x1920 vertical video from scene images and Hindi voiceover using FFmpeg."""
    if not scenes:
        raise ValueError("No scenes provided to video_editor_agent.")

    temp_dir = Path("output/clips")
    temp_dir.mkdir(parents=True, exist_ok=True)
    Path(output_video_path).parent.mkdir(parents=True, exist_ok=True)

    clip_paths: list[Path] = []
    fps = 25

    for i, scene in enumerate(scenes, start=1):
        img_path = scene["image_path"]
        dur = max(3, int(scene.get("duration_sec", 8)))
        total_frames = dur * fps
        clip_path = temp_dir / f"clip_{i:02d}.mp4"

        # Subtle Ken Burns slow zoom-in on 1080x1920 vertical canvas
        vf_filter = (
            f"scale=1080:1920,"
            f"zoompan=z='min(zoom+0.0008,1.12)':d={total_frames}:s=1080x1920:fps={fps},"
            f"format=yuv420p"
        )
        cmd = [
            "ffmpeg", "-y",
            "-loop", "1", "-i", img_path,
            "-vf", vf_filter,
            "-t", str(dur),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-an",
            str(clip_path),
        ]
        _run_cmd(cmd)
        clip_paths.append(clip_path)

    concat_list_path = temp_dir / "concat.txt"
    with open(concat_list_path, "w", encoding="utf-8") as f:
        for cp in clip_paths:
            f.write(f"file '{cp.resolve()}'\n")

    merged_video = temp_dir / "merged_silent.mp4"
    _run_cmd([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_list_path),
        "-c:v", "copy",
        str(merged_video),
    ])

    # Mux video with Hindi voiceover; if audio is shorter/longer, adjust cleanly
    _run_cmd([
        "ffmpeg", "-y",
        "-i", str(merged_video),
        "-i", audio_path,
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest",
        output_video_path,
    ])

    return output_video_path


if __name__ == "__main__":
    print("video_editor_agent.py ready.")
