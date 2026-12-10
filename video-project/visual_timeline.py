"""
Visual Timeline for Phil Mickelson Divorce Documentary
Maps each narration segment to a specific image query.
Timing is approximate until real voiceover is available.
"""

VISUAL_TIMELINE = [
    # (start_sec, duration_sec, image_query, description)
    # --- INTRO ---
    (0,   5,  "Phil Mickelson wife Amy couple golf tournament",         "Phil and Amy together at event"),
    (5,   5,  "divorce court paperwork filing legal document",          "Court paperwork visual"),
    (10,  5,  "Phil Mickelson interview press conference 2022",         "Phil at press conference"),
    (15,  5,  "Amy Mickelson gallery golf tournament smiling",          "Amy in golf gallery"),
    (20,  5,  "Phil Mickelson holding trophy Augusta Masters",          "Phil with trophy"),
    (25,  5,  "golf fans stadium crowd PGA tour",                       "Golf fans"),
    (30,  5,  "Phil Mickelson LIV Golf signing announcement 2022",      "LIV announcement"),
    (35,  5,  "PGA Tour logo headquarters Ponte Vedra Beach",           "PGA Tour HQ"),

    # --- SECTION 1: THE FILING ---
    (40,  6,  "courthouse California legal filing exterior",            "Courthouse exterior"),
    (46,  6,  "divorce petition legal document signing close up",       "Divorce petition document"),
    (52,  6,  "Amy Mickelson Phil Mickelson green jacket ceremony",     "Amy at green jacket ceremony"),
    (58,  6,  "Phil Mickelson trophy ceremony family",                  "Phil trophy with family"),
    (64,  6,  "golf tournament spectator gallery wife caddie",          "Spectator gallery golf"),
    (70,  6,  "irreconcilable differences divorce legal concept",       "Legal concept irreconcilable differences"),
    (76,  6,  "Phil Mickelson LIV golf tour 2022 announcement controversial", "LIV Golf announcement"),
    (82,  6,  "Amy Mickelson public appearance golf tournament 2021",   "Amy at golf tournament 2021"),
    (88,  6,  "Phil Mickelson press conference apology 2022",          "Phil apology press conference"),
    (94,  6,  "golf caddie practice range PGA tour",                   "Golf caddie practice range"),
    (100, 6,  "Amy Mickelson gallery absence golf major championship",  "Empty golf gallery absence"),
    (106, 6,  "LIV Golf Saudi Arabia tournament 2022",                 "LIV Golf Saudi event"),

    # --- SECTION 2: 36 YEARS WHAT THEY BUILT ---
    (112, 6,  "Arizona State University campus golf 1990s",             "Arizona State University"),
    (118, 6,  "Phil Mickelson young college golfer 1992 amateur",      "Young Phil Mickelson college"),
    (124, 6,  "Phil Mickelson Amy McBride wedding 1996",               "Phil and Amy wedding"),
    (130, 6,  "Mickelson family children daughter son",                "Mickelson family portrait"),
    (136, 6,  "Amy Mickelson breast cancer awareness pink ribbon 2009", "Amy breast cancer awareness"),
    (142, 6,  "Phil Mickelson 2010 Masters Augusta win emotional",      "Phil Masters win emotional"),
    (148, 6,  "Phil Mickelson Augusta National 18th green 2010",       "Phil Augusta 18th green"),
    (154, 6,  "golf pink ribbon PGA Tour charity cancer awareness",    "PGA Tour cancer awareness"),
    (160, 6,  "Phil Mickelson SEC insider trading investigation 2016",  "SEC investigation financial"),
    (166, 6,  "federal court legal investigation financial crime",      "Federal court investigation"),
    (172, 6,  "Phil Amy Mickelson united front public appearance",     "Phil Amy public appearance"),
    (178, 6,  "LIV Golf announcement controversial 2022 Phil Mickelson texts", "LIV texts Sports Illustrated"),

    # --- SECTION 3: THE LIV PRICE ---
    (184, 7,  "LIV Golf $200 million contract signing Saudi money",    "200 million LIV contract"),
    (191, 7,  "LIV Golf Sports Illustrated leaked text messages Phil", "Sports Illustrated leaked texts"),
    (198, 7,  "LIV Golf international travel Saudi Arabia South Korea Australia schedule", "LIV international schedule"),
    (205, 7,  "PGA Tour wives gallery community hospitality tents",    "PGA Tour gallery community"),
    (212, 7,  "Amy Mickelson charity breast cancer campaign logo",     "Amy charity campaign"),
    (219, 7,  "golf sponsor corporate withdrawal funding cut",         "Corporate sponsor withdrawal"),
    (226, 7,  "LIV Golf Phil Mickelson signing contract documents",    "Phil signing LIV documents"),
    (233, 7,  "Amy Mickelson charity event awareness campaign 2019",   "Amy charity event"),
    (240, 7,  "Phil Mickelson quote family financial security press",  "Phil press conference family quote"),
    (247, 7,  "couple argument disagreement concept golf",             "Couple disagreement concept"),

    # --- SECTION 4: INSIDER TRADING SHADOW ---
    (254, 7,  "SEC Securities Exchange Commission building Washington", "SEC building"),
    (261, 7,  "insider trading stock market financial crime 2016",     "Insider trading concept"),
    (268, 7,  "Phil Mickelson SEC settlement payment fine $931000",   "SEC settlement documents"),
    (275, 7,  "legal deposition court document testimony sworn",       "Legal deposition document"),
    (282, 7,  "Amy Mickelson public support standing beside Phil",    "Amy supporting Phil"),
    (289, 7,  "Phil Mickelson cancer LIV legal controversy timeline", "Phil controversy timeline"),
    (296, 7,  "Phil Mickelson disappearance golf six months 2022",   "Phil absence golf 2022"),
    (303, 7,  "Phil Mickelson home California private family",        "Phil home California"),
    (310, 7,  "couple time together domestic daily life concept",     "Couple time together concept"),

    # --- SECTION 5: WHAT CHANGED WHEN PHIL CAME BACK ---
    (317, 7,  "Phil Mickelson return LIV Golf February 2023 Saudi International", "Phil return LIV 2023"),
    (324, 7,  "LIV Golf Saudi International 2023 first tee Lefty",   "LIV Saudi International 2023"),
    (331, 7,  "Phil Mickelson fitness transformation weight loss 2023", "Phil fitness transformation"),
    (338, 7,  "Phil Mickelson social media YouTube content LIV",      "Phil social media content"),
    (345, 7,  "LIV Golf broadcast cameras television production",     "LIV Golf broadcast cameras"),
    (352, 7,  "golf calendar schedule travel months away from family", "Golf travel schedule"),
    (359, 7,  "Phil Mickelson LIV events away from home 2023 2024",  "Phil LIV events away"),
    (366, 7,  "PGA Tour family community wives gallery social network", "PGA Tour family community"),
    (373, 7,  "LIV Golf scattered schedule international travel players", "LIV scattered schedule"),
    (380, 7,  "empty home alone wife absence concept",               "Alone at home concept"),

    # --- SECTION 6: CHILDREN AND TIMELINE ---
    (387, 7,  "Mickelson children adult family Amanda Sophia Evan",   "Mickelson children adult"),
    (394, 7,  "family discussion separation divorce adult children",  "Family discussion separation"),
    (401, 7,  "Phil Mickelson LIV announcement June 2022 timeline",  "LIV announcement June 2022"),
    (408, 7,  "Sports Illustrated Phil Mickelson controversial 2022", "Sports Illustrated 2022"),
    (415, 7,  "Phil Amy Mickelson public appearance 2023 rare",      "Rare public appearance"),
    (422, 7,  "parallel lives couple living separately distance",    "Living parallel lives concept"),
    (429, 7,  "Phil Mickelson last photograph Amy 2024",             "Last photo together 2024"),
    (436, 7,  "divorce lawyer legal counsel retained 2025",          "Divorce lawyer concept"),
    (443, 7,  "divorce filing court document stamped official",      "Official divorce filing"),
    (450, 7,  "golf major tournament Phil Mickelson missing wife",   "Phil at major without Amy"),

    # --- SECTION 7: WHAT PHIL SAID ---
    (457, 7,  "Phil Mickelson social media Twitter Instagram quiet silent", "Phil social media silent"),
    (464, 7,  "Phil Mickelson management team no comment press",     "No comment press management"),
    (471, 7,  "Phil Mickelson 2021 interview legacy family quote",   "Phil 2021 interview"),
    (478, 7,  "Phil Mickelson quote Amy wife husband legacy golf",   "Phil legacy quote Amy"),
    (485, 7,  "viral clip millions views Phil Mickelson interview",  "Viral clip views"),
    (492, 7,  "social media comment section golf fans reaction",     "Social media comments reaction"),
    (499, 7,  "Phil Mickelson fans betrayed trust broken promise",   "Fans betrayed trust"),

    # --- OUTRO ---
    (506, 7,  "LIV Golf $200 million price cost marriage sacrifice", "LIV price marriage cost"),
    (513, 7,  "Amy Mickelson strong woman independent resilience",   "Amy resilience strength"),
    (520, 7,  "Phil Mickelson standing alone golf course sunset",    "Phil alone golf course"),
    (527, 7,  "golf career legacy family marriage balance",          "Golf career family balance"),
    (534, 7,  "PGA Tour LIV Golf conflict divorce family cost",      "PGA LIV family cost"),
    (541, 7,  "divorce filing California court official document end", "Divorce official end"),
    (548, 7,  "Phil Mickelson legacy career trophies family broken", "Phil legacy broken family"),
    (555, 7,  "Amy Mickelson new chapter independence future",       "Amy new chapter future"),
    (562, 8,  "golf sunset closing documentary PGA tour emotional",  "Closing golf sunset"),
]

if __name__ == "__main__":
    total = sum(d for _, d, _, _ in VISUAL_TIMELINE)
    print(f"Total visual segments: {len(VISUAL_TIMELINE)}")
    print(f"Total planned duration: {total} seconds ({total/60:.1f} minutes)")
    print(f"Target duration: 1260 seconds (21 minutes)")
