#!/usr/bin/env python3
"""WhatsApp Wrapped: year-in-review stats and slides for one WhatsApp group.

Usage:
  python3 wrapped.py analyze <export.txt|export.zip> [--year 2026] [--name "Group"] > stats.json
  python3 wrapped.py render stats.json [notes.json] -o wrapped.html

Standard library only. Everything runs on this computer; nothing is uploaded.
The numbers come from this script, so the agent never has to count by hand.
"""
import argparse
import collections
import datetime as dt
import html
import io
import json
import os
import re
import statistics
import sys
import zipfile

VERSION = "1.0"

# Invisible marks WhatsApp puts in exports: LRM/RLM, narrow no-break space,
# no-break space, BOM. They break naive regexes, so normalize them first.
INVISIBLE = dict.fromkeys(map(ord, "‎‏﻿‪‫‬‭‮"), None)
SPACES = {ord(" "): " ", ord(" "): " "}

# One line that starts a message. iPhone: "[31/12/2025, 21:41:07] Name: text"
# Android: "31/12/2025, 21:41 - Name: text". Date order and separators vary by
# phone language, so the date is captured raw and resolved later.
LINE_RE = re.compile(
    r"^\[?(?P<date>\d{1,4}[./-]\d{1,2}[./-]\d{1,4})[,.]?\s+"
    r"(?P<time>\d{1,2}[:.]\d{2}(?:[:.]\d{2})?)"
    r"(?:\s*(?P<ampm>[AaPp]\.?\s?[Mm]\.?))?\]?"
    r"(?:\s+-\s+|\s+)"
    r"(?P<rest>.*)$"
)
# "Name: text" (sender names can contain colons rarely; take the first ": ").
SENDER_RE = re.compile(r"^(?P<sender>[^:]{1,80}?):\s(?P<text>.*)$", re.S)

MEDIA_PATTERNS = {
    "voice": [r"^audio omitted$", r"^<attached: .*AUDIO.*>$", r"^PTT-\d+-WA\d+\.opus", r"\.opus \(file attached\)$"],
    "photo": [r"^image omitted$", r"^<attached: .*PHOTO.*>$", r"^IMG-\d+-WA\d+\.jpg", r"\.(jpe?g|png|webp) \(file attached\)$"],
    "video": [r"^video omitted$", r"^<attached: .*VIDEO.*>$", r"^VID-\d+-WA\d+\.mp4", r"\.mp4 \(file attached\)$"],
    "sticker": [r"^sticker omitted$", r"^<attached: .*STICKER.*>$", r"^STK-\d+-WA\d+\.webp"],
    "gif": [r"^GIF omitted$"],
    "document": [r"^document omitted$", r".* • \d+ pages? document omitted$"],
    "contact": [r"^Contact card omitted$", r"\.vcf \(file attached\)$"],
    "poll": [r"^POLL:"],
    "call": [r"^(Voice|Video) call\b", r"^Missed (voice|video) call\b"],
    "media": [r"^<Media omitted>$", r"^<[^<>\n]{2,40}>$"],  # Android without media: type unknown
}
MEDIA_RES = {k: [re.compile(p, re.I) for p in v] for k, v in MEDIA_PATTERNS.items()}
DELETED_RE = re.compile(r"^(This message was deleted|You deleted this message|הודעה זו נמחקה|מחקת את ההודעה הזו)\.?$", re.I)
EDITED_RE = re.compile(r"\s*<(This message was edited|ההודעה נערכה)>\s*$", re.I)
JOIN_RE = re.compile(r"^(?:(?P<by>.+?) added (?P<added>.+?)|(?P<joined>.+?) joined using (?:this group's invite link|a group link))\.?$")
LEFT_RE = re.compile(r"^(?:(?P<who>.+?) left|.+? removed (?P<removed>.+?))\.?$")
CREATED_RE = re.compile(r'created group [“"](?P<name>.+?)[”"]')

# Emoji: pictographic base, optional variation selector / skin tone, ZWJ joins;
# or a flag (two regional indicators); or a keycap.
_PICT = (
    "\U0001F300-\U0001F5FF\U0001F600-\U0001F64F\U0001F680-\U0001F6FF\U0001F700-\U0001F77F"
    "\U0001F780-\U0001F7FF\U0001F800-\U0001F8FF\U0001F900-\U0001F9FF\U0001FA00-\U0001FAFF"
    "☀-➿⌀-⏿⬀-⯿←-⇿〰〽㊗㊙©®‼⁉™ℹ"
    "\U0001F000-\U0001F2FF"
)
_MOD = "️\U0001F3FB-\U0001F3FF"
EMOJI_RE = re.compile(
    rf"(?:[\U0001F1E6-\U0001F1FF]{{2}})"
    rf"|(?:[0-9#*]️?⃣)"
    rf"|(?:[{_PICT}][{_MOD}]*(?:‍[{_PICT}][{_MOD}]*)*)"
)
SKIN = re.compile("[\U0001F3FB-\U0001F3FF]")
LAUGH_RE = re.compile(r"(?:\b(?:ha){2,}h?\b|\b(?:he){2,}\b|\blo+l+\b|\blmao+\b|\brofl\b|ח{3,}|😂|🤣|😹|💀)", re.I)
URL_RE = re.compile(r"https?://\S+")
WORD_RE = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)?", re.U)


