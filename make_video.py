"""
One command: topic -> script -> voiceover -> images -> finished video.

    python make_video.py "Tiger Woods shocking announcement"

Options:
    --words 3000        script length (about 140 words per minute; 3000 = ~21 min)
    --res 1920x1080     output size (default 3840x2160)
    --script FILE       skip script writing and use this script (.json from an earlier run)
    --no-voice          skip Lumenon (silent video, saves credits)
"""
import argparse, json, os, re, subprocess, sys, time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / "runs"
UA = {"User-Agent": "golf-doc-maker/1.0"}


def load_env():
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def need(name):
    val = os.environ.get(name)
    if not val:
        sys.exit(f"Missing {name}. Put it in .env (see .env.example).")
    return val


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "video"


# ---------------------------------------------------------------- 1. script
def write_script(topic, words, out_json):
    key = need("ANTHROPIC_API_KEY")
    model = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")
    guide = (ROOT / "script_prompt.md").read_text(encoding="utf-8")
    scenes = max(20, words // 42)
    prompt = (
        f"{guide}\n\n---\nTOPIC: {topic}\nTARGET LENGTH: {words} words of narration.\n\n"
        f"Return ONLY a JSON object, no markdown fence, with this shape:\n"
        '{"title": "...", "sections": [{"narration": "...", "image_query": "..."}]}\n'
        f"Use about {scenes} sections. Each narration is 1-4 sentences of spoken text "
        "(no labels, no stage directions). image_query is a short stock-photo search "
        "(3-6 words) showing what that narration is about, e.g. 'golfer swinging driver sunset'. "
        "Never repeat the same image_query."
    )
    print(f"[1/4] Writing script with {model} ...")
    r = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
        json={"model": model, "max_tokens": 32000, "messages": [{"role": "user", "content": prompt}]},
        timeout=900,
    )
    if r.status_code != 200:
        sys.exit(f"Claude API error {r.status_code}: {r.text[:500]}")
    text = "".join(b.get("text", "") for b in r.json()["content"])
    text = text[text.find("{"): text.rfind("}") + 1]
    data = json.loads(text)
    out_json.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    narration = "\n\n".join(s["narration"] for s in data["sections"])
    out_json.with_suffix(".md").write_text(f"# {data['title']}\n\n{narration}\n", encoding="utf-8")
    print(f"      {len(narration.split())} words, {len(data['sections'])} sections")
    return data


# ---------------------------------------------------------------- 2. voice
LUMENON = "https://lumenon.ai/api"


def make_voice(text, out_mp3, title):
    key = need("LUMENON_API_KEY")
    voice = need("LUMENON_VOICE_ID")
    hdr = {"Authorization": f"Bearer {key}", **UA}
    est = requests.post(f"{LUMENON}/v1/tts/nova/estimate", headers=hdr, json={"content": text}, timeout=60)
    if est.ok:
        print(f"[2/4] Voiceover will cost about {est.json().get('cost')} Lumenon credits")
    body = {"title": title[:100], "content": text, "voice_asset_id": voice,
            "tts_model": os.environ.get("LUMENON_TTS_MODEL", "nova-2")}
    r = requests.post(f"{LUMENON}/v1/tts/nova", headers=hdr, json=body, timeout=120)
    if r.status_code != 200:
        sys.exit(f"Lumenon error {r.status_code}: {r.text[:300]}  (top up credits at lumenon.ai)")
    task_id = r.json()["id"]
    print(f"      task {task_id} created, waiting ...")
    while True:
        time.sleep(8)
        t = requests.get(f"{LUMENON}/v1/tts/nova/{task_id}", headers=hdr, timeout=60)
        if t.status_code == 429:
            time.sleep(int(t.headers.get("Retry-After", 30)))
            continue
        t.raise_for_status()
        task = t.json()
        print(f"      {task.get('status')} {task.get('process_percentage', 0)}%", end="\r")
        if task.get("status") == "completed":
            break
        if task.get("status") == "failed":
            sys.exit(f"\nVoiceover failed: {task}")
    audio = requests.get(task["result"], headers=UA, timeout=300)
    audio.raise_for_status()
    out_mp3.write_bytes(audio.content)
    print(f"\n      saved {out_mp3.name}")


def audio_seconds(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True)
    return float(out.stdout.strip())


