"""
Full documentary builder: downloads images, renders with FFmpeg.
Run: python build_video.py
"""
import os, sys, json, time, hashlib, subprocess
from pathlib import Path
import requests

BASE   = Path(__file__).parent
IMGS   = BASE / "images"
ASSETS = BASE / "assets"
OUT    = BASE / "output"
IMGS.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

# ------------------------------------------------------------------
# Scene list: (scene_idx, pexels_photo_id, duration_seconds, label)
# IDs collected from Pexels search pages - all free for use.
# ------------------------------------------------------------------
SCENES = [
    # INTRO
    (0,  "8454466",  18, "INTRO - Golf Tournament Crowd"),
    (1,  "7875991",  18, "Divorce Document Held"),
    (2,  "6077328",  18, "Legal Gavel Not Guilty Document"),
    (3,  "36818362", 18, "Golfer Swinging Green Course"),
    (4,  "54123",    18, "Golf Ball Near Hole"),
    (5,  "29026417", 18, "Golfer Crouching on Course"),
    (6,  "6077381",  18, "Legal Documents Table"),
    (7,  "32401756", 18, "Scenic Golf Course Path"),
    # SECTION 1 - THE FILING
    (8,  "7876037",  18, "Person Signing Divorce Decree"),
    (9,  "7876038",  18, "Divorce Document Close Up"),
    (10, "6573667",  18, "Golf Carts Under Trees"),
    (11, "4475691",  18, "Golfers on Course Cloudy Sky"),
    (12, "7876002",  18, "Legal Document Signing"),
    (13, "7876049",  18, "Court Document Paperwork"),
    (14, "36494151", 18, "Golf Fairway Green"),
    (15, "6572957",  18, "Golf Swing Action Shot"),
    (16, "7876000",  18, "Legal Form Document"),
    (17, "9207754",  18, "Golf Iron Club Swing"),
    (18, "7876050",  18, "Court Papers Official"),
    (19, "6077325",  18, "Legal Papers Stack"),
    # SECTION 2 - 36 YEARS
    (20, "15019326", 18, "Golf Course Fairway Aerial"),
    (21, "27309420", 18, "Groundskeeper Golf Maintenance"),
    (22, "7876042",  18, "Legal Document Couple"),
    (23, "7876039",  18, "Signing Document Close Up"),
    (24, "5668802",  18, "Law Book Gavel Justice"),
    (25, "34817070", 18, "Legal Document Office"),
    (26, "9736758",  18, "Golf Course Tee Box Sunrise"),
    (27, "32731086", 18, "Golf Green Flag Hole"),
    (28, "7841834",  18, "Court Building Legal"),
    (29, "37120275", 18, "Golf Tournament Action"),
    (30, "7876053",  18, "Divorce Papers Stack"),
    (31, "6077447",  18, "Law Document Pages"),
    # SECTION 3 - LIV PRICE
    (32, "32401758", 18, "Golf Course Winding Green"),
    (33, "31633166", 18, "Golf Cart Path Sunny"),
    (34, "33904920", 18, "Golf Clubhouse Building"),
    (35, "9207240",  18, "Golf Iron Shot Fairway"),
    (36, "5044362",  18, "Golf Course Sunset Aerial"),
    (37, "15019325", 18, "Golf Hole Flag Green"),
    (38, "7876051",  18, "Legal Document Signing Final"),
    (39, "7876093",  18, "Court Document Official"),
    (40, "7876045",  18, "Legal Form Paperwork"),
    (41, "6077190",  18, "Legal Papers Desk"),
    # SECTION 4 - INSIDER TRADING
    (42, "8731036",  18, "Financial Document Business"),
    (43, "9858904",  18, "Court Document Signed"),
    (44, "164250",   18, "Golf Course Classic"),
    (45, "32330142", 18, "Golf Fairway Lush"),
    (46, "32410332", 18, "Golf Course Green Rolling"),
    (47, "32404187", 18, "Golf Hole Flag Close"),
    (48, "8796519",  18, "Golf Grass Fairway"),
    (49, "5044279",  18, "Golf Course Aerial Sunset"),
    (50, "12586166", 18, "Golf Course Water Hazard"),
    (51, "12748756", 18, "Golf Course Trees Fairway"),
    # SECTION 5 - RETURN
    (52, "28907789", 18, "Golf Course Natural Light"),
    (53, "6572975",  18, "Golf Swing Follow Through"),
    (54, "35048314", 18, "Golf Tournament Gallery"),
    (55, "39659351", 18, "Golfer Walking Course"),
    (56, "35376216", 18, "Golf Tournament Crowd Action"),
    (57, "15863470", 18, "Golfer Putting Green"),
    (58, "39451004", 18, "Golf Iron Shot Closeup"),
    (59, "37757641", 18, "Golf Driving Range Practice"),
    (60, "32031151", 18, "Golf Course Panoramic"),
    (61, "40300794", 18, "Golf Fairway Afternoon"),
    # SECTION 6 - CHILDREN
    (62, "30752230", 18, "Golf Course Peaceful"),
    (63, "5644641",  18, "Golf Putting Concentration"),
    (64, "20739710", 18, "Golf Course Trees"),
    (65, "32031148", 18, "Golf Hole Aerial"),
    (66, "9207390",  18, "Golf Swing Backswing"),
    (67, "6370064",  18, "Golf Course Dawn"),
    (68, "30752228", 18, "Golf Sunrise Course"),
    (69, "7876040",  18, "Legal Document Final"),
    (70, "15877103", 18, "Golf Ball Green Grass"),
    # SECTION 7 - WHAT PHIL SAID
    (71, "24709272", 18, "Golf Putt Short Range"),
    (72, "38890584", 18, "Golfer Celebrating Shot"),
]