def read_export(path):
    """Return (text, guessed_name) from a .txt or .zip export."""
    base = os.path.basename(path)
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as zf:
            txts = [n for n in zf.namelist() if n.lower().endswith(".txt") and not n.startswith("__MACOSX")]
            if not txts:
                sys.exit("No .txt chat file inside the zip.")
            txts.sort(key=lambda n: (os.path.basename(n) != "_chat.txt", -zf.getinfo(n).file_size))
            raw = zf.read(txts[0])
            inner = os.path.basename(txts[0])
    else:
        with open(path, "rb") as f:
            raw = f.read()
        inner = base
    text = raw.decode("utf-8-sig", errors="replace")
    name = None
    for candidate in (base, inner):
        m = re.match(r"^WhatsApp Chat (?:with |- )(.+?)(?:\.txt|\.zip)?$", candidate, re.I)
        if m:
            name = m.group(1)
            break
    return text, name


def _clean(line):
    return line.translate(INVISIBLE).translate(SPACES)


def _name(n):
    # WhatsApp prefixes people who are not in your contacts with "~ ".
    return re.sub(r"^~\s*", "", n.strip())


def split_messages(text):
    """Yield (date_raw, time_raw, ampm, rest) records; continuation lines are joined."""
    records = []
    for line in text.splitlines():
        line = line.lstrip("\ufeff")
        c = _clean(line)
        m = LINE_RE.match(c)
        if m:
            # iPhone marks system lines ("Dan added Sara") and media with an
            # invisible LRM right after "Name: ". Remember it before cleaning.
            raw_rest = line.translate(SPACES)
            k = raw_rest.find(": ")
            lrm = k >= 0 and raw_rest[k + 2:k + 3] == "\u200e"
            records.append([m.group("date"), m.group("time"), m.group("ampm"), m.group("rest"), lrm])
        elif records:
            records[-1][3] += "\n" + c
        # Lines before the first timestamp are ignored.
    return records


def resolve_date_order(dates):
    """Pick the date field order (dmy, mdy or ymd) that fits every date and
    keeps the chat in time order."""
    parts = [tuple(int(x) for x in re.split(r"[./-]", d)) for d in dates]
    if parts and all(p[0] > 31 for p in parts):
        return "ymd"
    can_dmy = all(p[1] <= 12 and p[0] <= 31 for p in parts)
    can_mdy = all(p[0] <= 12 and p[1] <= 31 for p in parts)
    if can_dmy and not can_mdy:
        return "dmy"
    if can_mdy and not can_dmy:
        return "mdy"

    def backsteps(order):
        prev, n = None, 0
        for p in parts:
            try:
                d = to_date(p, order)
            except ValueError:
                return 10 ** 9
            if prev and d < prev:
                n += 1
            prev = d
        return n

    return min(("dmy", "mdy"), key=backsteps)


def to_date(p, order):
    a, b, c = p
    if order == "ymd":
        y, m, d = a, b, c
    elif order == "dmy":
        d, m, y = a, b, c
    else:
        m, d, y = a, b, c
    if y < 100:
        y += 2000
    return dt.date(y, m, d)


def to_time(t, ampm):
    bits = [int(x) for x in re.split(r"[:.]", t)]
    h, mi = bits[0], bits[1]
    s = bits[2] if len(bits) > 2 else 0
    if ampm:
        pm = ampm.strip().lower().startswith("p")
        if h == 12:
            h = 0
        if pm:
            h += 12
    return dt.time(h, mi, s)


def classify_media(text):
    t = text.strip()
    for kind, res in MEDIA_RES.items():
        if any(r.search(t) for r in res):
            return kind
    return None


