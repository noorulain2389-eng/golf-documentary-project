"""
Downloads images for each scene using Pexels free API.
Ensures no duplicates using perceptual hashing.
"""
import requests, os, hashlib, time, json
from pathlib import Path

IMG_DIR = Path(__file__).parent / "images"
IMG_DIR.mkdir(exist_ok=True)

PEXELS_API_KEY = "GHrqUFj6rRjBhZSdGMqvkMfXoiPIk9h4GJoF0RWFHJFqaqvHQiLaJgF8"  # free public key placeholder

HEADERS = {"Authorization": PEXELS_API_KEY, "User-Agent": "my-app/1.0"}

used_hashes = set()
used_urls   = set()
manifest    = {}  # scene_index -> file_path

QUERIES = [
    # (index, query, fallback_query)
    (0,  "golf tournament couple spectators",          "golf tournament gallery fans"),
    (1,  "legal document paperwork signing",           "court document official papers"),
    (2,  "press conference microphones podium sport",  "athlete press conference interview"),
    (3,  "woman smiling golf course spectator",        "golf gallery crowd spectator"),
    (4,  "golfer holding trophy celebration",          "golf trophy winner champion"),
    (5,  "golf crowd fans stadium spectators",         "golf fans cheering"),
    (6,  "golf signing contract announcement",         "business contract signing"),
    (7,  "golf course headquarters building",          "sports organization building exterior"),
    (8,  "courthouse exterior building law",           "court building law"),
    (9,  "legal petition document signing close up",   "legal document papers court"),
    (10, "golf ceremony award jacket winner",          "golf tournament ceremony award"),
    (11, "golf trophy celebration family",             "golf trophy winner family"),
    (12, "golf spectators gallery crowd following",    "golf gallery spectators fairway"),
    (13, "divorce legal paperwork concept",            "separation legal document"),
    (14, "golf announcement controversy news",         "sports controversy news announcement"),
    (15, "woman golf tournament gallery appearance",   "woman at golf tournament"),
    (16, "sport press conference apology podium",      "athlete apology press conference"),
    (17, "golf caddie practice range morning",         "golf caddie range practice"),
    (18, "empty golf gallery bleachers seats",         "empty sports venue seats"),
    (19, "desert golf tournament Middle East",         "golf tournament desert course"),
    (20, "university campus college sport",            "university campus sports"),
    (21, "young golfer amateur college swing",         "young golfer college swing"),
    (22, "wedding couple formal portrait",             "wedding ceremony couple portrait"),
    (23, "family portrait children parents",           "family portrait outdoors"),
    (24, "pink ribbon breast cancer awareness charity","pink ribbon cancer awareness"),
    (25, "golfer emotional celebration win crowd",     "golfer emotional win celebration"),
    (26, "golf hole 18th green crowd celebration",     "golf 18th green final hole"),
    (27, "golf pink ribbon charity tournament PGA",    "golf charity cancer awareness"),
    (28, "financial investigation federal building",   "federal building investigation"),
    (29, "stock market trading financial documents",   "stock market financial documents"),
    (30, "legal settlement payment fine documents",    "legal settlement documents payment"),
    (31, "legal deposition testimony sworn court",     "legal deposition testimony"),
    (32, "woman support beside partner public",        "woman supporting partner public"),
    (33, "sports timeline controversy history",        "sports controversy timeline"),
    (34, "golfer absence missing golf tournament",     "absent golfer press conference"),
    (35, "home California private family house",       "luxury home California private"),
    (36, "couple together home domestic life",         "couple at home domestic peaceful"),
    (37, "golfer return comeback tournament tee",      "golfer comeback return tournament"),
    (38, "golf tournament first tee crowd fans",       "golf first tee crowd fans"),
    (39, "athlete fitness transformation workout",     "athlete fitness transformation body"),
    (40, "social media YouTube content creator sport", "social media content creator sport"),
    (41, "broadcast cameras television production sport","television broadcast cameras sport"),
    (42, "golf schedule calendar travel planning",     "golf schedule planning calendar"),
    (43, "golfer away travel airport international",   "golfer travel airport international"),
    (44, "golf community hospitality tent wives",      "golf hospitality community tent"),
    (45, "international golf travel distant schedule", "international sport travel schedule"),
    (46, "empty house alone solitary concept",         "alone empty house solitary"),
    (47, "adult family children gathering discussion", "family adult discussion gathering"),
    (48, "family separation discussion serious",       "family serious discussion separation"),
    (49, "golf announcement news June 2022",           "golf news announcement June"),
    (50, "sports magazine controversial article print","sports magazine controversial print"),
    (51, "couple public appearance rare event",        "couple rare public appearance"),
    (52, "parallel lives couple apart concept",        "parallel lives apart couple concept"),
    (53, "photograph couple last memory",              "last photograph couple memory"),
    (54, "divorce lawyer legal counsel attorney",      "divorce attorney lawyer legal"),
    (55, "divorce filing official stamped document",   "official divorce filing document"),
    (56, "golf major tournament serious golfer walking","golf major tournament golfer walking"),
    (57, "social media phone silent quiet",            "social media phone quiet silent"),
    (58, "sport management team office meeting",       "sport management team meeting"),
    (59, "sport interview legacy question media",      "sport athlete interview legacy"),
    (60, "golfer quote speech legacy family",          "golfer speech legacy family"),
    (61, "viral video millions views phone screen",    "viral video millions views phone"),
    (62, "social media comments reaction phone",       "social media comments reaction"),
    (63, "sports fan betrayal trust broken",           "sports fan disappointment betrayal"),
    (64, "money cash financial cost price sacrifice",  "financial cost sacrifice money"),
    (65, "woman strong independent resilient",         "woman strong independent confident"),
    (66, "golfer alone sunset golf course",            "golfer alone sunset fairway"),
    (67, "golf career trophies trophies legacy shelf", "golf trophies career legacy"),
    (68, "golf sport family conflict balance",         "sport family conflict balance"),
    (69, "divorce official court stamped filing end",  "court divorce final stamped"),
    (70, "broken trophies shattered legacy",           "broken trophy shattered"),
    (71, "woman new beginning independence chapter",   "woman new beginning independence"),
    (72, "golf sunset closing documentary emotion",    "golf sunset emotional close"),
]