TOTAL_DURATION = sum(d for _, _, d, _ in SCENES)  # seconds

used_hashes = set()

def download_image(photo_id, out_path):
    """Download a Pexels photo by ID using its direct CDN URL."""
    # Pexels CDN direct URL (no API key required for direct access)
    url = f"https://images.pexels.com/photos/{photo_id}/pexels-photo-{photo_id}.jpeg?cs=srgb&fm=jpg&w=1920&h=1080&fit=crop"
    try:
        r = requests.get(url, headers=HEADERS, timeout=20)
        if r.status_code == 200 and len(r.content) > 10000:
            h = hashlib.md5(r.content).hexdigest()
            if h in used_hashes:
                print(f"  DUPLICATE skipped: {photo_id}")
                return False
            with open(out_path, "wb") as f:
                f.write(r.content)
            used_hashes.add(h)
            return True
        print(f"  HTTP {r.status_code} for {photo_id}")
    except Exception as e:
        print(f"  Error {photo_id}: {e}")
    return False

def ensure_landscape(img_path):
    """Crop/resize to 3840x2160 using FFmpeg (no Pillow needed)."""
    tmp = str(img_path) + ".tmp.jpg"
    cmd = [
        "ffmpeg", "-y", "-i", str(img_path),
        "-vf", "scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160",
        "-q:v", "2", tmp
    ]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode == 0:
        os.replace(tmp, str(img_path))

def step1_download():
    print(f"\n=== STEP 1: Downloading {len(SCENES)} scene images ===")
    failed = []
    for idx, photo_id, dur, label in SCENES:
        out = IMGS / f"scene_{idx:03d}.jpg"
        if out.exists() and out.stat().st_size > 50000:
            print(f"  CACHED {idx:03d}: {label}")
            continue
        print(f"  Downloading {idx:03d}: {label} (ID:{photo_id})")
        ok = download_image(photo_id, out)
        if ok:
            ensure_landscape(out)
        else:
            failed.append((idx, photo_id, label))
        time.sleep(0.3)

    if failed:
        print(f"\n  {len(failed)} images failed — using gradient fallback")
        for idx, _, label in failed:
            make_gradient_fallback(idx, label)
    print(f"  Download complete")

def make_gradient_fallback(idx, label):
    """Create a dark green gradient fallback using FFmpeg."""
    out = IMGS / f"scene_{idx:03d}.jpg"
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", "color=c=0a2810:s=3840x2160:d=1",
        "-frames:v", "1", "-q:v", "5", str(out)
    ]
    subprocess.run(cmd, capture_output=True)

def step2_make_silent_audio():
    print("\n=== STEP 2: Creating silent audio track ===")
    silent = OUT / "silent.aac"
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo",
        "-t", str(TOTAL_DURATION),
        "-c:a", "aac", "-b:a", "192k",
        str(silent)
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    print(f"  Silent audio: {TOTAL_DURATION}s")
    return silent