def parse(text):
    recs = split_messages(text)
    if not recs:
        sys.exit("No WhatsApp messages found. Is this a WhatsApp 'Export chat' .txt or .zip file?")
    order = resolve_date_order([r[0] for r in recs])
    messages, system = [], []
    for date_raw, time_raw, ampm, rest, lrm in recs:
        try:
            when = dt.datetime.combine(to_date(tuple(int(x) for x in re.split(r"[./-]", date_raw)), order), to_time(time_raw, ampm))
        except ValueError:
            continue
        m = SENDER_RE.match(rest)
        if not m:
            system.append((when, rest.strip()))
            continue
        sender, body = _name(m.group("sender")), m.group("text")
        edited = bool(EDITED_RE.search(body))
        body = EDITED_RE.sub("", body)
        if DELETED_RE.match(body.strip()):
            messages.append({"when": when, "sender": sender, "kind": "deleted", "text": ""})
            continue
        kind = classify_media(body)
        if kind is None and lrm:
            system.append((when, body.strip()))  # iPhone system line, "sender" is the group name
            continue
        kind = kind or "text"
        messages.append({"when": when, "sender": sender, "kind": kind, "text": body if kind == "text" else "", "edited": edited})
    return messages, system, order


def emojis_in(text):
    return [SKIN.sub("", e) for e in EMOJI_RE.findall(text)]