# ---------------------------------------------------------------- 3. images
def get_images(sections, img_dir, w, h):
    key = need("PEXELS_API_KEY")
    img_dir.mkdir(exist_ok=True)
    used = set()
    print(f"[3/4] Downloading {len(sections)} images from Pexels ...")
    for i, s in enumerate(sections):
        out = img_dir / f"scene_{i:03d}.jpg"
        if out.exists():
            continue
        photo = None
        for query in (s["image_query"], " ".join(s["image_query"].split()[:2]) + " golf", "golf course"):
            r = requests.get("https://api.pexels.com/v1/search", headers={"Authorization": key, **UA},
                             params={"query": query, "orientation": "landscape", "per_page": 30}, timeout=30)
            if r.status_code == 429:
                time.sleep(60)
                continue
            photo = next((p for p in r.json().get("photos", []) if p["id"] not in used), None)
            if photo:
                break
        if not photo:
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=0a2810:s={w}x{h}:d=1",
                            "-frames:v", "1", str(out)])
            continue
        used.add(photo["id"])
        raw = requests.get(photo["src"]["original"], headers=UA, timeout=120).content
        tmp = img_dir / f"tmp_{i:03d}.jpg"
        tmp.write_bytes(raw)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-vf",
                        f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
                        "-q:v", "2", str(out)])
        tmp.unlink(missing_ok=True)
        print(f"      {i + 1}/{len(sections)} {s['image_query']}", end="\r")
    print()


# ---------------------------------------------------------------- 4. video
def render(sections, img_dir, audio, total, out_mp4, w, h):
    print(f"[4/4] Rendering {total / 60:.1f} min video at {w}x{h} ...")
    chars = [max(1, len(s["narration"])) for s in sections]
    durs = [total * c / sum(chars) for c in chars]
    img_dir = img_dir.resolve()
    concat = img_dir / "concat.txt"
    with open(concat, "w", encoding="utf-8") as f:
        for i, d in enumerate(durs):
            f.write(f"file '{(img_dir / f'scene_{i:03d}.jpg').as_posix()}'\nduration {d:.3f}\n")
        f.write(f"file '{(img_dir / f'scene_{len(durs) - 1:03d}.jpg').as_posix()}'\n")

    logo_w = w // 13
    cta_start = float(os.environ.get("CTA_START", 60))
    inputs = ["-f", "concat", "-safe", "0", "-i", str(concat)]
    if audio:
        inputs += ["-i", str(audio)]
    else:
        inputs += ["-f", "lavfi", "-t", str(total), "-i", "anullsrc=r=44100:cl=stereo"]
    inputs += ["-i", str(ROOT / "logo.webp"), "-loop", "1", "-i", str(ROOT / "cta_lower_third.png")]
    graph = (
        f"[0]scale={w}:{h},setsar=1,fps=30[bg];"
        f"[2]scale={logo_w}:-1[logo];"
        f"[3]scale={w}:-1,format=rgba,colorkey=0x00FF00:0.3:0.1[cta];"
        f"[bg][logo]overlay=W-w-{w // 75}:{w // 75}[v1];"
        f"[v1][cta]overlay=0:H-h:shortest=1:enable='between(t,{cta_start},{cta_start + 20})'[v]"
    )
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-stats", *inputs,
           "-filter_complex", graph, "-map", "[v]", "-map", "1:a",
           "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", "-movflags", "+faststart", str(out_mp4)]
    subprocess.run(cmd, check=True)


def main():
    p = argparse.ArgumentParser(description="Topic to finished golf documentary video")
    p.add_argument("topic")
    p.add_argument("--words", type=int, default=3000)
    p.add_argument("--res", default="3840x2160")
    p.add_argument("--script")
    p.add_argument("--no-voice", action="store_true")
    a = p.parse_args()
    load_env()
    w, h = (int(x) for x in a.res.lower().split("x"))

    run = RUNS / f"{time.strftime('%Y%m%d-%H%M')}-{slugify(a.topic)}"
    run.mkdir(parents=True, exist_ok=True)
    print(f"Output folder: {run}")

    data = json.loads(Path(a.script).read_text(encoding="utf-8")) if a.script \
        else write_script(a.topic, a.words, run / "script.json")
    sections = data["sections"]
    narration = "\n\n".join(s["narration"] for s in sections)

    voice = None
    if a.no_voice:
        total = len(narration.split()) / 140 * 60
    else:
        voice = run / "voiceover.mp3"
        make_voice(narration, voice, data.get("title", a.topic))
        total = audio_seconds(voice)

    get_images(sections, run / "images", w, h)
    out = run / f"{slugify(data.get('title', a.topic))}.mp4"
    render(sections, run / "images", voice, total, out, w, h)
    print(f"\nDONE: {out}")


if __name__ == "__main__":
    main()
