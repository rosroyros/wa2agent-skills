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
import shutil
from pathlib import Path
import statistics
import sys
import unicodedata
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
LAUGH_RE = re.compile(r"(?:\b(?:ha){2,}h?\b|\b(?:he){2,}\b|\blo+l+\b|\blmao+\b|\brofl\b|ח{3,}|ه{3,}|😂|🤣|😹|💀)", re.I)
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


def _spread(items, k):
    """k items spread evenly across the year, so one busy week doesn't fill the sample."""
    if len(items) <= k:
        return items
    return [items[round(i * (len(items) - 1) / (k - 1))] for i in range(k)]


def award_samples(msgs, awards, k=8):
    """Real messages behind each award, so the jokes can come from what people actually wrote.

    Only text messages, cut to 200 characters. Awards without text behind them
    (voice notes, media, deleted messages) get no sample.
    """
    def line(m):
        return f'{m["sender"]} ({m["when"]:%d %b %H:%M}): {m["text"].strip()[:200]}'

    texts = [m for m in msgs if m["kind"] == "text" and m["text"].strip()]
    by = collections.defaultdict(list)
    for m in texts:
        by[m["sender"]].append(m)
    out = {}
    for key in ("loudest", "ghost"):
        who = awards.get(key)
        if who and by.get(who):
            out[key] = [line(m) for m in _spread([m for m in by[who] if len(m["text"].split()) >= 3] or by[who], k)]
    if awards.get("night_owl"):
        out["night_owl"] = [line(m) for m in _spread([m for m in by[awards["night_owl"]] if m["when"].hour < 5], k)]
    if awards.get("comedian"):
        who, pairs = awards["comedian"], []
        for a, b in zip(msgs, msgs[1:]):
            if a["sender"] == who and a["kind"] == "text" and b["kind"] == "text" and b["sender"] != who \
                    and LAUGH_RE.search(b["text"]) and (b["when"] - a["when"]).total_seconds() <= 300:
                pairs.append(f'{line(a)}  →  {b["sender"]}: {b["text"].strip()[:60]}')
        out["comedian"] = _spread(pairs, k)
    if awards.get("speed_demon"):
        who, pairs = awards["speed_demon"], []
        for a, b in zip(msgs, msgs[1:]):
            if b["sender"] == who and a["sender"] != who and a["kind"] == b["kind"] == "text" \
                    and (b["when"] - a["when"]).total_seconds() <= 60:
                pairs.append(f'{line(a)}  →  {line(b)}')
        out["speed_demon"] = _spread(pairs, k)
    if awards.get("essayist") and by.get(awards["essayist"]):
        m = max(by[awards["essayist"]], key=lambda m: len(WORD_RE.findall(m["text"])))
        out["essayist"] = [f'{m["sender"]} ({m["when"]:%d %b}): {m["text"].strip()[:600]}']
    return {key: v for key, v in out.items() if v}


def _laugh_only(t):
    """True when a message is just a laugh (חחח, 😂...) with at most a couple of words."""
    rest = re.sub(r"[\W\d_]+", " ", LAUGH_RE.sub("", t)).strip()
    return len(rest.split()) <= 2


def year_digest(msgs):
    """A few hundred real messages where the year's memories are likely to be, for the AI to read.

    1. Laugh moments: a laugh reply credits the last real message from someone else in the
       10 minutes before it. Each moment comes with the 2 messages before it, for context.
    2. The 5 busiest days, up to 30 messages each.
    3. Up to 8 messages from each month, spread across the month.
    Reactions (a 😂 tapped on a message) are not in exports, so laugh replies are all we see.
    """
    def line(m):
        return f'{m["when"]:%d %b %H:%M} {m["sender"]}: {m["text"].strip()[:220]}'.replace("\n", " / ")

    texts = [m for m in msgs if m["kind"] == "text" and m["text"].strip()]
    pos = {id(m): i for i, m in enumerate(texts)}
    laughs = collections.defaultdict(list)
    last_real = None
    for m in texts:
        if LAUGH_RE.search(m["text"]) and last_real and last_real["sender"] != m["sender"] \
                and (m["when"] - last_real["when"]).total_seconds() <= 600:
            laughs[id(last_real)].append((m["sender"], m))
        if not _laugh_only(m["text"]):
            last_real = m
    ranked = sorted(laughs.items(), key=lambda kv: (-len({s for s, _ in kv[1]}), -len(kv[1]), pos[kv[0]]))
    moments = []
    for k, who in ranked[:40]:
        i = pos[k]
        moments.append({
            "before": [line(x) for x in texts[max(0, i - 2):i]],
            "message": line(texts[i]),
            "laughs": [line(x) for _, x in who[:3]],
        })
    by_day = collections.defaultdict(list)
    for m in texts:
        by_day[m["when"].date()].append(m)
    busiest = sorted(by_day, key=lambda d: -len(by_day[d]))[:5]
    days = {d.isoformat(): [line(m) for m in _spread(by_day[d], 30)] for d in sorted(busiest)}
    by_month = collections.defaultdict(list)
    for m in texts:
        if len(m["text"].split()) >= 4:
            by_month[m["when"].month].append(m)
    months = {f"{mo:02d}": [line(m) for m in _spread(v, 8)] for mo, v in sorted(by_month.items())}
    return {"laugh_moments": moments, "busy_days": days, "months": months}


