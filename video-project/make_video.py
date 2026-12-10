"""
Topic -> script -> images -> voiceover -> 4K video, in one command.

    python make_video.py "Tiger Woods Shocks Fans With Retirement News"
    python make_video.py "topic" --minutes 15 --no-voice

Keys are read from ../.env (see .env.example): ANTHROPIC_API_KEY, PEXELS_API_KEY, LUMENON_KEY.
"""
import argparse, json, os, re, subprocess, sys, time
from pathlib import Path

import anthropic
import requests

BASE = Path(__file__).parent
ROOT = BASE.parent
ASSETS = BASE / "assets"
WORDS_PER_MIN = 145
MODEL = "claude-opus-5-5"
LUMENON = "https://lumenon.ai/api"
VOICE_ID = "01a1965f-fcb0-7ced-ad69-39d661dfdd3a"  # clone "PGA TOUR in UPROAR 5 Vets LASH"
CTA_START, CTA_END = 60, 85


def load_env():
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "video"


def claude_text(client, system, prompt, schema=None):
    kwargs = {}
    if schema:
        kwargs["output_config"] = {"effort": "high", "format": {"type": "json_schema", "schema": schema}}
    else:
        kwargs["output_config"] = {"effort": "high"}
    with client.beta.messages.stream(
        model=MODEL,
        max_tokens=64000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=system,
        messages=[{"role": "user", "content": prompt}],
        **kwargs,
    ) as stream:
        msg = stream.get_final_message()
    if msg.stop_reason == "refusal":
        sys.exit("Claude declined this topic. Try rewording it.")
    if msg.stop_reason == "max_tokens":
        sys.exit("Claude's output was cut off (max_tokens). Try a shorter --minutes value.")
    return "".join(b.text for b in msg.content if b.type == "text").strip()


SCRIPT_SYSTEM = """You write narration scripts for a faceless golf news/documentary YouTube channel.
Match the style of the reference scripts: a shocking hook, "this is not clickbait", emotional stakes,
a "but look past the headline" pivot, one named mechanism that explains the story, a rehook roughly
every 200 words, open loops that pay off later, cliffhangers before each new section, an ask for the
viewer's opinion, a subscribe call early on, and a final reveal that closes the biggest open loop.

Accuracy rules: only state as fact what is publicly reported. When something is unconfirmed, say so
("reports suggest", "sources close to", "fans are asking"). Never invent quotes, court filings, numbers
or events about real people.

Output plain narration only: no headings, no labels like [REHOOK], no stage directions, no markdown."""


def write_script(client, topic, minutes):
    words = minutes * WORDS_PER_MIN
    refs = (ROOT / "competitor-scripts.md").read_text(encoding="utf-8")
    prompt = (
        f"<reference_scripts>\n{refs}\n</reference_scripts>\n\n"
        f"Write a {minutes}-minute script (about {words} words) for this video title:\n{topic}"
    )
    return claude_text(client, SCRIPT_SYSTEM, prompt)


