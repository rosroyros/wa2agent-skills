"""Slide copy (English, Hebrew) and the story page for WhatsApp Wrapped. Visuals live in pop.py."""

import datetime as dt
import html

import pop

CTA_URL = "wa2agent.link/wrapped"


def _e(x):
    return html.escape(str(x))


# ---------------------------------------------------------------- copy
# Award names are nouns ("Night Shift", "פרס הלילה") so Hebrew needs no
# he/she form and nobody is called a name. Lines state a fact; jokes come
# only from the agent's notes.json.
COPY = {
    "en": {
        "cover_label": "{year} Wrapped", "cover_line": "{messages} messages from {people} people.",
        "numbers_label": "The year in numbers", "numbers_unit": "messages",
        "numbers_line": "{words} words on {days} different days. Busiest month: {month}.",
        "peak_label": "Busiest day", "peak_line": "{n} messages in one day.",
        "loudest_label": "Most Messages", "loudest_line": "{n} messages, {share}% of the whole chat.",
        "ghost_label": "The Silent Reader", "ghost_line0": "Read along all year. 0 messages.", "ghost_line": "{n} messages all year.",
        "emoji_label": "Emoji of the Year", "emoji_line": "Sent {n} times.",
        "night_label": "Night Shift", "night_line": "{n} messages between midnight and 5 am.",
        "laugh_label": "Made Us Laugh", "laugh_line": "{n} times someone laughed right after their message.",
        "last_label": "The Last Word", "last_line": "{n} times the last message before the chat went quiet.",
        "speed_label": "Fastest Reply", "speed_line": "Usually answers within {t}.",
        "voice_label": "Voice Notes", "voice_line": "{n} voice notes.",
        "media_label": "Photo Album", "media_line": "{n} photos, videos and stickers.",
        "essay_label": "Longest Message", "essay_line": "{n} words in one message.",
        "regret_label": "Second Thoughts", "regret_line": "{n} messages deleted.",
        "titles_label": "An award for everyone",
        "roast_label": "The year in one line",
        "cta_label": "Want one for your group?", "cta_big": "Send this to your AI:",
        "cta_prompt": "Make a WhatsApp Wrapped for my group:", "card_forward": "Want one for your group? Forward this image to your AI:", "cta_small": "Works with ChatGPT, Claude, Gemini and other agents.",
        "sec": "{n} seconds", "min": "{n} minutes", "min1": "a minute", "hour": "{n} hours",
        "t_messages": "Most Messages", "t_night": "Night Shift", "t_morning_starts": "Opens the Day",
        "t_laughs_received": "Made Us Laugh", "t_killers": "The Last Word", "t_voice": "Voice Notes",
        "t_media": "Photo Album", "t_longest": "Longest Message", "t_deleted": "Second Thoughts", "t_links": "Link Sharer",
        "t_speed": "Fastest Reply", "t_quiet": "The Silent Reader", "t_rank": "#{n} in messages",
        "months": "January February March April May June July August September October November December".split(),
        "m1": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(),
        "people": "people", "messages": "messages", "rank": "Rank",
    },
    "he": {
        "cover_label": "הסיכום של {year}", "cover_line": "{messages} הודעות, {people} אנשים.",
        "numbers_label": "השנה במספרים", "numbers_unit": "הודעות",
        "numbers_line": "{words} מילים ב-{days} ימים שונים. החודש הכי עמוס: {month}.",
        "peak_label": "היום הכי עמוס", "peak_line": "{n} הודעות ביום אחד.",
        "loudest_label": "שיא ההודעות", "loudest_line": "{n} הודעות. {share}% מכל הקבוצה.",
        "ghost_label": "פרס הקריאה השקטה", "ghost_line0": "0 הודעות כל השנה. אבל הכל נקרא.", "ghost_line": "{n} הודעות כל השנה.",
        "emoji_label": "האימוג'י של השנה", "emoji_line": "{n} פעמים.",
        "night_label": "משמרת לילה", "night_line": "{n} הודעות בין חצות לחמש בבוקר.",
        "laugh_label": "פרס הצחוק", "laugh_line": "{n} פעמים מישהו צחק מיד אחרי ההודעה.",
        "last_label": "פרס המילה האחרונה", "last_line": "{n} פעמים ההודעה האחרונה לפני שהקבוצה שקטה.",
        "speed_label": "פרס התגובה המהירה", "speed_line": "תשובה בדרך כלל תוך {t}.",
        "voice_label": "פרס ההקלטות", "voice_line": "{n} הודעות קוליות.",
        "media_label": "פרס האלבום", "media_line": "{n} תמונות, סרטונים ומדבקות.",
        "essay_label": "פרס המגילה", "essay_line": "{n} מילים בהודעה אחת.",
        "regret_label": "פרס המחשבה השנייה", "regret_line": "{n} הודעות נמחקו.",
        "titles_label": "פרס לכל אחד",
        "roast_label": "השנה במשפט אחד",
        "cta_label": "רוצים כזה לקבוצה שלכם?", "cta_big": "שלחו את זה ל-AI שלכם:",
        "cta_prompt": "תכין לי WhatsApp Wrapped לקבוצה:", "card_forward": "רוצים כזה לקבוצה שלכם? שלחו את התמונה הזאת ל-AI שלכם:", "cta_small": "עובד עם ChatGPT, Claude, Gemini וסוכנים אחרים.",
        "sec": "{n} שניות", "min": "{n} דקות", "min1": "דקה", "hour": "{n} שעות",
        "t_messages": "שיא ההודעות", "t_night": "משמרת לילה", "t_morning_starts": "פתיחת הבוקר",
        "t_laughs_received": "פרס הצחוק", "t_killers": "המילה האחרונה", "t_voice": "פרס ההקלטות",
        "t_media": "פרס האלבום", "t_longest": "פרס המגילה", "t_deleted": "המחשבה השנייה", "t_links": "פרס הלינקים",
        "t_speed": "התגובה המהירה", "t_quiet": "קריאה שקטה", "t_rank": "מקום {n} בהודעות",
        "months": "ינואר פברואר מרץ אפריל מאי יוני יולי אוגוסט ספטמבר אוקטובר נובמבר דצמבר".split(),
        "m1": "ינו פבר מרץ אפר מאי יונ יול אוג ספט אוק נוב דצמ".split(),
        "people": "אנשים", "messages": "הודעות", "rank": "מקום",
    },
}