def analyze(path, year=None, name=None):
    text, guessed = read_export(path)
    messages, system, order = parse(text)
    for when, line in system:
        cm = CREATED_RE.search(line)
        if cm and not guessed:
            guessed = cm.group(1)
    years = collections.Counter(m["when"].year for m in messages)
    if year is None:
        year = max(years) if years else dt.date.today().year
    msgs = [m for m in messages if m["when"].year == year]
    if not msgs:
        sys.exit(f"No messages in {year}. Years in this export: {dict(sorted(years.items()))}")

    people = collections.defaultdict(lambda: {
        "messages": 0, "words": 0, "media": 0, "voice": 0, "photo": 0, "video": 0, "sticker": 0,
        "deleted": 0, "edited": 0, "links": 0, "night": 0, "morning_starts": 0, "laughs_given": 0,
        "laughs_received": 0, "killers": 0, "reply_gaps": [], "emoji": collections.Counter(),
        "longest": 0, "longest_text": "", "first_seen": None, "last_seen": None,
    })
    by_day = collections.Counter()
    by_month = collections.Counter()
    by_hour = collections.Counter()
    group_emoji = collections.Counter()
    day_texts = collections.defaultdict(list)

    heb_chars = lat_chars = 0
    prev = None
    for i, m in enumerate(msgs):
        p = people[m["sender"]]
        p["messages"] += 1
        day = m["when"].date()
        by_day[day] += 1
        by_month[m["when"].month] += 1
        by_hour[m["when"].hour] += 1
        p["first_seen"] = p["first_seen"] or m["when"].isoformat()
        p["last_seen"] = m["when"].isoformat()
        if m["when"].hour < 5:
            p["night"] += 1
        if prev is None or prev["when"].date() != day:
            p["morning_starts"] += 1
        if m["kind"] == "deleted":
            p["deleted"] += 1
        elif m["kind"] in ("poll", "call", "contact"):
            pass
        elif m["kind"] != "text":
            p["media"] += 1
            if m["kind"] in ("voice", "photo", "video", "sticker"):
                p[m["kind"]] += 1
        else:
            body = m["text"]
            heb_chars += len(re.findall(r"[\u0590-\u05FF]", body))
            lat_chars += len(re.findall(r"[A-Za-z]", body))
            words = len(WORD_RE.findall(URL_RE.sub("", body)))
            p["words"] += words
            p["links"] += len(URL_RE.findall(body))
            if m.get("edited"):
                p["edited"] += 1
            es = emojis_in(body)
            p["emoji"].update(es)
            group_emoji.update(es)
            if words > p["longest"]:
                p["longest"], p["longest_text"] = words, body.strip()
            if len(day_texts[day]) < 60:
                day_texts[day].append(f'{m["sender"]}: {body.strip()[:200]}')
            # A laugh from someone else within 5 minutes credits the joke teller.
            if LAUGH_RE.search(body) and prev and prev["sender"] != m["sender"] \
                    and (m["when"] - prev["when"]).total_seconds() <= 300:
                p["laughs_given"] += 1
                people[prev["sender"]]["laughs_received"] += 1
        if prev and prev["sender"] != m["sender"]:
            gap = (m["when"] - prev["when"]).total_seconds()
            if gap <= 3600:
                p["reply_gaps"].append(gap)
        prev = m

    # Conversation killer: last message before a silence of 12+ hours
    # (the 3 longest such silences of each person count).
    for a, b in zip(msgs, msgs[1:]):
        if (b["when"] - a["when"]).total_seconds() >= 12 * 3600:
            people[a["sender"]]["killers"] += 1

    # Members seen only in system lines (added/joined) with zero messages.
    lurkers = set()
    for when, line in system:
        if when.year > year:
            continue
        jm = JOIN_RE.match(line)
        if jm:
            for who in re.split(r",\s*|\s+and\s+", jm.group("added") or jm.group("joined") or ""):
                who = _name(who)
                if who and who != "you" and who not in people:
                    lurkers.add(who)
        lm = LEFT_RE.match(line)
        if lm:
            lurkers.discard(_name(lm.group("who") or lm.group("removed") or ""))

    total = len(msgs)
    out_people = []
    for name_, p in people.items():
        gaps = p.pop("reply_gaps")
        emo = p.pop("emoji")
        out_people.append(dict(
            p, name=name_, share=round(100 * p["messages"] / total, 1),
            median_reply_seconds=round(statistics.median(gaps)) if len(gaps) >= 5 else None,
            replies_counted=len(gaps),
            top_emoji=[[e, c] for e, c in emo.most_common(3)],
            longest_text=p["longest_text"][:280],
        ))
    out_people.sort(key=lambda x: -x["messages"])

    def best(key, reverse=True, minimum=1, pool=None):
        pool = [x for x in (pool or out_people) if x[key] is not None and x[key] >= minimum]
        if not pool:
            return None
        return sorted(pool, key=lambda x: (x[key], x["messages"]), reverse=reverse)[0]

    busiest_day, busiest_count = by_day.most_common(1)[0]
    active = [x for x in out_people if x["messages"] >= 1]
    speed_pool = [x for x in out_people if x["median_reply_seconds"] is not None]
    ghost = min(active, key=lambda x: (x["messages"], x["name"])) if len(active) > 1 else None
    awards = {
        "loudest": out_people[0]["name"],
        "ghost": (sorted(lurkers)[0] if lurkers else (ghost["name"] if ghost else None)),
        "ghost_is_silent": bool(lurkers),
        "night_owl": (best("night", minimum=5) or {}).get("name"),
        "early_bird": (best("morning_starts") or {}).get("name"),
        "comedian": (best("laughs_received", minimum=5) or {}).get("name"),
        "conversation_killer": (best("killers", minimum=3) or {}).get("name"),
        "essayist": (best("longest") or {}).get("name"),
        "voice_note_villain": (best("voice", minimum=3) or {}).get("name"),
        "media_machine": (best("media") or {}).get("name"),
        "speed_demon": (min(speed_pool, key=lambda x: x["median_reply_seconds"])["name"] if speed_pool else None),
        "regret_award": (best("deleted", minimum=2) or {}).get("name"),
    }

    dates = sorted(by_day)
    longest_silence = max(((b["when"] - a["when"]) for a, b in zip(msgs, msgs[1:])), default=dt.timedelta(0))
    return {
        "tool": "whatsapp-wrapped", "version": VERSION,
        "group": name or guessed or "Our group",
        "year": year,
        "date_order": order,
        "lang": "he" if heb_chars > lat_chars else "en",
        "voice_notes_known": any(m["kind"] == "voice" for m in msgs) or not any(m["kind"] == "media" for m in msgs),
        "totals": {
            "messages": total,
            "words": sum(x["words"] for x in out_people),
            "media": sum(x["media"] for x in out_people),
            "voice": sum(x["voice"] for x in out_people),
            "members_active": len(out_people),
            "silent_members": sorted(lurkers),
            "days_active": len(by_day),
            "first_date": dates[0].isoformat(), "last_date": dates[-1].isoformat(),
            "busiest_day": busiest_day.isoformat(), "busiest_day_messages": busiest_count,
            "busiest_hour": by_hour.most_common(1)[0][0],
            "longest_silence_hours": round(longest_silence.total_seconds() / 3600, 1),
        },
        "by_month": [by_month.get(i, 0) for i in range(1, 13)],
        "by_hour": [by_hour.get(i, 0) for i in range(24)],
        "group_top_emoji": [[e, c] for e, c in group_emoji.most_common(5)],
        "people": out_people,
        "awards": awards,
        "busiest_day_sample": day_texts.get(busiest_day, [])[:60],
        "notes_needed": {
            "roast": "One kind, funny sentence about this group's year (max 20 words).",
            "busiest_day_topic": "What the busiest day was about, from busiest_day_sample (max 8 words).",
            "award_lines": "Optional: {award_key: short funny line} for any award, max 12 words each.",
        },
    }


# ---------------------------------------------------------------- render

def _e(x):
    return html.escape(str(x))