def step3_prepare_logo_cta():
    print("\n=== STEP 3: Preparing logo + CTA overlays via FFmpeg ===")
    logo_src = ASSETS / "logo.webp"
    cta_src  = ASSETS / "cta_lower_third.png"
    logo_out = ASSETS / "logo_300.png"
    cta_out  = ASSETS / "cta_scaled.png"

    # Convert logo webp -> png, resize to 300x300, preserve alpha
    subprocess.run([
        "ffmpeg", "-y", "-i", str(logo_src),
        "-vf", "scale=300:300:force_original_aspect_ratio=decrease,pad=300:300:(ow-iw)/2:(oh-ih)/2:color=0x00000000",
        str(logo_out)
    ], capture_output=True)
    print(f"  Logo prepared: {logo_out}")

    # Scale CTA lower-third to 3840 wide
    subprocess.run([
        "ffmpeg", "-y", "-i", str(cta_src),
        "-vf", "scale=3840:-1",
        str(cta_out)
    ], capture_output=True)
    print(f"  CTA prepared: {cta_out}")
    return logo_out, cta_out

def step4_build_video(audio_path, logo_path, cta_path):
    print("\n=== STEP 4: Building video with FFmpeg ===")

    # Build a concat file for all scenes
    concat_file = OUT / "concat.txt"
    with open(concat_file, "w") as f:
        for idx, _, dur, _ in SCENES:
            img = IMGS / f"scene_{idx:03d}.jpg"
            f.write(f"file '{img.as_posix()}'\n")
            f.write(f"duration {dur}\n")
        # Repeat last frame
        last_img = IMGS / f"scene_{SCENES[-1][0]:03d}.jpg"
        f.write(f"file '{last_img.as_posix()}'\n")

    raw_video = OUT / "raw_video.mp4"
    final_out = OUT / "phil_mickelson_divorce_documentary.mp4"

    # Step A: image sequence to raw video (no audio yet)
    print("  Rendering image slideshow...")
    cmd_a = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_file),
        "-vf", "scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,setsar=1",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", "30",
        str(raw_video)
    ]
    result = subprocess.run(cmd_a, capture_output=False, timeout=1800)

    # Step B: overlay logo top-left + CTA at subscribe mention (scene 7 ≈ 42s) + audio
    print("  Adding logo, CTA overlay and audio...")
    cta_start  = 35   # seconds - when subscribe CTA appears
    cta_end    = 55
    logo_w = 300

    cmd_b = [
        "ffmpeg", "-y",
        "-i", str(raw_video),
        "-i", str(audio_path),
        "-i", str(logo_path),
        "-i", str(cta_path),
        "-filter_complex", (
            f"[0][2]overlay=W-{logo_w}-50:50:format=auto[tmp];"
            "[3]format=rgba,colorkey=0x00BF63:0.3:0.1[cta];"
            f"[tmp][cta]overlay=0:0:enable='between(t,{cta_start},{cta_end})'[vout]"
        ),
        "-map", "[vout]",
        "-map", "1:a",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(final_out)
    ]
    subprocess.run(cmd_b, check=True, capture_output=False, timeout=7200)

    size_mb = final_out.stat().st_size / 1024 / 1024
    print(f"\n  DONE: {final_out}")
    print(f"  Size: {size_mb:.1f} MB | Duration: {TOTAL_DURATION}s ({TOTAL_DURATION/60:.1f} min)")
    return final_out

def step5_add_real_audio(final_no_audio, voiceover_path):
    """Call this once voiceover is downloaded from Lumenon."""
    final_with_audio = OUT / "phil_mickelson_divorce_FINAL_with_voiceover.mp4"
    cmd = [
        "ffmpeg", "-y",
        "-i", str(final_no_audio),
        "-i", str(voiceover_path),
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(final_with_audio)
    ]
    subprocess.run(cmd, check=True)
    print(f"Final with voiceover: {final_with_audio}")
    return final_with_audio

if __name__ == "__main__":
    print("=== Phil Mickelson Documentary Builder ===")
    step1_download()
    audio  = step2_make_silent_audio()
    logo, cta = step3_prepare_logo_cta()
    final  = step4_build_video(audio, logo, cta)
    print(f"\n VIDEO READY: {final}")
    print("  NOTE: Silent audio track used. Add voiceover via step5_add_real_audio() once Lumenon credits are topped up.")