# A title needs real evidence: 2 night messages is not a "night shift".
TITLE_MIN = {"night": 5, "laughs_received": 5, "killers": 3, "voice": 5, "deleted": 3, "links": 3, "media": 5}
TITLE_STATS = ["messages", "laughs_received", "night", "voice", "media", "killers", "morning_starts", "longest", "deleted", "links"]


AWARD_TITLE = [("loudest", "messages"), ("comedian", "laughs_received"), ("night_owl", "night"),
               ("speed_demon", "speed"), ("voice_note_villain", "voice"), ("media_machine", "media"),
               ("conversation_killer", "killers"), ("essayist", "longest"), ("regret_award", "deleted")]


def titles(stats):
    """Give every member one true title. Award winners keep the award the deck gave them,
    so a name never wins "Fastest Reply" on one slide and something else on another."""
    people, aw = stats["people"], stats["awards"]
    won = {}
    for award, key in AWARD_TITLE:
        who = aw.get(award)
        if who and who not in won:
            won[who] = key
    taken = {key for award, key in AWARD_TITLE if aw.get(award)}
    out = []
    for p in people:
        if p["name"] in won:
            out.append((p["name"], won[p["name"]], None))
            continue
        best = None
        for prio, key in enumerate(TITLE_STATS + ["speed"]):
            if key in taken:
                continue
            if key == "speed":
                if p["median_reply_seconds"] is None:
                    continue
                pool = sorted(x["median_reply_seconds"] for x in people if x["median_reply_seconds"] is not None)
                rank = pool.index(p["median_reply_seconds"])
            else:
                if not p[key] or p[key] < TITLE_MIN.get(key, 1):
                    continue
                rank = sorted((x[key] for x in people), reverse=True).index(p[key])
            cand = (rank, prio, key)
            if best is None or cand < best:
                best = cand
        if best and best[0] < 2:
            out.append((p["name"], best[2], None))
        else:
            rank = [x["name"] for x in people].index(p["name"])  # people are sorted by messages
            # "Silent Reader" only for people who truly say little (under 2% of messages).
            out.append((p["name"], "quiet" if p["share"] < 2 else "rank", rank + 1))
    if aw.get("ghost") and aw["ghost"] not in [o[0] for o in out]:
        out.append((aw["ghost"], "quiet", None))
    return out


