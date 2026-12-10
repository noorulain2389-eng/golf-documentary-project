import subprocess, sys
from pathlib import Path

BASE   = Path(__file__).parent
OUT    = BASE / "output"
ASSETS = BASE / "assets"

raw    = OUT / "raw_video.mp4"
audio  = OUT / "silent.aac"
logo   = ASSETS / "logo_300.png"
cta    = ASSETS / "cta_scaled.png"
final  = OUT / "phil_mickelson_divorce_documentary.mp4"

print("Applying logo + CTA overlay...")
print(f"Input:  {raw} ({raw.stat().st_size/1024/1024:.1f} MB)")

cmd = [
    "ffmpeg", "-y",
    "-i", str(raw),
    "-i", str(audio),
    "-i", str(logo),
    "-i", str(cta),
    "-filter_complex",
    "[0][2]overlay=W-300-50:50:format=auto[tmp];"
    "[3]format=rgba,colorkey=0x00BF63:0.3:0.1[cta];"
    "[tmp][cta]overlay=0:0:enable='between(t,60,85)'[vout]",
    "-map", "[vout]",
    "-map", "1:a",
    "-c:v", "libx264", "-preset", "fast", "-crf", "16",
    "-c:a", "aac", "-b:a", "192k",
    "-pix_fmt", "yuv420p",
    "-movflags", "+faststart",
    str(final)
]

result = subprocess.run(cmd, capture_output=False)
if result.returncode == 0:
    size_mb = final.stat().st_size / 1024 / 1024
    print(f"\nDONE: {final}")
    print(f"Size: {size_mb:.1f} MB")
else:
    print(f"FFmpeg failed with code {result.returncode}", file=sys.stderr)
    sys.exit(1)