# Keep this vocabulary and the confidence threshold in sync with count.js.
LANGUAGE_WORDS = {
    "en": "the and you that this with for are have was but not what your from",
    "de": "der die das und ich ist nicht ein eine mit auf für wir haben auch",
    "fr": "les des une est que pour dans avec pas vous nous mais sur comme",
    "es": "los las una que para con por como pero estoy esta los del una",
    "pt": "uma que para com por não você mais como estou dos das aqui",
}
LANGUAGE_BY_WORD = collections.defaultdict(list)
for _lang, _words in LANGUAGE_WORDS.items():
    for _word in set(_words.split()):
        LANGUAGE_BY_WORD[_word].append(_lang)
LATIN_LETTER = r"(?=[^\W\d_])[A-Za-zÀ-ÖØ-öø-ÿĀ-ɏ]"
CYRILLIC_LETTER = r"(?=[^\W\d_])[\u0400-\u052f]"
ARABIC_LETTER = r"(?=[^\W\d_])[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff\ufb50-\ufdff\ufe70-\ufeff]"
DEFAULT_GROUP = {"en": "Our group", "de": "Unsere Gruppe", "fr": "Notre groupe", "es": "Nuestro grupo", "pt": "Nosso grupo", "he": "הקבוצה שלנו", "ar": "مجموعتنا", "ru": "Наша группа"}


