# Golf Documentary Project

One command turns a topic into a finished YouTube video: script, cloned-voice voiceover, matching stock images, PGA Network logo and subscribe CTA.

```powershell
python make_video.py "Tiger Woods shocking retirement news"
```

The result lands in `runs/<date>-<topic>/`: `script.md`, `script.json`, `voiceover.mp3`, `images/` and the final `.mp4`.

## Setup (once)

1. Install Python 3 and FFmpeg (both must be on PATH).
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill in:
   - `ANTHROPIC_API_KEY` for writing the script (console.anthropic.com)
   - `LUMENON_API_KEY` and `LUMENON_VOICE_ID` for the voiceover (lumenon.ai)
   - `PEXELS_API_KEY` for images (free at pexels.com/api)

## Options

| Option | What it does |
|---|---|
| `--words 3000` | Script length. About 140 words per minute, so 3000 words is about 21 minutes. |
| `--res 1920x1080` | Render in 1080p (faster). Default is 4K `3840x2160`. |
| `--no-voice` | Skip the voiceover (no Lumenon credits used); video gets a silent track. |
| `--script runs/.../script.json` | Reuse a script from an earlier run instead of writing a new one. |

## Credits

A 21-minute voiceover is about 18,000 characters, roughly 13,000 Lumenon credits. The script prints the exact cost before it starts.

## Files

- `make_video.py` - the whole pipeline
- `script_prompt.md` - the writing formula the script follows (edit to change the style)
- `logo.webp`, `cta_lower_third.png` - channel logo and green-screen subscribe CTA
- `examples/` - an earlier finished script