MONTHS = {"en": "J F M A M J J A S O N D".split(), "he": "ינו פבר מרץ אפר מאי יונ יול אוג ספט אוק נוב דצמ".split()}
MONTH_NAMES = {
    "en": "January February March April May June July August September October November December".split(),
    "he": "ינואר פברואר מרץ אפריל מאי יוני יולי אוגוסט ספטמבר אוקטובר נובמבר דצמבר".split(),
}
THEMES = [
    ("#1ed760", "#06301a"), ("#ff4f9a", "#3a0b25"), ("#8b6cff", "#170e45"), ("#ffc21a", "#3d2a00"),
    ("#19c8ff", "#002a3d"), ("#ff7a3d", "#3d1600"), ("#c6ff00", "#283300"), ("#ff4545", "#3d0000"),
]

# Slide text in English and Hebrew. {x} fields are filled from stats.
L = {
    "en": {
        "cover_k": "{year} Wrapped", "cover_sub": "{messages} messages. {people} people. One group chat.",
        "cover_tag": "Let's see what you did this year.",
        "numbers_k": "The year in numbers", "numbers_sub": "messages, {words} words, {days} active days. Peak month: {month}.",
        "peak_k": "Peak chaos day", "peak_sub": "{n} messages in one day.", "peak_tag": "Nobody has recovered.",
        "loudest_k": "The Loudest", "loudest_sub": "{n} messages. {share}% of everything said.", "loudest_tag": "Carried this group on their back.",
        "ghost_k": "The Ghost", "ghost_sub0": "0 messages all year.", "ghost_sub": "{n} messages all year.", "ghost_tag": "We know you are reading this.",
        "emoji_k": "Emoji of the year", "emoji_sub": "Used {n} times.",
        "night_k": "The Night Owl", "night_sub": "{n} messages between midnight and 5 am.", "night_tag": "Go to sleep.",
        "comedian_k": "The Comedian", "comedian_sub": "Made the group laugh {n} times.", "comedian_tag": "Every haha, lol and 😂 right after them counted.",
        "killer_k": "Conversation Killer", "killer_sub": "Had the last word before the group went quiet {n} times.", "killer_tag": "Nobody knew what to say after that.",
        "speed_k": "Speed Demon", "speed_sub": "Typical reply time: {t}.", "speed_tag": "Phone permanently in hand.",
        "voice_k": "Voice Note Villain", "voice_sub": "{n} voice notes. Nobody listened to all of them.", "voice_tag": "Could have been a text.",
        "media_k": "Media Machine", "media_sub": "{n} photos, videos and voice notes.", "media_tag": "Your gallery is full because of them.",
        "essay_k": "The Essayist", "essay_sub": "Longest message: {n} words.", "essay_tag": "Some of us are still reading it.",
        "regret_k": "Most Regrets", "regret_sub": "Deleted {n} messages.", "regret_tag": "We saw. We remember.",
        "titles_k": "Everyone gets a title",
        "roast_k": "{group} in one sentence", "roast": "Chaotic, loud, and somehow it all worked out.",
        "end_k": "Made by an AI agent", "end_big": "Get your group's Wrapped",
        "end_sub": "Export the chat, send it to your AI, ask for a WhatsApp Wrapped.",
        "end_tag": "Want it live all year? Connect WhatsApp to your agent at <b>wa2agent.link</b>",
        "sec": "{n} sec", "min": "{n} min", "hour": "{n} h",
        "t_messages": "Most messages", "t_night": "Night shift", "t_morning_starts": "Opens the day",
        "t_laughs_received": "Funniest", "t_killers": "Last word", "t_voice": "Voice notes",
        "t_media": "Photo dump", "t_longest": "Long reads", "t_deleted": "Delete button", "t_links": "Link sharer",
        "t_speed": "Fastest reply", "t_quiet": "Mystery member", "t_rank": "#{n} in messages",
    },
    "he": {
        "cover_k": "סיכום {year}", "cover_sub": "{messages} הודעות. {people} אנשים. קבוצה אחת.",
        "cover_tag": "בואו נראה מה עשיתם השנה.",
        "numbers_k": "השנה במספרים", "numbers_sub": "הודעות, {words} מילים, {days} ימים פעילים. החודש הכי עמוס: {month}.",
        "peak_k": "יום הכאוס", "peak_sub": "{n} הודעות ביום אחד.", "peak_tag": "אף אחד עוד לא התאושש.",
        "loudest_k": "הכי רועש/ת", "loudest_sub": "{n} הודעות. {share}% מכל מה שנאמר.", "loudest_tag": "סחב/ה את הקבוצה על הגב.",
        "ghost_k": "רוח הרפאים", "ghost_sub0": "0 הודעות כל השנה.", "ghost_sub": "{n} הודעות כל השנה.", "ghost_tag": "אנחנו יודעים שאת/ה קורא/ת את זה.",
        "emoji_k": "האימוג'י של השנה", "emoji_sub": "{n} פעמים.",
        "night_k": "ינשוף הלילה", "night_sub": "{n} הודעות בין חצות לחמש בבוקר.", "night_tag": "לכו לישון.",
        "comedian_k": "הקומיקאי/ת", "comedian_sub": "הצחיק/ה את הקבוצה {n} פעמים.", "comedian_tag": "ספרנו כל חחח ו-😂 שבא מיד אחרי.",
        "killer_k": "רוצח/ת השיחות", "killer_sub": "המילה האחרונה לפני שהקבוצה שתקה, {n} פעמים.", "killer_tag": "אחרי זה אף אחד לא ידע מה לענות.",
        "speed_k": "הכי מהיר/ה", "speed_sub": "זמן תגובה רגיל: {t}.", "speed_tag": "הטלפון ביד תמיד.",
        "voice_k": "מלך/מלכת ההקלטות", "voice_sub": "{n} הודעות קוליות. אף אחד לא שמע את כולן.", "voice_tag": "יכול היה להיות טקסט.",
        "media_k": "מכונת המדיה", "media_sub": "{n} תמונות, סרטונים והקלטות.", "media_tag": "הגלריה מלאה בגללם.",
        "essay_k": "כותב/ת המגילות", "essay_sub": "ההודעה הכי ארוכה: {n} מילים.", "essay_tag": "חלק מאיתנו עוד קוראים.",
        "regret_k": "הכי הרבה חרטות", "regret_sub": "מחק/ה {n} הודעות.", "regret_tag": "ראינו. אנחנו זוכרים.",
        "titles_k": "לכל אחד יש תואר",
        "roast_k": "{group} במשפט אחד", "roast": "כאוס, רעש, ואיכשהו הכל הסתדר.",
        "end_k": "נוצר על ידי סוכן AI", "end_big": "רוצים סיכום לקבוצה שלכם?",
        "end_sub": "מייצאים את הצ'אט, שולחים ל-AI שלכם, ומבקשים WhatsApp Wrapped.",
        "end_tag": "רוצים את זה חי כל השנה? חברו את הוואטסאפ לסוכן שלכם ב-<b>wa2agent.link</b>",
        "sec": "{n} שניות", "min": "{n} דקות", "hour": "{n} שעות",
        "t_messages": "הכי הרבה הודעות", "t_night": "משמרת לילה", "t_morning_starts": "פותח/ת את היום",
        "t_laughs_received": "הכי מצחיק/ה", "t_killers": "המילה האחרונה", "t_voice": "הקלטות",
        "t_media": "מציף/ה בתמונות", "t_longest": "הודעות ארוכות", "t_deleted": "כפתור המחיקה", "t_links": "שולח/ת לינקים",
        "t_speed": "תגובה הכי מהירה", "t_quiet": "דמות מסתורית", "t_rank": "מקום {n} בהודעות",
    },
}
ICONS = {"cover": "🎉", "numbers": "📊", "peak": "🌋", "loudest": "📣", "ghost": "👻", "night": "🦉", "comedian": "🤡",
         "killer": "🔪", "speed": "⚡", "voice": "🎙️", "media": "📸", "essay": "📜", "regret": "🫣", "titles": "🏆", "roast": "🔥", "end": "✨"}