def _secs(s, T):
    if s < 60:
        return T["sec"].format(n=int(s))
    if s < 90:
        return T["min1"]
    if s < 3600:
        return T["min"].format(n=round(s / 60))
    return T["hour"].format(n=f"{s / 3600:.1f}")


def build_slides(stats, notes):
    """Theme-free slide list. Every number comes from stats; jokes from notes."""
    notes = notes or {}
    lang = notes.get("lang") or stats.get("lang") or "en"
    T = COPY.get(lang, COPY["en"])
    lines = notes.get("award_lines", {}) or {}
    t, a = stats["totals"], stats["awards"]
    P = {p["name"]: p for p in stats["people"]}
    n = lambda x: f"{x:,}"
    S = []

    def add(kind, label, winner=None, figure="", unit="", line="", note="", **kw):
        S.append(dict(kind=kind, label=label, winner=winner, figure=figure, unit=unit,
                      line=line, note=note or "", **kw))

    add("cover", T["cover_label"].format(year=stats["year"]), figure=stats["group"],
        line=T["cover_line"].format(messages=n(t["messages"]), people=t["members_active"]))
    bm = stats["by_month"]
    month = T["months"][bm.index(max(bm))]
    add("numbers", T["numbers_label"], figure=n(t["messages"]), unit=T["numbers_unit"],
        line=T["numbers_line"].format(words=n(t["words"]), days=t["days_active"], month=month),
        bars=list(zip(T["m1"], bm)))
    busy = dt.date.fromisoformat(t["busiest_day"])
    add("peak", T["peak_label"], figure=f"{busy.day} {T['months'][busy.month - 1]}",
        line=T["peak_line"].format(n=t["busiest_day_messages"]), note=notes.get("busiest_day_topic"))
    lp = P[a["loudest"]]
    add("loudest", T["loudest_label"], a["loudest"], n(lp["messages"]), T["messages"],
        T["loudest_line"].format(n=n(lp["messages"]), share=lp["share"]), lines.get("loudest"),
        rows=[(p["name"], n(p["messages"])) for p in stats["people"][:5]])
    if a["ghost"]:
        k = 0 if a["ghost_is_silent"] else P[a["ghost"]]["messages"]
        add("ghost", T["ghost_label"], a["ghost"], str(k), T["messages"],
            T["ghost_line0"] if k == 0 else T["ghost_line"].format(n=k), lines.get("ghost"))
    if stats["group_top_emoji"]:
        e0 = stats["group_top_emoji"][0]
        add("emoji", T["emoji_label"], None, e0[0], "", T["emoji_line"].format(n=n(e0[1])), lines.get("emoji"),
            rows=[(e, n(c)) for e, c in stats["group_top_emoji"][1:5]])
    for key, kind, stat in [("night_owl", "night", "night"), ("comedian", "laugh", "laughs_received"),
                            ("conversation_killer", "last", "killers")]:
        if a.get(key):
            v = P[a[key]][stat]
            add(kind, T[f"{kind}_label"], a[key], n(v), "", T[f"{kind}_line"].format(n=n(v)), lines.get(key))
    if a["speed_demon"]:
        s = P[a["speed_demon"]]["median_reply_seconds"]
        add("speed", T["speed_label"], a["speed_demon"], _secs(s, T), "", T["speed_line"].format(t=_secs(s, T)),
            lines.get("speed_demon"))
    if a["voice_note_villain"] and stats["voice_notes_known"]:
        v = P[a["voice_note_villain"]]["voice"]
        add("voice", T["voice_label"], a["voice_note_villain"], n(v), "", T["voice_line"].format(n=n(v)),
            lines.get("voice_note_villain"))
    elif a["media_machine"]:
        v = P[a["media_machine"]]["media"]
        add("media", T["media_label"], a["media_machine"], n(v), "", T["media_line"].format(n=n(v)), lines.get("media_machine"))
    if a["essayist"]:
        v = P[a["essayist"]]["longest"]
        add("essay", T["essay_label"], a["essayist"], n(v), "", T["essay_line"].format(n=v), lines.get("essayist"))
    if a["regret_award"] and P[a["regret_award"]]["deleted"] >= 3:
        v = P[a["regret_award"]]["deleted"]
        add("regret", T["regret_label"], a["regret_award"], n(v), "", T["regret_line"].format(n=v), lines.get("regret_award"))
    add("titles", T["titles_label"],
        rows=[(name, T["t_" + k].format(n=r)) for name, k, r in titles(stats)[:8]])
    if notes.get("roast"):
        add("roast", T["roast_label"], note=notes["roast"])
    add("cta", T["cta_label"], figure=T["cta_big"], line=T["cta_small"], prompt=T["cta_prompt"], url=CTA_URL)
    return lang, T, S


