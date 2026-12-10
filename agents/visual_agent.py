import urllib.parse
from pathlib import Path
import requests
from PIL import Image, ImageDraw


def _create_fallback_vertical_image(out_path: Path, scene_num: int, prompt_text: str) -> None:
    img = Image.new("RGB", (1080, 1920), color=(32, 24, 64))
    draw = ImageDraw.Draw(img)
    draw.rectangle([60, 60, 1020, 1860], outline=(255, 204, 0), width=8)
    draw.text((120, 880), f"Funny Scene {scene_num}", fill=(255, 255, 255))
    draw.text((120, 940), prompt_text[:80], fill=(255, 230, 150))
    img.save(out_path, format="JPEG", quality=90)


def generate_scene_images(scenes: list[dict], out_dir: str = "output/scenes") -> list[dict]:
    target_dir = Path(out_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    updated_scenes: list[dict] = []
    for idx, scene in enumerate(scenes, start=1):
        prompt = scene.get("image_prompt", "Funny 2D cartoon illustration, expressive character")
        full_prompt = (
            f"{prompt}, playful comedy cartoon art style, expressive face, vibrant colors, "
            f"vertical 9:16 framing, no text overlay"
        )
        encoded = urllib.parse.quote(full_prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded}?width=1080&height=1920&nologo=true&seed={idx * 202}"

        img_path = target_dir / f"scene_{idx:02d}.jpg"
        try:
            resp = requests.get(url, timeout=60)
            resp.raise_for_status()
            if len(resp.content) < 5000:
                raise ValueError("Image response too small")
            with open(img_path, "wb") as f:
                f.write(resp.content)

            with Image.open(img_path) as im:
                im_rgb = im.convert("RGB").resize((1080, 1920))
                im_rgb.save(img_path, format="JPEG", quality=90)
        except Exception as exc:
            print(f"[visual_agent] Scene {idx} fallback used due to: {exc}")
            _create_fallback_vertical_image(img_path, idx, prompt)

        scene_copy = dict(scene)
        scene_copy["image_path"] = str(img_path)
        updated_scenes.append(scene_copy)

    return updated_scenes


if __name__ == "__main__":
    sample_scenes = [
        {"scene_number": 1, "duration_sec": 8, "image_prompt": "Funny cartoon friend waking up late with shocked face"}
    ]
    print(generate_scene_images(sample_scenes))
