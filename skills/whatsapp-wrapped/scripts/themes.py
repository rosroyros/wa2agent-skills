"""Slide copy (English, Hebrew) and four visual themes for WhatsApp Wrapped."""

import datetime as dt
import html
import zlib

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
        "laugh_label": "Made Us Laugh", "laugh_line": "Someone laughed right after their message {n} times.",
        "last_label": "The Last Word", "last_line": "Sent the last message before the chat went quiet, {n} times.",
        "speed_label": "Fastest Reply", "speed_line": "Usually answers within {t}.",
        "voice_label": "Voice Notes", "voice_line": "{n} voice notes.",
        "media_label": "Photo Album", "media_line": "{n} photos, videos and stickers.",
        "essay_label": "Longest Message", "essay_line": "{n} words in one message.",
        "regret_label": "Second Thoughts", "regret_line": "Deleted {n} messages.",
        "titles_label": "An award for everyone",
        "roast_label": "The year in one line",
        "cta_label": "Want one for your group?", "cta_big": "Send this to your AI:",
        "cta_prompt": "Make a WhatsApp Wrapped for my group:", "cta_small": "Works with ChatGPT, Claude, Gemini and other agents.",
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
        "last_label": "פרס המילה האחרונה", "last_line": "ההודעה האחרונה לפני שהקבוצה שקטה: {n} פעמים.",
        "speed_label": "פרס התגובה המהירה", "speed_line": "תשובה בדרך כלל תוך {t}.",
        "voice_label": "פרס ההקלטות", "voice_line": "{n} הודעות קוליות.",
        "media_label": "פרס האלבום", "media_line": "{n} תמונות, סרטונים ומדבקות.",
        "essay_label": "פרס המגילה", "essay_line": "{n} מילים בהודעה אחת.",
        "regret_label": "פרס המחשבה השנייה", "regret_line": "{n} הודעות נמחקו.",
        "titles_label": "פרס לכל אחד",
        "roast_label": "השנה במשפט אחד",
        "cta_label": "רוצים כזה לקבוצה שלכם?", "cta_big": "שלחו את זה ל-AI שלכם:",
        "cta_prompt": "תכין לי WhatsApp Wrapped לקבוצה:", "cta_small": "עובד עם ChatGPT, Claude, Gemini וסוכנים אחרים.",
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