# A title needs real evidence: 2 night messages is not a "night shift".
TITLE_MIN = {"night": 5, "laughs_received": 5, "killers": 3, "voice": 5, "deleted": 2, "links": 3, "media": 5}
TITLE_STATS = ["messages", "laughs_received", "night", "voice", "media", "killers", "morning_starts", "longest", "deleted", "links"]


def _fmt_secs(s, T):
    if s is None:
        return "-"
    if s < 60:
        return T["sec"].format(n=int(s))
    if s < 3600:
        return T["min"].format(n=round(s / 60))
    return T["hour"].format(n=f"{s / 3600:.1f}")


def titles(stats):
    """Give every member one true superlative: the stat where they rank best."""
    people = stats["people"]
    out = []
    for p in people:
        best = None
        for prio, key in enumerate(TITLE_STATS + ["speed"]):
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
            out.append((p["name"], "rank" if rank < len(people) / 2 else "quiet", rank + 1))
    return out


def render(stats, notes=None):
    notes = notes or {}
    lang = notes.get("lang") or stats.get("lang") or "en"
    T = L.get(lang, L["en"])
    lines = notes.get("award_lines", {}) or {}
    t = stats["totals"]
    P = {p["name"]: p for p in stats["people"]}
    a = stats["awards"]
    slides = []

    def slide(icon, kicker, big, sub="", extra=""):
        slides.append((ICONS.get(icon, ""), kicker, big, sub, extra))

    def tag(key, fallback_key):
        return f'<div class="tag">{_e(lines.get(key) or T[fallback_key])}</div>'

    year = stats["year"]
    slide("cover", T["cover_k"].format(year=year), _e(stats["group"]),
          T["cover_sub"].format(messages=f"{t['messages']:,}", people=t["members_active"]), f'<div class="tag">{_e(T["cover_tag"])}</div>')
    peak = max(stats["by_month"]) or 1
    bars = "".join(
        f'<div class="bar"><div class="fill" style="height:{v / peak * 100:.0f}%"></div><span>{m}</span></div>'
        for m, v in zip(MONTHS[lang if lang in MONTHS else "en"], stats["by_month"]))
    month = MONTH_NAMES[lang if lang in MONTH_NAMES else "en"][stats["by_month"].index(max(stats["by_month"]))]
    slide("numbers", T["numbers_k"], f"{t['messages']:,}",
          T["numbers_sub"].format(words=f"{t['words']:,}", days=t["days_active"], month=month), f'<div class="bars">{bars}</div>')
    busy = dt.date.fromisoformat(t["busiest_day"])
    slide("peak", T["peak_k"], f"{busy.day} {MONTH_NAMES[lang if lang in MONTH_NAMES else 'en'][busy.month - 1]}",
          T["peak_sub"].format(n=t["busiest_day_messages"]), f'<div class="tag">{_e(notes.get("busiest_day_topic") or T["peak_tag"])}</div>')
    rows = "".join(
        f'<div class="row"><span class="n">{i + 1}</span><span class="who">{_e(p["name"])}</span><span class="v">{p["messages"]:,}</span></div>'
        for i, p in enumerate(stats["people"][:5]))
    lp = P[a["loudest"]]
    slide("loudest", T["loudest_k"], _e(a["loudest"]), T["loudest_sub"].format(n=f"{lp['messages']:,}", share=lp["share"]),
          f'<div class="list">{rows}</div>' + tag("loudest", "loudest_tag"))
    if a["ghost"]:
        n = 0 if a["ghost_is_silent"] else P[a["ghost"]]["messages"]
        slide("ghost", T["ghost_k"], _e(a["ghost"]), T["ghost_sub0"] if n == 0 else T["ghost_sub"].format(n=n), tag("ghost", "ghost_tag"))
    if stats["group_top_emoji"]:
        e0 = stats["group_top_emoji"][0]
        rest = "".join(f'<span class="em">{_e(e)}<small>{c:,}</small></span>' for e, c in stats["group_top_emoji"][1:])
        slide("none", T["emoji_k"], f'<span class="huge">{_e(e0[0])}</span>', T["emoji_sub"].format(n=f"{e0[1]:,}"), f'<div class="ems">{rest}</div>')
    for key, icon, kk, stat in [("night_owl", "night", "night", "night"), ("comedian", "comedian", "comedian", "laughs_received"),
                                ("conversation_killer", "killer", "killer", "killers")]:
        if a.get(key):
            slide(icon, T[f"{kk}_k"], _e(a[key]), T[f"{kk}_sub"].format(n=P[a[key]][stat]), tag(key, f"{kk}_tag"))
    if a["speed_demon"]:
        slide("speed", T["speed_k"], _e(a["speed_demon"]), T["speed_sub"].format(t=_fmt_secs(P[a["speed_demon"]]["median_reply_seconds"], T)),
              tag("speed_demon", "speed_tag"))
    if a["voice_note_villain"] and stats["voice_notes_known"]:
        slide("voice", T["voice_k"], _e(a["voice_note_villain"]), T["voice_sub"].format(n=P[a["voice_note_villain"]]["voice"]),
              tag("voice_note_villain", "voice_tag"))
    elif a["media_machine"]:
        slide("media", T["media_k"], _e(a["media_machine"]), T["media_sub"].format(n=P[a["media_machine"]]["media"]),
              tag("media_machine", "media_tag"))
    if a["essayist"]:
        slide("essay", T["essay_k"], _e(a["essayist"]), T["essay_sub"].format(n=P[a["essayist"]]["longest"]), tag("essayist", "essay_tag"))
    if a["regret_award"]:
        slide("regret", T["regret_k"], _e(a["regret_award"]), T["regret_sub"].format(n=P[a["regret_award"]]["deleted"]),
              tag("regret_award", "regret_tag"))
    trows = "".join(f'<div class="row"><span class="who">{_e(n)}</span><span class="v">{_e(T["t_" + k].format(n=r))}</span></div>'
                    for n, k, r in titles(stats)[:8])
    slide("titles", T["titles_k"], "", "", f'<div class="list">{trows}</div>')
    slide("roast", T["roast_k"].format(group=stats["group"]), "", "", f'<div class="quote">{_e(notes.get("roast") or T["roast"])}</div>')
    slide("end", T["end_k"], _e(T["end_big"]), T["end_sub"], f'<div class="tag">{T["end_tag"]}</div>')

    parts = []
    n = len(slides)
    for i, (icon, kicker, big, sub, extra) in enumerate(slides):
        fg, bg = THEMES[i % len(THEMES)]
        prog = "".join(f'<i class="{"on" if j <= i else ""}"></i>' for j in range(n))
        sticker = f'<div class="sticker">{icon}</div>' if icon else ""
        parts.append(
            f'<section class="slide" dir="{"rtl" if lang == "he" else "ltr"}" style="--fg:{fg};--bg:{bg}">'
            f'<div class="prog">{prog}</div>{sticker}<div class="k">{_e(kicker)}</div>'
            f'<div class="big" dir="auto">{big}</div><div class="sub">{_e(sub)}</div>{extra}'
            f'<div class="foot"><span dir="auto">{_e(stats["group"])} · {year}</span><span>wa2agent.link</span></div></section>')
    return PAGE.replace("{{TITLE}}", _e(f"{stats['group']} Wrapped {year}")).replace("{{LANG}}", lang).replace("{{SLIDES}}", "\n".join(parts))

