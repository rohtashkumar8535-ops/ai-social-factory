import asyncio
from pathlib import Path
import edge_tts


def _format_srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    hours = ms // 3_600_000
    ms %= 3_600_000
    minutes = ms // 60_000
    ms %= 60_000
    secs = ms // 1_000
    millis = ms % 1_000
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


async def _synthesize_async(
    text: str,
    audio_path: str,
    srt_path: str,
    voice: str = "hi-IN-MadhurNeural",
    rate: str = "+5%",
) -> None:
    Path(audio_path).parent.mkdir(parents=True, exist_ok=True)
    Path(srt_path).parent.mkdir(parents=True, exist_ok=True)

    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    word_events: list[tuple[float, float, str]] = []

    with open(audio_path, "wb") as audio_file:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_file.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / 10_000_000.0
                dur = chunk["duration"] / 10_000_000.0
                word_events.append((start, start + dur, chunk["text"]))

    # Group words into short 4-5 word subtitle chunks for clean vertical readability
    srt_lines: list[str] = []
    chunk_size = 5
    idx = 1
    for i in range(0, len(word_events), chunk_size):
        group = word_events[i : i + chunk_size]
        if not group:
            continue
        start_t = group[0][0]
        end_t = group[-1][1]
        caption = " ".join(w[2] for w in group).strip()
        if not caption:
            continue
        srt_lines.append(
            f"{idx}\n{_format_srt_time(start_t)} --> {_format_srt_time(end_t)}\n{caption}\n"
        )
        idx += 1

    with open(srt_path, "w", encoding="utf-8") as srt_file:
        srt_file.write("\n".join(srt_lines))


def generate_voice_and_subtitles(
    text: str,
    audio_path: str = "output/voiceover.mp3",
    srt_path: str = "output/captions.srt",
    voice: str = "hi-IN-MadhurNeural",
) -> dict:
    asyncio.run(_synthesize_async(text=text, audio_path=audio_path, srt_path=srt_path, voice=voice))
    return {"audio_path": audio_path, "srt_path": srt_path}


if __name__ == "__main__":
    res = generate_voice_and_subtitles("नमस्ते दोस्तों, आज हम एक ऐसी रहस्यमयी जगह के बारे में जानेंगे जो सदियों से लोगों को हैरान कर रही है।")
    print(res)
  