SCENE_SCHEMA = {
    "type": "object",
    "properties": {
        "scenes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "words": {"type": "integer"},
                    "query": {"type": "string"},
                },
                "required": ["words", "query"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["scenes"],
    "additionalProperties": False,
}


def plan_scenes(client, script):
    total = len(script.split())
    target = max(10, round(total / 42))
    system = "You plan stock-photo visuals for narrated documentary videos."
    prompt = (
        f"Split this narration, in order, into about {target} consecutive scenes of roughly 40 words each. "
        "For each scene give `words` (how many narration words it covers; all scenes must add up to the "
        f"full {total} words) and `query`: a 2-5 word Pexels stock-photo search that matches what the "
        "narration says at that moment (golf course, golfer swing, courtroom, legal documents, family, "
        "money, press conference...). Never put a real person's name in a query. Vary the queries so "
        f"images don't repeat.\n\n<narration>\n{script}\n</narration>"
    )
    scenes = json.loads(claude_text(client, system, prompt, SCENE_SCHEMA))["scenes"]
    return [s for s in scenes if s["words"] > 0]


def pexels_images(scenes, out_dir, key):
    out_dir.mkdir(parents=True, exist_ok=True)
    used, paths = set(), []
    headers = {"Authorization": key}
    for i, scene in enumerate(scenes):
        path = out_dir / f"scene_{i:03d}.jpg"
        paths.append(path)
        if path.exists():
            continue
        photo = None
        for query in (scene["query"], "golf course"):
            r = requests.get(
                "https://api.pexels.com/v1/search",
                headers=headers,
                params={"query": query, "orientation": "landscape", "size": "large", "per_page": 40},
                timeout=30,
            )
            if r.status_code == 429:
                sys.exit("Pexels rate limit reached (200 searches/hour). Run again later; finished images are kept.")
            r.raise_for_status()
            photo = next((p for p in r.json().get("photos", []) if p["id"] not in used), None)
            if photo:
                break
        if not photo:
            sys.exit(f"No Pexels image found for scene {i} ({scene['query']}).")
        used.add(photo["id"])
        img = requests.get(photo["src"]["large2x"], timeout=60)
        img.raise_for_status()
        path.write_bytes(img.content)
        print(f"  image {i + 1}/{len(scenes)}: {scene['query']}")
    return paths


def lumenon_voiceover(script, title, out_path, key):
    headers = {"Authorization": "Bearer " + key, "User-Agent": "golf-doc/1.0", "Content-Type": "application/json"}
    est = requests.post(f"{LUMENON}/v1/tts/nova/estimate", headers=headers, json={"content": script}, timeout=60)
    print(f"  Lumenon estimate: {est.status_code} {est.text[:200]}")
    r = requests.post(
        f"{LUMENON}/v1/tts/nova",
        headers=headers,
        json={"title": title[:100], "content": script, "voice_asset_id": VOICE_ID},
        timeout=120,
    )
    if r.status_code >= 400:
        print(f"  Lumenon refused the job ({r.status_code}): {r.text[:300]}")
        return None
    job = r.json()
    task_id = job.get("id") or job.get("task_id") or (job.get("data") or {}).get("id")
    if not task_id:
        print(f"  Lumenon gave no task id: {r.text[:300]}")
        return None
    while True:
        r = requests.get(f"{LUMENON}/v1/tts/nova/{task_id}", headers=headers, timeout=60)
        if r.status_code == 429:
            time.sleep(int(r.headers.get("Retry-After", 30)))
            continue
        j = r.json()
        status = j.get("status")
        print(f"  voiceover: {status} {j.get('process_percentage', '')}")
        if status == "completed":
            audio = requests.get(j["result"], timeout=600)
            audio.raise_for_status()
            out_path.write_bytes(audio.content)
            return out_path
        if status == "failed":
            print(f"  Lumenon failed: {j.get('error')}")
            return None
        time.sleep(15)


def audio_seconds(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def prepare_overlays():
    logo, cta = ASSETS / "logo_300.png", ASSETS / "cta_scaled.png"
    if not logo.exists():
        subprocess.run(["ffmpeg", "-y", "-i", str(ASSETS / "logo.webp"), "-vf",
                        "scale=300:300:force_original_aspect_ratio=decrease,pad=300:300:(ow-iw)/2:(oh-ih)/2:color=0x00000000",
                        str(logo)], check=True, capture_output=True)
    if not cta.exists():
        subprocess.run(["ffmpeg", "-y", "-i", str(ASSETS / "cta_lower_third.png"), "-vf", "scale=3840:-1",
                        str(cta)], check=True, capture_output=True)
    return logo, cta


def render(images, scenes, audio, total_secs, out_file, work):
    total_words = sum(s["words"] for s in scenes)
    concat = work / "concat.txt"
    with open(concat, "w", encoding="utf-8") as f:
        for img, s in zip(images, scenes):
            f.write(f"file '{img.resolve().as_posix()}'\nduration {total_secs * s['words'] / total_words:.3f}\n")
        f.write(f"file '{images[-1].resolve().as_posix()}'\n")
    logo, cta = prepare_overlays()
    audio_in = ["-i", str(audio)] if audio else ["-f", "lavfi", "-t", f"{total_secs:.2f}", "-i", "anullsrc=r=44100:cl=stereo"]
    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        *audio_in, "-i", str(logo), "-i", str(cta),
        "-filter_complex",
        "[0]scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,setsar=1,fps=30[bg];"
        "[bg][2]overlay=W-350:50[t];"
        "[3]format=rgba,colorkey=0x00BF63:0.3:0.1[cta];"
        f"[t][cta]overlay=0:0:enable='between(t,{CTA_START},{CTA_END})'[v]",
        "-map", "[v]", "-map", "1:a",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-t", f"{total_secs:.2f}", "-movflags", "+faststart",
        str(out_file),
    ]
    subprocess.run(cmd, check=True)


def main():
    p = argparse.ArgumentParser(description="Make a golf documentary video from a topic.")
    p.add_argument("topic", help="Video title / topic")
    p.add_argument("--minutes", type=int, default=21)
    p.add_argument("--no-voice", action="store_true", help="Skip Lumenon and use a silent track")
    args = p.parse_args()

    load_env()
    for key in ("ANTHROPIC_API_KEY", "PEXELS_API_KEY"):
        if not os.environ.get(key):
            sys.exit(f"{key} is missing. Put it in {ROOT / '.env'} (see .env.example).")

    work = ROOT / "videos" / slugify(args.topic)
    work.mkdir(parents=True, exist_ok=True)
    client = anthropic.Anthropic()

    script_file = work / "script.txt"
    if script_file.exists():
        script = script_file.read_text(encoding="utf-8")
        print(f"[1/5] Using existing script ({len(script.split())} words)")
    else:
        print(f"[1/5] Writing {args.minutes}-minute script with Claude...")
        script = write_script(client, args.topic, args.minutes)
        script_file.write_text(script, encoding="utf-8")
        print(f"  {len(script.split())} words -> {script_file}")

    scenes_file = work / "scenes.json"
    if scenes_file.exists():
        scenes = json.loads(scenes_file.read_text(encoding="utf-8"))
        print(f"[2/5] Using existing scene plan ({len(scenes)} scenes)")
    else:
        print("[2/5] Planning scenes...")
        scenes = plan_scenes(client, script)
        scenes_file.write_text(json.dumps(scenes, indent=2), encoding="utf-8")
        print(f"  {len(scenes)} scenes")

    print("[3/5] Downloading images from Pexels...")
    images = pexels_images(scenes, work / "images", os.environ["PEXELS_API_KEY"])

    print("[4/5] Voiceover...")
    voice = work / "voiceover.mp3"
    if not voice.exists():
        voice = None
        if args.no_voice:
            print("  skipped (--no-voice)")
        elif not os.environ.get("LUMENON_KEY"):
            print("  LUMENON_KEY not set, using a silent track")
        else:
            voice = lumenon_voiceover(script, args.topic, work / "voiceover.mp3", os.environ["LUMENON_KEY"])
            if not voice:
                print("  continuing with a silent track")
    total_secs = audio_seconds(voice) if voice else len(script.split()) / WORDS_PER_MIN * 60
    print(f"  length: {total_secs / 60:.1f} min")

    print("[5/5] Rendering 4K video...")
    out_file = work / f"{slugify(args.topic)}.mp4"
    render(images, scenes, voice, total_secs, out_file, work)
    print(f"\nDONE: {out_file}")


if __name__ == "__main__":
    main()