PAGE = """<!doctype html><html lang="{{LANG}}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{TITLE}}</title><style>
*{box-sizing:border-box;margin:0}body{background:#111;font-family:-apple-system,"Segoe UI",Roboto,"Noto Sans Hebrew",Arial,sans-serif;color:#fff;display:flex;flex-direction:column;align-items:center;gap:24px;padding:24px 0}
.slide{width:min(100vw,405px);aspect-ratio:9/16;background:radial-gradient(120% 80% at 80% 0%,var(--fg) 0%,var(--bg) 60%,#000 100%);border-radius:18px;padding:40px 28px;position:relative;overflow:hidden;display:flex;flex-direction:column;justify-content:center;gap:14px}
.k{font-size:15px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--fg);filter:brightness(1.4)}
.big{font-size:56px;font-weight:900;line-height:1;word-break:break-word}.huge{font-size:120px}
.sub{font-size:19px;font-weight:600;opacity:.92;line-height:1.3}
.tag{font-size:16px;background:rgba(255,255,255,.12);padding:10px 14px;border-radius:12px;line-height:1.35}
.quote{font-size:30px;font-weight:800;line-height:1.2}
.list{display:flex;flex-direction:column;gap:6px}.row{display:flex;gap:10px;font-size:18px;font-weight:700;background:rgba(0,0,0,.25);padding:8px 12px;border-radius:10px}
.row .who{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.row .n{color:var(--fg);width:18px}
.bars{display:flex;align-items:flex-end;gap:5px;height:160px}.bar{flex:1;height:100%;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:4px}
.fill{width:100%;background:var(--fg);border-radius:4px 4px 0 0;min-height:2px}.bar span{font-size:11px;opacity:.8}
.ems{display:flex;gap:14px;font-size:44px}.em small{font-size:13px;display:block;text-align:center;opacity:.8}
.prog{position:absolute;top:14px;left:16px;right:16px;display:flex;gap:4px}.prog i{flex:1;height:3px;border-radius:2px;background:rgba(255,255,255,.25)}.prog i.on{background:#fff}
.sticker{font-size:64px;line-height:1;transform:rotate(-8deg);align-self:flex-start;filter:drop-shadow(0 6px 14px rgba(0,0,0,.4))}
.foot{position:absolute;bottom:16px;left:28px;right:28px;display:flex;justify-content:space-between;font-size:12px;opacity:.7}
</style></head><body>
{{SLIDES}}
</body></html>"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("analyze")
    a1.add_argument("export")
    a1.add_argument("--year", type=int)
    a1.add_argument("--name")
    a2 = sub.add_parser("render")
    a2.add_argument("stats")
    a2.add_argument("notes", nargs="?")
    a2.add_argument("-o", "--out", default="wrapped.html")
    args = ap.parse_args()
    if args.cmd == "analyze":
        json.dump(analyze(args.export, args.year, args.name), sys.stdout, ensure_ascii=False, indent=1)
        print()
    else:
        with open(args.stats, encoding="utf-8") as f:
            stats = json.load(f)
        notes = None
        if args.notes:
            with open(args.notes, encoding="utf-8") as f:
                notes = json.load(f)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(render(stats, notes))
        print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