QR_URL = "https://wa2agent.link/wrapped"
QR_SIZE = 29
QR_PATH = (
    "M0 0h7v1h-7zM8 0h1v1h-1zM10 0h3v1h-3zM15 0h2v1h-2zM19 0h2v1h-2zM22 0h7v1h-7zM0 1h1v1h-1zM6 1h1v1"
    "h-1zM8 1h1v1h-1zM11 1h1v1h-1zM14 1h2v1h-2zM18 1h1v1h-1zM22 1h1v1h-1zM28 1h1v1h-1zM0 2h1v1h-1zM2 "
    "2h3v1h-3zM6 2h1v1h-1zM9 2h1v1h-1zM11 2h1v1h-1zM13 2h3v1h-3zM18 2h1v1h-1zM20 2h1v1h-1zM22 2h1v1h-"
    "1zM24 2h3v1h-3zM28 2h1v1h-1zM0 3h1v1h-1zM2 3h3v1h-3zM6 3h1v1h-1zM8 3h1v1h-1zM10 3h1v1h-1zM16 3h2"
    "v1h-2zM19 3h1v1h-1zM22 3h1v1h-1zM24 3h3v1h-3zM28 3h1v1h-1zM0 4h1v1h-1zM2 4h3v1h-3zM6 4h1v1h-1zM1"
    "1 4h1v1h-1zM13 4h1v1h-1zM17 4h4v1h-4zM22 4h1v1h-1zM24 4h3v1h-3zM28 4h1v1h-1zM0 5h1v1h-1zM6 5h1v1"
    "h-1zM10 5h1v1h-1zM12 5h1v1h-1zM14 5h1v1h-1zM17 5h1v1h-1zM19 5h2v1h-2zM22 5h1v1h-1zM28 5h1v1h-1zM"
    "0 6h7v1h-7zM8 6h1v1h-1zM10 6h1v1h-1zM12 6h1v1h-1zM14 6h1v1h-1zM16 6h1v1h-1zM18 6h1v1h-1zM20 6h1v"
    "1h-1zM22 6h7v1h-7zM8 7h2v1h-2zM12 7h3v1h-3zM17 7h1v1h-1zM19 7h2v1h-2zM0 8h1v1h-1zM2 8h2v1h-2zM5 "
    "8h3v1h-3zM13 8h2v1h-2zM16 8h3v1h-3zM22 8h1v1h-1zM25 8h1v1h-1zM27 8h2v1h-2zM1 9h1v1h-1zM3 9h1v1h-"
    "1zM7 9h1v1h-1zM10 9h3v1h-3zM15 9h2v1h-2zM18 9h7v1h-7zM28 9h1v1h-1zM0 10h2v1h-2zM3 10h1v1h-1zM6 1"
    "0h1v1h-1zM9 10h1v1h-1zM11 10h2v1h-2zM14 10h2v1h-2zM17 10h1v1h-1zM20 10h2v1h-2zM26 10h2v1h-2zM0 1"
    "1h3v1h-3zM5 11h1v1h-1zM7 11h1v1h-1zM9 11h1v1h-1zM13 11h3v1h-3zM18 11h1v1h-1zM20 11h2v1h-2zM28 11"
    "h1v1h-1zM3 12h1v1h-1zM5 12h2v1h-2zM8 12h3v1h-3zM16 12h2v1h-2zM19 12h1v1h-1zM25 12h2v1h-2zM0 13h1"
    "v1h-1zM2 13h1v1h-1zM4 13h1v1h-1zM8 13h1v1h-1zM13 13h1v1h-1zM17 13h3v1h-3zM22 13h1v1h-1zM26 13h3v"
    "1h-3zM3 14h2v1h-2zM6 14h2v1h-2zM14 14h1v1h-1zM19 14h4v1h-4zM24 14h1v1h-1zM26 14h3v1h-3zM0 15h1v1"
    "h-1zM7 15h2v1h-2zM10 15h1v1h-1zM12 15h2v1h-2zM15 15h1v1h-1zM18 15h1v1h-1zM24 15h1v1h-1zM27 15h1v"
    "1h-1zM0 16h4v1h-4zM5 16h2v1h-2zM10 16h1v1h-1zM12 16h1v1h-1zM18 16h4v1h-4zM24 16h2v1h-2zM27 16h1v"
    "1h-1zM4 17h1v1h-1zM7 17h1v1h-1zM9 17h2v1h-2zM13 17h1v1h-1zM18 17h1v1h-1zM20 17h1v1h-1zM25 17h3v1"
    "h-3zM0 18h1v1h-1zM2 18h1v1h-1zM5 18h5v1h-5zM11 18h2v1h-2zM18 18h1v1h-1zM22 18h3v1h-3zM26 18h1v1h"
    "-1zM3 19h1v1h-1zM7 19h4v1h-4zM12 19h1v1h-1zM15 19h3v1h-3zM22 19h2v1h-2zM26 19h1v1h-1zM1 20h11v1h"
    "-11zM13 20h1v1h-1zM15 20h1v1h-1zM17 20h2v1h-2zM20 20h7v1h-7zM8 21h3v1h-3zM13 21h3v1h-3zM18 21h1v"
    "1h-1zM20 21h1v1h-1zM24 21h5v1h-5zM0 22h7v1h-7zM8 22h1v1h-1zM11 22h3v1h-3zM16 22h5v1h-5zM22 22h1v"
    "1h-1zM24 22h2v1h-2zM27 22h1v1h-1zM0 23h1v1h-1zM6 23h1v1h-1zM8 23h2v1h-2zM11 23h2v1h-2zM16 23h1v1"
    "h-1zM18 23h1v1h-1zM20 23h1v1h-1zM24 23h2v1h-2zM27 23h2v1h-2zM0 24h1v1h-1zM2 24h3v1h-3zM6 24h1v1h"
    "-1zM9 24h3v1h-3zM14 24h2v1h-2zM17 24h1v1h-1zM20 24h5v1h-5zM26 24h1v1h-1zM28 24h1v1h-1zM0 25h1v1h"
    "-1zM2 25h3v1h-3zM6 25h1v1h-1zM8 25h1v1h-1zM11 25h2v1h-2zM14 25h1v1h-1zM16 25h2v1h-2zM21 25h1v1h-"
    "1zM23 25h3v1h-3zM27 25h1v1h-1zM0 26h1v1h-1zM2 26h3v1h-3zM6 26h1v1h-1zM8 26h1v1h-1zM11 26h1v1h-1z"
    "M13 26h4v1h-4zM18 26h1v1h-1zM20 26h2v1h-2zM23 26h1v1h-1zM26 26h1v1h-1zM28 26h1v1h-1zM0 27h1v1h-1"
    "zM6 27h1v1h-1zM9 27h1v1h-1zM11 27h2v1h-2zM16 27h1v1h-1zM18 27h1v1h-1zM20 27h1v1h-1zM23 27h1v1h-1"
    "zM25 27h1v1h-1zM27 27h1v1h-1zM0 28h7v1h-7zM8 28h3v1h-3zM15 28h1v1h-1zM17 28h1v1h-1zM20 28h1v1h-1"
    "zM25 28h1v1h-1zM27 28h1v1h-1z"
)