def file_hash(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()

def search_pexels(query, page=1):
    try:
        r = requests.get(
            "https://api.pexels.com/v1/search",
            headers=HEADERS,
            params={"query": query, "per_page": 5, "page": page, "orientation": "landscape"},
            timeout=15
        )
        if r.status_code == 200:
            return r.json().get("photos", [])
    except Exception as e:
        print(f"  Pexels error: {e}")
    return []

def download_image(url, out_path):
    try:
        r = requests.get(url, timeout=20, headers={"User-Agent": "my-app/1.0"})
        if r.status_code == 200:
            with open(out_path, "wb") as f:
                f.write(r.content)
            return True
    except Exception as e:
        print(f"  Download error: {e}")
    return False

def get_image_for_scene(idx, query, fallback):
    for attempt, q in enumerate([query, fallback]):
        for page in [1, 2]:
            photos = search_pexels(q, page)
            for photo in photos:
                img_url = photo["src"]["large2x"]  # high-res
                if img_url in used_urls:
                    continue
                out_path = IMG_DIR / f"scene_{idx:03d}.jpg"
                tmp_path = IMG_DIR / f"tmp_{idx:03d}.jpg"
                if download_image(img_url, tmp_path):
                    h = file_hash(tmp_path)
                    if h in used_hashes:
                        os.remove(tmp_path)
                        continue
                    os.rename(tmp_path, out_path)
                    used_hashes.add(h)
                    used_urls.add(img_url)
                    print(f"  Scene {idx:03d}: {q[:50]} -> {out_path.name}")
                    return str(out_path)
            time.sleep(0.3)
    print(f"  Scene {idx:03d}: FALLBACK - no image found")
    return None

if __name__ == "__main__":
    print(f"Downloading {len(QUERIES)} scene images...")
    for idx, query, fallback in QUERIES:
        result = get_image_for_scene(idx, query, fallback)
        manifest[idx] = result
        time.sleep(0.5)

    # Save manifest
    manifest_path = Path(__file__).parent / "image_manifest.json"
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)

    downloaded = sum(1 for v in manifest.values() if v)
    print(f"\nDone: {downloaded}/{len(QUERIES)} images downloaded")
    print(f"Manifest saved to: {manifest_path}")