ICON = {"cover": "🎉", "numbers": "📊", "peak": "🌋", "loudest": "📣", "ghost": "👀", "emoji": "", "night": "🌙",
        "laugh": "😂", "last": "🎤", "speed": "⚡", "voice": "🎙️", "media": "📸", "essay": "📜", "regret": "🫣",
        "titles": "🏆", "roast": "🔥", "cta": "✨"}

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
        S.append(dict(kind=kind, icon=ICON.get(kind, ""), label=label, winner=winner, figure=figure, unit=unit,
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


def initials(name):
    bits = [b for b in name.replace("~", "").split() if b[:1].isalpha()]
    return "".join(b[0] for b in bits[:2]).upper() or name[:1]


def hue(name):
    return zlib.crc32(name.encode("utf-8")) % 360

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


def _rows(rows, cls="rows"):
    return f'<div class="{cls}">' + "".join(
        f'<div class="r"><bdi class="who">{_e(a)}</bdi><span class="v">{_e(b)}</span></div>' for a, b in rows) + "</div>"


def _prompt(s):
    return (f'<div class="prompt"><span>{_e(s["prompt"])}</span> '
            f'<bdi dir="ltr" class="url">{_e(s["url"])}</bdi></div>')


# ------------------------------------------------ 1. chat: looks like WhatsApp

CHAT_CSS = """
.th-chat{background:#efeae2;color:#111b21;font-family:"Heebo","Segoe UI",Roboto,sans-serif;display:flex;flex-direction:column}
.th-chat .wall{position:absolute;inset:56px 0 0;opacity:.5;background-image:radial-gradient(circle at 20% 30%,#d9d2c6 2px,transparent 3px),radial-gradient(circle at 70% 70%,#d9d2c6 2px,transparent 3px),radial-gradient(circle at 45% 85%,#ddd5c8 1.5px,transparent 2.5px);background-size:46px 46px,62px 62px,38px 38px}
.th-chat .bar{position:relative;z-index:1;height:56px;background:#008069;color:#fff;display:flex;align-items:center;gap:10px;padding:0 14px}
.th-chat .av{width:36px;height:36px;border-radius:50%;background:#dfe5e7;display:grid;place-items:center;font-size:18px}
.th-chat .gn{font-weight:700;font-size:16px;line-height:1.1}.th-chat .gs{font-size:12px;opacity:.85}
.th-chat .body{position:relative;z-index:1;flex:1;display:flex;flex-direction:column;justify-content:center;gap:10px;padding:16px 14px 40px}
.th-chat .pill{align-self:center;background:#ffffffd9;color:#54656f;font-size:13px;font-weight:600;padding:5px 12px;border-radius:8px;box-shadow:0 1px .5px #0b141a21}
.th-chat .b{position:relative;background:#fff;border-radius:0 10px 10px 10px;padding:8px 10px 18px;max-width:88%;align-self:flex-start;box-shadow:0 1px .5px #0b141a21;font-size:16px;line-height:1.35}
.th-chat[dir=rtl] .b{border-radius:10px 0 10px 10px}
.th-chat .b.out{align-self:flex-end;background:#d9fdd3;border-radius:10px 0 10px 10px}
.th-chat[dir=rtl] .b.out{border-radius:0 10px 10px 10px}
.th-chat .b .from{font-size:13px;font-weight:700;color:#1f7aec;margin-bottom:2px}
.th-chat .b .tm{position:absolute;bottom:4px;inset-inline-end:8px;font-size:11px;color:#667781}
.th-chat .win{font-size:30px;font-weight:800;line-height:1.1}
.th-chat .fig{font-size:44px;font-weight:800;line-height:1;color:#008069}
.th-chat .sticker{font-size:120px;line-height:1;align-self:flex-start;padding:4px}
.th-chat .poll .q{font-weight:700;margin-bottom:6px}
.th-chat .poll .r{display:grid;grid-template-columns:1fr auto;gap:2px 8px;font-size:15px;margin:6px 0}
.th-chat .poll .r::after{content:"";grid-column:1/3;height:6px;border-radius:3px;background:linear-gradient(to var(--dir),#25d366 var(--w),#e9edef var(--w))}
.th-chat .bars{display:flex;align-items:flex-end;gap:4px;height:110px;margin-top:8px}
.th-chat .bars i{flex:1;background:#25d366;border-radius:3px 3px 0 0;position:relative}
.th-chat .bars i b{position:absolute;bottom:-17px;left:50%;transform:translateX(-50%);font-size:10px;font-style:normal;font-weight:400;color:#667781;white-space:nowrap}
.th-chat .qr{width:150px;height:150px;display:block;margin:6px 0}
.th-chat .prompt{font-size:16px}.th-chat .url{color:#027eb5;text-decoration:underline}
"""


def chat(s, i, n, m):
    T = m["T"]
    top = (f'<div class="bar"><div class="av">👥</div><div><div class="gn">{_e(m["group"])}</div>'
           f'<div class="gs">{m["people"]} {T["people"]}</div></div></div><div class="wall"></div>')
    tm = '<span class="tm">23:59</span>'
    note = f'<div class="b"><div class="from">Wrapped 🏆</div>{_e(s["note"])}{tm}</div>' if s["note"] else ""
    k = s["kind"]
    if k == "cover":
        body = (f'<div class="pill">{_e(s["label"])}</div>'
                f'<div class="b"><div class="from">Wrapped 🏆</div><div class="win">{_e(s["figure"])}</div>{_e(s["line"])}{tm}</div>')
    elif k == "numbers":
        mx = max(v for _, v in s["bars"]) or 1
        bars = "".join(f'<i style="height:{v / mx * 100:.0f}%"><b>{_e(lab)}</b></i>' for lab, v in s["bars"])
        body = (f'<div class="pill">{_e(s["label"])}</div><div class="b" style="width:88%"><div class="from">Wrapped 🏆</div>'
                f'<div class="fig">{_e(s["figure"])}</div>{_e(s["unit"])}<div class="bars">{bars}</div><div style="height:14px"></div>'
                f'{_e(s["line"])}{tm}</div>')
    elif k == "emoji":
        body = (f'<div class="pill">{_e(s["label"])}</div><div class="sticker">{_e(s["figure"])}</div>'
                f'<div class="b">{_e(s["line"])} ' + " ".join(f'{_e(e)} {_e(c)}' for e, c in s["rows"]) + f'{tm}</div>' + note)
    elif k in ("loudest", "titles"):
        mx = max((float(str(v).replace(",", "")) for _, v in s["rows"] if str(v).replace(",", "").isdigit()), default=0)
        rows = ""
        for a, b in s["rows"]:
            w = (float(b.replace(",", "")) / mx * 100) if mx and b.replace(",", "").isdigit() else 100
            rows += f'<div class="r" style="--w:{w:.0f}%"><bdi>{_e(a)}</bdi><span>{_e(b)}</span></div>'
        q = s["line"] if k == "loudest" else ""
        body = (f'<div class="pill">{_e(s["label"])}</div><div class="b poll" style="width:88%;--dir:{"left" if m["rtl"] else "right"}">'
                f'<div class="from">Wrapped 🏆</div><div class="q">{_e(q)}</div>{rows}{tm}</div>' + note)
    elif k == "roast":
        body = f'<div class="pill">{_e(s["label"])}</div><div class="b"><div class="from">Wrapped 🏆</div><div class="win" style="font-size:24px">{_e(s["note"])}</div>{tm}</div>'
    elif k == "cta":
        body = (f'<div class="pill">{_e(s["label"])}</div><div class="b"><div class="from">Wrapped 🏆</div>{_e(s["figure"])}{tm}</div>'
                f'<div class="b out">{_prompt(s)}{tm}</div>'
                f'<div class="b out">{qr_svg()}{_e(s["line"])}{tm}</div>')
    else:
        body = (f'<div class="pill">{_e(s["label"])}</div>'
                f'<div class="b"><div class="from">Wrapped 🏆</div><div class="win">{_e(s["icon"])} <bdi>{_e(s["winner"] or s["figure"])}</bdi></div>'
                f'{_e(s["line"])}{tm}</div>' + note)
    return top + f'<div class="body">{body}</div>'


# ------------------------------------------------ 2. receipt: a till slip

RECEIPT_CSS = """
.th-receipt{background:var(--c);display:flex;align-items:center;justify-content:center;font-family:"IBM Plex Mono","Heebo",ui-monospace,monospace}
.th-receipt[dir=rtl]{font-family:"Heebo",sans-serif}
.th-receipt .paper{width:300px;background:#fbfaf5;color:#1a1a1a;padding:22px 20px 26px;transform:rotate(-1.5deg);box-shadow:0 18px 40px #0005;
 -webkit-mask:conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) 50%/14px 100%,conic-gradient(from 135deg at top,#0000,#000 1deg 89deg,#0000 90deg) 50%/14px 100%;
 -webkit-mask-composite:source-in;mask-composite:intersect}
.th-receipt .hd{text-align:center;border-bottom:2px dashed #1a1a1a;padding-bottom:10px;margin-bottom:12px}
.th-receipt .store{font-weight:700;font-size:19px;line-height:1.2}.th-receipt .meta{font-size:12px;margin-top:4px}
.th-receipt .item{font-size:13px;font-weight:700;margin-bottom:4px}
.th-receipt .win{font-size:26px;font-weight:700;line-height:1.15;margin:2px 0 10px;overflow-wrap:anywhere}
.th-receipt .ln{display:flex;gap:6px;font-size:14px;margin:5px 0}.th-receipt .ln .dots{flex:1;border-bottom:2px dotted #1a1a1a;transform:translateY(-4px)}
.th-receipt .tot{display:flex;justify-content:space-between;align-items:baseline;border-top:2px dashed #1a1a1a;margin-top:12px;padding-top:10px;font-weight:700}
.th-receipt .tot b{font-size:34px}
.th-receipt .fact{font-size:14px;margin-top:10px;line-height:1.4}
.th-receipt .note{font-size:14px;margin-top:10px;padding:8px;border:2px solid #1a1a1a;line-height:1.4}
.th-receipt .bc{height:44px;margin-top:16px;background:repeating-linear-gradient(90deg,#1a1a1a 0 2px,#0000 2px 4px,#1a1a1a 4px 7px,#0000 7px 8px,#1a1a1a 8px 9px,#0000 9px 12px)}
.th-receipt .thx{text-align:center;font-size:12px;margin-top:8px}
.th-receipt .big{font-size:58px;line-height:1;text-align:center}
.th-receipt .qr{width:150px;height:150px;display:block;margin:12px auto 4px}
.th-receipt .prompt{font-size:15px;border:2px solid #1a1a1a;padding:8px;margin-top:8px;line-height:1.4}
.th-receipt .bars{display:flex;align-items:flex-end;gap:3px;height:70px;margin:8px 0 2px}.th-receipt .bars i{flex:1;background:#1a1a1a}
"""
RECEIPT_COLORS = ["#ff5a36", "#1fa463", "#2f6fed", "#f2b705", "#e8457a", "#14a3a8", "#7a4ce0", "#ff8a00"]


def receipt(s, i, n, m):
    T = m["T"]
    hd = (f'<div class="hd"><div class="store">{_e(m["group"])}</div>'
          f'<div class="meta">WRAPPED {m["year"]} · #{i + 1:03d}</div></div>')
    k = s["kind"]
    note = f'<div class="note">{_e(s["note"])}</div>' if s["note"] else ""
    if k == "cover":
        body = (f'<div class="big">🧾</div><div class="win" style="text-align:center">{_e(s["label"])}</div>'
                f'<div class="ln"><span>{T["messages"]}</span><span class="dots"></span><b>{_e(m["messages"])}</b></div>'
                f'<div class="ln"><span>{T["people"]}</span><span class="dots"></span><b>{m["people"]}</b></div>')
    elif k == "numbers":
        bars = "".join(f'<i style="height:{v / (max(x for _, x in s["bars"]) or 1) * 100:.0f}%"></i>' for _, v in s["bars"])
        body = (f'<div class="item">{_e(s["label"])}</div><div class="bars">{bars}</div>'
                f'<div class="fact">{_e(s["line"])}</div>'
                f'<div class="tot"><span>{_e(s["unit"])}</span><b>{_e(s["figure"])}</b></div>')
    elif k in ("loudest", "titles", "emoji"):
        rows = s["rows"] if k != "emoji" else [(s["figure"], s["line"])] + s["rows"]
        lns = "".join(f'<div class="ln"><bdi>{_e(a)}</bdi><span class="dots"></span><b>{_e(b)}</b></div>' for a, b in rows)
        tot = f'<div class="tot"><span>{_e(s["unit"])}</span><b>{_e(s["figure"])}</b></div>' if k == "loudest" else ""
        body = f'<div class="item">{_e(s["label"])}</div>{lns}{tot}{note}'
    elif k == "roast":
        body = f'<div class="item">{_e(s["label"])}</div><div class="win" style="font-size:22px">{_e(s["note"])}</div>'
    elif k == "cta":
        body = (f'<div class="item">{_e(s["label"])}</div><div class="win" style="font-size:20px">{_e(s["figure"])}</div>'
                f'{_prompt(s)}{qr_svg("#1a1a1a", "#fbfaf5")}<div class="thx">{_e(s["line"])}</div>')
        return f'<div class="paper">{hd}{body}</div>'
    else:
        body = (f'<div class="item">{_e(s["icon"])} {_e(s["label"])}</div><div class="win"><bdi>{_e(s["winner"] or "")}</bdi></div>'
                f'<div class="fact">{_e(s["line"])}</div>{note}'
                f'<div class="tot"><span>{_e(s["unit"]) or "TOTAL" if not m["rtl"] else _e(s["unit"]) or "סה״כ"}</span><b>{_e(s["figure"])}</b></div>')
    return f'<div class="paper">{hd}{body}<div class="bc"></div><div class="thx">wa2agent.link</div></div>'


# ------------------------------------------------ 3. cards: collectible player cards

CARDS_CSS = """
.th-cards{background:radial-gradient(circle,#ffffff22 1.2px,transparent 1.6px) 0 0/12px 12px,var(--c);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;font-family:"Rubik","Heebo",sans-serif;color:#fff}
.th-cards .card{width:286px;border-radius:18px;padding:7px;background:linear-gradient(135deg,#f7d774,#b8860b 30%,#fff2b0 50%,#b8860b 70%,#f7d774);box-shadow:0 20px 40px #0006;transform:rotate(-2deg)}
.th-cards .in{border-radius:12px;background:linear-gradient(160deg,hsl(var(--h) 70% 38%),#111 85%);padding:14px 16px 16px;position:relative;overflow:hidden}
.th-cards .in::after{content:"";position:absolute;inset:0;background:linear-gradient(115deg,#0000 30%,#ffffff30 45%,#0000 60%);pointer-events:none}
.th-cards .top{display:flex;justify-content:space-between;align-items:flex-start}
.th-cards .rating{font-size:44px;font-weight:900;line-height:.9}.th-cards .rl{font-size:11px;font-weight:700;opacity:.85}
.th-cards .ic{font-size:30px}
.th-cards .face{width:120px;height:120px;border-radius:50%;margin:6px auto 10px;display:grid;place-items:center;font-size:48px;font-weight:900;background:hsl(var(--h) 75% 55%);border:4px solid #fff;color:#111}
.th-cards .nm{text-align:center;font-size:24px;font-weight:900;line-height:1.1;overflow-wrap:anywhere}
.th-cards .aw{text-align:center;font-size:14px;font-weight:700;color:#f7d774;margin-top:4px;text-transform:uppercase;letter-spacing:.06em}
.th-cards[dir=rtl] .aw{letter-spacing:0}
.th-cards .ln{font-size:14px;text-align:center;margin-top:10px;line-height:1.35;opacity:.95}
.th-cards .note{max-width:300px;text-align:center;font-size:17px;font-weight:700;line-height:1.3;background:#0006;padding:8px 12px;border-radius:12px}
.th-cards .hl{font-size:15px;font-weight:800;text-transform:uppercase;letter-spacing:.1em;opacity:.9}
.th-cards[dir=rtl] .hl{letter-spacing:0}
.th-cards .grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;width:330px}
.th-cards .mini{border-radius:10px;padding:3px;background:linear-gradient(135deg,#f7d774,#b8860b)}
.th-cards .mini div{border-radius:8px;background:hsl(var(--h) 60% 30%);padding:8px;text-align:center}
.th-cards .mini b{display:block;font-size:15px;line-height:1.15;overflow-wrap:anywhere}.th-cards .mini span{font-size:11px;color:#f7d774;font-weight:700}
.th-cards .big{font-size:96px;line-height:1}.th-cards .bt{font-size:40px;font-weight:900;text-align:center;line-height:1.05;max-width:330px;overflow-wrap:anywhere}
.th-cards .rows{width:300px}.th-cards .rows .r{display:flex;justify-content:space-between;gap:8px;background:#0005;margin:5px 0;padding:8px 12px;border-radius:10px;font-weight:700}
.th-cards .qr{width:150px;height:150px;border-radius:10px}
.th-cards .prompt{background:#fff;color:#111;border-radius:12px;padding:10px 12px;font-size:16px;font-weight:600;max-width:320px;line-height:1.35}
.th-cards .bars{display:flex;align-items:flex-end;gap:4px;height:120px;width:300px}.th-cards .bars i{flex:1;background:#f7d774;border-radius:3px 3px 0 0}
"""
CARD_COLORS = ["#1b3a8a", "#8a1b4a", "#0f6b4f", "#5b2a86", "#9a4a00", "#14506b", "#7a1f1f", "#2d5a1b"]


def cards(s, i, n, m):
    k = s["kind"]
    note = f'<div class="note">{_e(s["note"])}</div>' if s["note"] else ""
    if s["winner"]:
        h = hue(s["winner"])
        return (f'<div class="hl">{_e(m["group"])} · {m["year"]}</div>'
                f'<div class="card" style="--h:{h}"><div class="in"><div class="top"><div><div class="rating">{_e(s["figure"])}</div>'
                f'<div class="rl">{_e(s["unit"])}</div></div><div class="ic">{_e(s["icon"])}</div></div>'
                f'<div class="face">{_e(initials(s["winner"]))}</div><div class="nm"><bdi>{_e(s["winner"])}</bdi></div>'
                f'<div class="aw">{_e(s["label"])}</div><div class="ln">{_e(s["line"])}</div></div></div>{note}')
    if k == "titles":
        g = "".join(f'<div class="mini" style="--h:{hue(a)}"><div><b><bdi>{_e(a)}</bdi></b><span>{_e(b)}</span></div></div>' for a, b in s["rows"])
        return f'<div class="hl">{_e(s["label"])}</div><div class="grid">{g}</div>'
    if k == "cta":
        return (f'<div class="hl">{_e(s["label"])}</div><div class="bt" style="font-size:28px">{_e(s["figure"])}</div>'
                f'{_prompt(s)}{qr_svg()}<div class="ln" style="font-size:13px">{_e(s["line"])}</div>')
    if k == "numbers":
        mx = max(v for _, v in s["bars"]) or 1
        bars = "".join(f'<i style="height:{v / mx * 100:.0f}%"></i>' for _, v in s["bars"])
        return (f'<div class="hl">{_e(s["label"])}</div><div class="bt" style="font-size:64px">{_e(s["figure"])}</div>'
                f'<div class="hl">{_e(s["unit"])}</div><div class="bars">{bars}</div><div class="ln" style="max-width:300px">{_e(s["line"])}</div>')
    if k == "emoji":
        return (f'<div class="hl">{_e(s["label"])}</div><div class="big" style="font-size:130px">{_e(s["figure"])}</div>'
                f'<div class="bt" style="font-size:22px">{_e(s["line"])}</div>{_rows(s["rows"])}')
    if k == "roast":
        return f'<div class="hl">{_e(s["label"])}</div><div class="bt" style="font-size:30px">{_e(s["note"])}</div>'
    big = "🎴" if k == "cover" else s["icon"]
    return (f'<div class="hl">{_e(s["label"])}</div><div class="big">{_e(big)}</div>'
            f'<div class="bt">{_e(s["figure"])}</div><div class="ln" style="font-size:17px">{_e(s["line"])}</div>{note}')


# ------------------------------------------------ 4. tabloid: the group's own newspaper

TABLOID_CSS = """
.th-tabloid{background:#efede6;color:#111;font-family:"Frank Ruhl Libre",Georgia,serif;padding:18px 18px 34px;display:flex;flex-direction:column}
.th-tabloid .mast{border-bottom:3px double #111;text-align:center;padding-bottom:6px}
.th-tabloid .mn{font-size:30px;font-weight:900;line-height:1;letter-spacing:-.01em}
.th-tabloid .md{display:flex;justify-content:space-between;font-family:"Heebo",Arial,sans-serif;font-size:11px;font-weight:700;border-top:1px solid #111;margin-top:6px;padding-top:4px}
.th-tabloid .kick{align-self:flex-start;margin-top:14px;background:#d71920;color:#fff;font-family:"Heebo",Arial,sans-serif;font-weight:800;font-size:14px;padding:3px 8px;text-transform:uppercase}
.th-tabloid[dir=rtl] .kick{text-transform:none}
.th-tabloid .hl{font-size:46px;font-weight:900;line-height:1.02;margin-top:8px;overflow-wrap:anywhere}
.th-tabloid .deck{font-family:"Heebo",Arial,sans-serif;font-size:17px;font-weight:600;line-height:1.35;margin-top:10px;border-bottom:1px solid #111;padding-bottom:10px}
.th-tabloid .photo{margin-top:12px;background:#111;color:#fff;display:grid;place-items:center;flex:1;min-height:150px;max-height:260px;font-size:88px;filter:grayscale(.2)}
.th-tabloid .cap{font-family:"Heebo",Arial,sans-serif;font-size:12px;margin-top:4px;font-style:italic}
.th-tabloid .col{font-size:17px;line-height:1.45;margin-top:10px}
.th-tabloid .col{border-inline-start:4px solid #d71920;padding-inline-start:10px;font-weight:700}
.th-tabloid .rows{margin-top:10px;font-family:"Heebo",Arial,sans-serif}.th-tabloid .rows .r{display:flex;justify-content:space-between;border-bottom:1px solid #111;padding:6px 0;font-weight:700;font-size:16px}
.th-tabloid .bars{display:flex;align-items:flex-end;gap:4px;height:130px;margin-top:12px;border-bottom:2px solid #111}.th-tabloid .bars i{flex:1;background:#111}.th-tabloid .bars i.pk{background:#d71920}
.th-tabloid .qr{width:140px;height:140px;margin-top:10px}
.th-tabloid .prompt{font-family:"Heebo",Arial,sans-serif;font-size:17px;font-weight:700;border:2px solid #111;padding:10px;margin-top:10px;background:#fff}
.th-tabloid .ad{display:flex;gap:12px;align-items:center;margin-top:6px}.th-tabloid .ad .cap{font-style:normal;font-size:13px}
"""


def tabloid(s, i, n, m):
    T = m["T"]
    name = "חדשות הקבוצה" if m["rtl"] else "The Group Chat Times"
    mast = (f'<div class="mast"><div class="mn">{name}</div><div class="md"><bdi>{_e(m["group"])}</bdi>'
            f'<span>{m["year"]} · {i + 1}/{n}</span></div></div>')
    k = s["kind"]
    col = f'<div class="col">{_e(s["note"])}</div>' if s["note"] else ""
    if k == "numbers":
        mx = max(v for _, v in s["bars"]) or 1
        bars = "".join(f'<i class="{"pk" if v == mx else ""}" style="height:{v / mx * 100:.0f}%"></i>' for _, v in s["bars"])
        body = (f'<div class="kick">{_e(s["label"])}</div><div class="hl">{_e(s["figure"])} {_e(s["unit"])}</div>'
                f'<div class="bars">{bars}</div><div class="deck">{_e(s["line"])}</div>')
    elif k in ("loudest", "titles"):
        hl = f'<div class="hl"><bdi>{_e(s["winner"])}</bdi></div><div class="deck">{_e(s["line"])}</div>' if s["winner"] else ""
        body = f'<div class="kick">{_e(s["label"])}</div>{hl}{_rows(s["rows"])}{col}'
    elif k == "emoji":
        body = (f'<div class="kick">{_e(s["label"])}</div><div class="photo" style="background:#fff;color:#111;height:190px;font-size:140px">{_e(s["figure"])}</div>'
                f'<div class="deck">{_e(s["line"])}</div>{_rows(s["rows"])}')
    elif k == "roast":
        body = f'<div class="kick">{_e(s["label"])}</div><div class="hl" style="font-size:36px">“{_e(s["note"])}”</div>'
    elif k == "cta":
        body = (f'<div class="kick">{_e(s["label"])}</div><div class="hl" style="font-size:34px">{_e(s["figure"])}</div>{_prompt(s)}'
                f'<div class="ad">{qr_svg("#111", "#efede6")}<div class="cap">{_e(s["line"])}</div></div>')
    elif k == "cover":
        body = (f'<div class="kick">{_e(s["label"])}</div><div class="hl" style="font-size:52px"><bdi>{_e(s["figure"])}</bdi></div>'
                f'<div class="deck">{_e(s["line"])}</div><div class="photo">{_e(s["icon"])}</div>')
    else:
        who = s["winner"] or s["figure"]
        body = (f'<div class="kick">{_e(s["label"])}</div><div class="hl"><bdi>{_e(who)}</bdi></div>'
                f'<div class="deck">{_e(s["line"])}</div><div class="photo">{_e(s["icon"])}</div>{col}')
    return mast + body


THEMES = {
    "chat": (CHAT_CSS, chat, None),
    "receipt": (RECEIPT_CSS, receipt, RECEIPT_COLORS),
    "cards": (CARDS_CSS, cards, CARD_COLORS),
    "tabloid": (TABLOID_CSS, tabloid, None),
    "pop": (pop.POP_CSS, pop.pop, None),
    "glow": (pop.POP_CSS + pop.VARIANT_CSS, pop.pop, None),
    "mesh": (pop.POP_CSS + pop.VARIANT_CSS, pop.pop, None),
    "sticker": (pop.POP_CSS + pop.STICKER_CSS, pop.pop, None),
}
FONTS = ("https://fonts.googleapis.com/css2?family=Fredoka:wght@500..700&family=Heebo:wght@400;600;700;800;900&family=Rubik:wght@600;700;900"
         "&family=Frank+Ruhl+Libre:wght@700;900&family=IBM+Plex+Mono:wght@500;700&" + pop.FONTS + "&display=swap")
BASE_CSS = """*{box-sizing:border-box;margin:0}
.slide{width:405px;height:720px;position:relative;overflow:hidden;border-radius:16px;flex:0 0 auto}
.slide .prog{position:absolute;z-index:5;top:6px;left:12px;right:12px;display:flex;gap:3px}
.slide .prog i{flex:1;height:3px;border-radius:2px;background:#0003}.slide .prog i.on{background:#0009}
.th-cards .prog i,.th-receipt .prog i{background:#fff5}.th-cards .prog i.on,.th-receipt .prog i.on{background:#fff}
.th-chat .prog i{background:#fff5}.th-chat .prog i.on{background:#fff}
bdi{unicode-bidi:isolate}
"""


def render_slides(stats, notes=None, theme="chat"):
    """Return (css, [section html]) for one theme."""
    lang, T, slides = build_slides(stats, notes)
    css, fn, colors = THEMES[theme]
    rtl = lang == "he"
    meta = dict(T=T, group=stats["group"], year=stats["year"], people=stats["totals"]["members_active"],
                messages=f'{stats["totals"]["messages"]:,}', rtl=rtl, qr=qr_svg())
    out = []
    for i, s in enumerate(slides):
        prog = "".join(f'<i class="{"on" if j <= i else ""}"></i>' for j in range(len(slides)))
        style = f' style="--c:{colors[i % len(colors)]}"' if colors else ""
        cls = f"th-{theme}"
        if theme == "pop":
            g, ink, acc = pop.palette(s["kind"])
            style = f' style="--g:{g};--i:{ink};--a:{acc}"'
        elif theme in pop.VARIANTS:
            cls = f"th-pop v-{theme}"
            style = f' style="{pop.variant_style(theme, s["kind"])}"'
        out.append(f'<section class="slide {cls}" dir="{"rtl" if rtl else "ltr"}" lang="{lang}"{style}>'
                   f'<div class="prog">{prog}</div>{fn(s, i, len(slides), meta)}</section>')
    return BASE_CSS + css, out


STORY_CSS = """
html,body{height:100%;background:#111;overflow:hidden}
body{display:flex;align-items:center;justify-content:center}
.story{position:relative;width:405px;height:720px;transform-origin:center;touch-action:manipulation;user-select:none;cursor:pointer}
.story .slide{position:absolute;inset:0;visibility:hidden}.story .slide.cur{visibility:visible}
body.all{overflow:auto;height:auto;display:block}
body.all .story{transform:none!important;width:auto;height:auto;display:flex;flex-direction:column;align-items:center;gap:24px;padding:24px 0}
body.all .story .slide{position:relative;inset:auto;visibility:visible}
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
if(/all/.test(location.hash)){document.body.classList.add('all');return;}
fit();addEventListener('resize',fit);
st.addEventListener('click',function(e){var r=st.getBoundingClientRect(),left=e.clientX<r.left+r.width/3;show(i+((left!==rtl)?-1:1));});
addEventListener('keydown',function(e){if(e.key==='ArrowRight')show(i+(rtl?-1:1));if(e.key==='ArrowLeft')show(i+(rtl?1:-1));if(e.key===' ')show(i+1);});
var m=/s=(\\d+)/.exec(location.hash);S[0].classList.add('cur');(document.fonts?document.fonts.ready:Promise.resolve()).then(function(){show(m?+m[1]-1:0)});
})();
"""


def render(stats, notes=None, theme="chat"):
    css, secs = render_slides(stats, notes, theme)
    lang = stats.get("lang", "en")
    title = _e(f'{stats["group"]} Wrapped {stats["year"]}')
    return (f'<!doctype html><html lang="{lang}" dir="{"rtl" if lang == "he" else "ltr"}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>'
            f'<link rel="stylesheet" href="{FONTS}"><style>{css}{STORY_CSS}</style></head><body>'
            '<div class="story">' + "\n".join(secs) + f'</div><script>{STORY_JS}</script></body></html>')