def qr_svg(fg="#000", bg="#fff"):
    s = QR_SIZE + 4
    return (f'<svg class="qr" viewBox="-2 -2 {s} {s}" shape-rendering="crispEdges" aria-label="{QR_URL}">'
            f'<rect x="-2" y="-2" width="{s}" height="{s}" fill="{bg}"/><path d="{QR_PATH}" fill="{fg}"/></svg>')


FONTS = "https://fonts.googleapis.com/css2?family=Fredoka:wght@500..700&family=Heebo:wght@500;700&display=swap"
BASE_CSS = """*{box-sizing:border-box;margin:0}
.slide{width:405px;height:720px;position:relative;overflow:hidden;border-radius:16px;flex:0 0 auto}
.slide .prog{position:absolute;z-index:5;top:6px;left:12px;right:12px;display:flex;gap:3px}
.slide .prog i{flex:1;height:3px;border-radius:2px;background:#0003}.slide .prog i.on{background:#0009}
bdi{unicode-bidi:isolate}
"""


def render_slides(stats, notes=None):
    """Return (css, [section html]) for the sticker deck."""
    lang, T, slides = build_slides(stats, notes)
    rtl = lang == "he"
    meta = dict(T=T, group=stats["group"], year=stats["year"], rtl=rtl, qr=qr_svg())
    out = []
    for i, s in enumerate(slides):
        prog = "".join(f'<i class="{"on" if j <= i else ""}"></i>' for j in range(len(slides)))
        out.append(f'<section class="slide th-pop v-sticker" data-kind="{s["kind"]}" dir="{"rtl" if rtl else "ltr"}" lang="{lang}" '
                   f'style="{pop.sticker_style(s["kind"])}"><div class="prog">{prog}</div>{pop.pop(s, i, len(slides), meta)}</section>')
    return BASE_CSS + pop.POP_CSS + pop.STICKER_CSS, out