def detect_language(hebrew, arabic, cyrillic, latin, scores):
    # Ties intentionally prefer Hebrew, then Arabic, then Cyrillic. That keeps
    # the existing Hebrew-over-Cyrillic behavior while mixed scripts choose the
    # one with the most letters instead of whichever check runs first.
    if hebrew > latin and hebrew >= arabic and hebrew >= cyrillic:
        return "he"
    if arabic > latin and arabic >= cyrillic:
        return "ar"
    if cyrillic > latin:
        return "ru"
    ranked = sorted(scores.items(), key=lambda item: -item[1])
    return ranked[0][0] if ranked[0][1] >= 3 and ranked[0][1] - ranked[1][1] >= 2 else "en"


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
        "laughs_received": 0, "reply_gaps": [], "emoji": collections.Counter(),
        "longest": 0, "longest_text": "", "first_seen": None, "last_seen": None,
    })
    by_day = collections.Counter()
    by_month = collections.Counter()
    by_hour = collections.Counter()
    group_emoji = collections.Counter()
    day_texts = collections.defaultdict(list)

    heb_chars = arabic_chars = cyr_chars = lat_chars = 0
    language_scores = dict.fromkeys(LANGUAGE_WORDS, 0)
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
            language_body = unicodedata.normalize("NFC", URL_RE.sub("", body))
            heb_chars += len(re.findall(r"[\u05d0-\u05ea]", language_body))
            arabic_chars += len(re.findall(ARABIC_LETTER, language_body))
            cyr_chars += len(re.findall(CYRILLIC_LETTER, language_body))
            lat_chars += len(re.findall(LATIN_LETTER, language_body))
            for word in re.findall(f"(?:{LATIN_LETTER})+", language_body):
                for lang in LANGUAGE_BY_WORD.get(word.lower(), ()):
                    language_scores[lang] += 1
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

    # Members seen only in system lines (added/joined) with zero messages.
    lurkers = set()
    for when, line in system:
        if when.year > year:
            continue
        jm = JOIN_RE.match(line)
        if jm:
            for who in re.split(r",\s*|\s+and\s+", jm.group("added") or jm.group("joined") or ""):
                who = _name(who)
                # Skip the exporter ("you") and WhatsApp's "and 4 others" summary.
                if who and who.lower() != "you" and not re.fullmatch(r"\d+ others?", who) and who not in people:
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
    # A silent member saved only as a phone number would put that number on a slide.
    named_lurkers = sorted(x for x in lurkers if not re.fullmatch(r"[+\d\s\u2010-\u2015()-]{7,}", x))
    awards = {
        "loudest": out_people[0]["name"],
        "ghost": (named_lurkers[0] if named_lurkers else (ghost["name"] if ghost else None)),
        "ghost_is_silent": bool(named_lurkers),
        "night_owl": (best("night", minimum=5) or {}).get("name"),
        "early_bird": (best("morning_starts") or {}).get("name"),
        "comedian": (best("laughs_received", minimum=5) or {}).get("name"),
        "essayist": (best("longest") or {}).get("name"),
        "voice_note_villain": (best("voice", minimum=3) or {}).get("name"),
        "media_machine": (best("media") or {}).get("name"),
        "speed_demon": (min(speed_pool, key=lambda x: x["median_reply_seconds"])["name"] if speed_pool else None),
        "regret_award": (best("deleted", minimum=2) or {}).get("name"),
    }

    dates = sorted(by_day)
    longest_silence = max(((b["when"] - a["when"]) for a, b in zip(msgs, msgs[1:])), default=dt.timedelta(0))
    lang = detect_language(heb_chars, arabic_chars, cyr_chars, lat_chars, language_scores)
    return {
        "tool": "whatsapp-wrapped", "version": VERSION,
        "group": name or guessed or DEFAULT_GROUP[lang],
        "year": year,
        "date_order": order,
        "lang": lang,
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
        "award_samples": award_samples(msgs, awards),
        "digest": year_digest(msgs),
        "notes_needed": {
            "busiest_day_topic": "What the busiest day was about, from busiest_day_sample (max 8 words).",
            "moments": "2-3 good memories of the year from digest: [{date, who, quote, line}]. "
                       "The quote must be an exact substring of that person's message on that date.",
            "award_lines": "Optional: {award_key: short funny line} for any award, max 12 words each, "
                           "built from award_samples. Name the real sender of any message described; "
                           "use the winner's own message, and quote exact substrings of that message. "
                           "Do not guess uncertain referents. Leave an award out if its messages give you nothing true and funny.",
            "speed_exchange": "Optional: {who, ask, ask_time, reply, reply_time} from one consecutive "
                              "award_samples.speed_demon pair. The asker is someone other than the winner; "
                              "the reply is the winner's next message. Use exact names, times and message substrings.",
        },
    }


# ---------------------------------------------------------------- render

def _e(x):
    return html.escape(str(x))




def render(stats, notes=None):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import themes
    return themes.render(stats, notes)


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
        import themes
        output_path = Path(args.out)
        caption_path = output_path.parent.resolve() / "caption.txt"
        if output_path.resolve() == caption_path or (caption_path.exists() and output_path.exists()
                and os.path.samefile(output_path, caption_path)):
            raise ValueError("Story output cannot be caption.txt")
        if caption_path.is_symlink():
            raise ValueError(f"Caption path is a symlink: {caption_path}")
        if caption_path.exists() and (not caption_path.is_file()
                or not themes.is_generated_caption(caption_path.read_text(encoding="utf-8"))):
            raise ValueError(f"Caption file already exists with unrelated content: {caption_path}")
        # Keep HTML and media export usable offline. Repeated renders may reuse
        # identical assets, but never overwrite an unrelated sidecar directory.
        source = Path(__file__).resolve().parent / "fonts"
        target = Path(args.out).resolve().parent / "wrapped-fonts"
        if target.exists():
            expected = {p.name: p.read_bytes() for p in source.iterdir()}
            if (not target.is_dir() or any(not p.is_file() for p in target.iterdir())
                    or {p.name: p.read_bytes() for p in target.iterdir()} != expected):
                raise ValueError(f"Font folder already exists with different files: {target}")
        else:
            shutil.copytree(source, target)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(render(stats, notes))
        flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(caption_path, flags, 0o666)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(themes.share_caption(stats, notes))
        print(f"Wrote {args.out} and {caption_path}")


if __name__ == "__main__":
    main()