STORY_CSS = """
html,body{height:100%;background:#111;overflow:hidden}
body{display:flex;align-items:center;justify-content:center}
.story{position:relative;width:405px;height:720px;transform-origin:center;touch-action:manipulation;user-select:none;cursor:pointer}
.story .slide{position:absolute;inset:0;visibility:hidden}.story .slide.cur{visibility:visible}
body.all{overflow:auto;height:auto;display:block}
body.all .story{transform:none!important;width:auto;height:auto;display:flex;flex-direction:column;align-items:center;gap:24px;padding:24px 0}
body.all .story .slide{position:relative;inset:auto;visibility:visible}
.cardwrap{display:none}.card{width:405px;height:720px;position:relative;overflow:hidden}
body.cardmode .story{display:none}body.cardmode .cardwrap{display:block;transform-origin:center}
"""

# Tap right to go on, left to go back (mirrored for Hebrew), arrow keys too.
# Slides auto-advance; #all shows every slide stacked (for screenshots); #s=N opens slide N.
STORY_JS = """
(function(){
var st=document.querySelector('.story'),S=[].slice.call(st.querySelectorAll('.slide')),i=0,t=null,rtl=document.documentElement.dir==='rtl';
var dm=/d=(\\d+)/.exec(location.hash),DWELL=dm?+dm[1]:5000;
function fit(){var k=Math.min(innerWidth/405,innerHeight/720);st.style.transform='scale('+k+')';}
function show(n){if(n<0)n=0;if(n>=S.length){n=S.length-1;}S.forEach(function(s,j){s.classList.toggle('cur',j===n);s.classList.remove('play');});
 void S[n].offsetWidth;S[n].classList.add('play');i=n;clearTimeout(t);if(n<S.length-1&&!/auto=0/.test(location.hash))t=setTimeout(function(){show(i+1)},DWELL);}
window.wrappedShow=show;window.wrappedCount=S.length;
if(/card/.test(location.hash)){document.body.classList.add('cardmode');return;}
if(/all/.test(location.hash)){document.body.classList.add('all');return;}
fit();addEventListener('resize',fit);
st.addEventListener('click',function(e){var r=st.getBoundingClientRect(),left=e.clientX<r.left+r.width/3;show(i+((left!==rtl)?-1:1));});
addEventListener('keydown',function(e){if(e.key==='ArrowRight')show(i+(rtl?-1:1));if(e.key==='ArrowLeft')show(i+(rtl?1:-1));if(e.key===' ')show(i+1);});
var m=/s=(\\d+)/.exec(location.hash);S[0].classList.add('cur');(document.fonts?document.fonts.ready:Promise.resolve()).then(function(){show(m?+m[1]-1:0)});
})();
"""


def render_card(stats, notes=None, layout="sheet"):
    """The whole year on one 9:16 image (shown with #card)."""
    lang, T, slides = build_slides(stats, notes)
    meta = dict(T=T, group=stats["group"], year=stats["year"], rtl=lang == "he", qr=qr_svg())
    cls, fn = pop.LAYOUTS[layout]
    return (f'<section class="card {cls}" data-layout="{layout}" dir="{"rtl" if lang == "he" else "ltr"}" lang="{lang}">'
            f'{fn(slides, meta)}</section>')


def render(stats, notes=None):
    css, secs = render_slides(stats, notes)
    css += pop.CARD_CSS + pop.LAYOUT_CSS
    lang = (notes or {}).get("lang") or stats.get("lang", "en")
    title = _e(f'{stats["group"]} Wrapped {stats["year"]}')
    return (f'<!doctype html><html lang="{lang}" dir="{"rtl" if lang == "he" else "ltr"}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>'
            f'<link rel="stylesheet" href="{FONTS}"><style>{css}{STORY_CSS}</style></head><body>'
            '<div class="story">' + "\n".join(secs) + '</div><div class="cardwrap">' + render_card(stats, notes)
            + f'</div><script>{STORY_JS}</script></body></html>')
