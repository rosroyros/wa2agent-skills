#!/usr/bin/env python3
"""Make synthetic WhatsApp exports with known true stats.

Writes, for each phone format, an export file plus truth.json computed from
the generated events (not by parsing the export), so the parser is checked
against an independent answer.

  python3 gen_exports.py OUTDIR [--seed 7]
"""
import argparse
import collections
import datetime as dt
import json
import os
import random
import re
import zipfile

LRM, NNBSP = "‎", " "

EN_MEMBERS = {
    # name: (weight, night_bias, media_rate, voice_rate, emoji palette)
    "Dana Levi": (40, 0.02, 0.10, 0.02, ["😂", "❤️", "👍🏽"]),
    "Mom ❤️": (25, 0.00, 0.15, 0.25, ["🙏", "❤️", "😘"]),
    "Josh": (18, 0.30, 0.05, 0.00, ["💀", "🔥"]),
    "Noa K.": (10, 0.01, 0.05, 0.05, ["✨", "🥹", "👨‍👩‍👧"]),
    "Ben": (4, 0.00, 0.30, 0.00, ["🇮🇱", "👍"]),
    "Tal": (1, 0.00, 0.00, 0.00, []),
}
HE_MEMBERS = {
    "דנה": (40, 0.02, 0.10, 0.05, ["😂", "❤️"]),
    "אמא": (30, 0.00, 0.10, 0.20, ["🙏", "😘"]),
    "יוסי": (20, 0.35, 0.05, 0.00, ["🔥", "💀"]),
    "נועה": (8, 0.00, 0.05, 0.00, ["✨"]),
    "בן": (2, 0.00, 0.20, 0.00, ["👍"]),
}
EN_TEXT = ["who's bringing the cake?", "Note: bring 20₪ for the gift", "running late, sorry", "did anyone see the email from school",
           "ok", "sounds good", "can someone pick up Maya at 4?", "I'll be there at 7", "https://example.com/doc see this",
           "what time tomorrow", "lunch on Saturday?", "parking is impossible here"]
HE_TEXT = ["מי מביא עוגה?", "מחר בשמונה", "מישהו יכול לאסוף?", "סבבה", "אוקיי", "תזכירו לי מחר", "איפה נפגשים?"]
LAUGHS_EN = ["hahaha", "lol", "😂😂", "hahah that's so true"]
LAUGHS_HE = ["חחחח", "חחחחחח מת", "😂"]

FORMATS = {
    "ios_us": dict(lang="en", ios=True, fmt=lambda t: f"[{t.month}/{t.day}/{t:%y}, {t.hour % 12 or 12}:{t:%M:%S}{NNBSP}{'PM' if t.hour >= 12 else 'AM'}]"),
    "ios_eu": dict(lang="en", ios=True, fmt=lambda t: f"[{t:%d/%m/%Y}, {t:%H:%M:%S}]"),
    "ios_de": dict(lang="en", ios=True, fmt=lambda t: f"[{t:%d.%m.%y}, {t:%H:%M:%S}]"),
    "android_us": dict(lang="en", ios=False, fmt=lambda t: f"{t.month}/{t.day}/{t:%y}, {t.hour % 12 or 12}:{t:%M}{NNBSP}{'PM' if t.hour >= 12 else 'AM'} -"),
    "android_eu": dict(lang="en", ios=False, fmt=lambda t: f"{t:%d/%m/%Y}, {t:%H:%M} -"),
    "android_he": dict(lang="he", ios=False, fmt=lambda t: f"{t.day}.{t.month}.{t:%Y}, {t:%H:%M} -"),
}


def make_events(rng, members, texts, laughs, year=2026):
    names = list(members)
    weights = [members[n][0] for n in names]
    events = []
    t = dt.datetime(year - 1, 12, 20, 9, 0)
    end = dt.datetime(year, 12, 8, 22, 0)
    party = dt.date(year, 6, 14)  # planted busiest day
    while t < end:
        if t.date() == party:
            step = rng.randint(20, 200)
        else:
            step = rng.choice([30, 90, 300, 900, 3600, 3 * 3600, 9 * 3600, 20 * 3600])
        t += dt.timedelta(seconds=step)
        who = rng.choices(names, weights)[0]
        _, night, media, voice, emo = members[who]
        if rng.random() < night:
            t = t.replace(hour=rng.randint(0, 4))
            if events and t < events[-1]["when"]:
                t = events[-1]["when"] + dt.timedelta(minutes=1)
        r = rng.random()
        if r < voice:
            kind, text = "voice", ""
        elif r < voice + media:
            kind, text = rng.choice(["photo", "video", "sticker"]), ""
        elif r < voice + media + 0.01:
            kind, text = "deleted", ""
        else:
            kind = "text"
            text = rng.choice(texts)
            if emo and rng.random() < 0.5:
                text += " " + "".join(rng.choice(emo) for _ in range(rng.randint(1, 2)))
            if rng.random() < 0.03:
                text += "\n" + "\n".join(rng.choice(texts) for _ in range(rng.randint(2, 30)))
        events.append({"when": t.replace(microsecond=0), "sender": who, "kind": kind, "text": text})
        # Josh / יוסי is the comedian: others laugh right after him.
        if who in ("Josh", "יוסי") and rng.random() < 0.6:
            t += dt.timedelta(seconds=rng.randint(10, 200))
            other = rng.choice([n for n in names if n != who])
            events.append({"when": t.replace(microsecond=0), "sender": other, "kind": "text", "text": rng.choice(laughs)})
    return events


def truth(events, year, silent):
    ev = [e for e in events if e["when"].year == year]
    count = collections.Counter(e["sender"] for e in ev)
    night = collections.Counter(e["sender"] for e in ev if e["when"].hour < 5)
    voice = collections.Counter(e["sender"] for e in ev if e["kind"] == "voice")
    media = collections.Counter(e["sender"] for e in ev if e["kind"] in ("voice", "photo", "video", "sticker"))
    day = collections.Counter(e["when"].date() for e in ev)
    emo = collections.Counter()
    for e in ev:
        for ch in ["😂", "❤️", "👍", "🙏", "😘", "💀", "🔥", "✨", "🥹", "👨‍👩‍👧", "🇮🇱"]:
            emo[ch] += e["text"].count(ch) if ch != "👍" else e["text"].count("👍")
    longest = max((e for e in ev if e["kind"] == "text"), key=lambda e: len(re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)?", re.sub(r"https?://\S+", "", e["text"]))))
    return {
        "year": year,
        "messages": len(ev),
        "per_person": dict(count),
        "loudest": count.most_common(1)[0][0],
        "ghost": silent,
        "night_owl": night.most_common(1)[0][0],
        "voice_top": voice.most_common(1)[0][0] if voice else None,
        "media_per_person": dict(media),
        "busiest_day": day.most_common(1)[0][0].isoformat(),
        "busiest_day_messages": day.most_common(1)[0][1],
        "top_emoji": emo.most_common(1)[0][0],
        "essayist": longest["sender"],
    }


def render_line(e, f, group):
    ts = f["fmt"](e["when"])
    ios, he = f["ios"], f["lang"] == "he"
    if e["kind"] == "system":
        return f"{ts} {group}: {LRM}{e['text']}" if ios else f"{ts} {e['text']}"
    if e["kind"] == "text":
        body = e["text"]
    elif e["kind"] == "deleted":
        body = (LRM + "This message was deleted.") if ios else ("הודעה זו נמחקה" if he else "This message was deleted")
    elif ios:
        body = LRM + {"voice": "audio omitted", "photo": "image omitted", "video": "video omitted", "sticker": "sticker omitted"}[e["kind"]]
    else:
        body = "<המדיה לא נכללה>" if he else "<Media omitted>"
    return f"{ts} {e['sender']}: {body}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    for name, f in FORMATS.items():
        rng = random.Random(f"{args.seed}-{name}")
        he = f["lang"] == "he"
        members = HE_MEMBERS if he else EN_MEMBERS
        group = "משפחה 🏠" if he else "Family Chaos 🏠"
        events = make_events(rng, members, HE_TEXT if he else EN_TEXT, LAUGHS_HE if he else LAUGHS_EN)
        silent = "אורי" if he else "Uri"
        first = events[0]["when"] - dt.timedelta(days=1)
        added_by = list(members)[0]
        system = [
            {"when": first, "kind": "system", "text": "Messages and calls are end-to-end encrypted. Only people in this chat can read, listen to, or share them."},
            {"when": first + dt.timedelta(minutes=1), "kind": "system", "text": f"{added_by} added {silent}"},
        ]
        lines = [render_line(e, f, group) for e in system + events]
        stem = f"WhatsApp Chat - {group}" if f["ios"] else f"WhatsApp Chat with {group}"
        path = os.path.join(args.outdir, name)
        os.makedirs(path, exist_ok=True)
        text = "\n".join(lines) + "\n"
        if f["ios"]:
            with zipfile.ZipFile(os.path.join(path, stem + ".zip"), "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr("_chat.txt", text)
        else:
            with open(os.path.join(path, stem + ".txt"), "w", encoding="utf-8") as fh:
                fh.write(text)
        tr = truth(events, 2026, silent)
        tr.update(group=group, format=name, voice_known=f["ios"])
        with open(os.path.join(path, "truth.json"), "w", encoding="utf-8") as fh:
            json.dump(tr, fh, ensure_ascii=False, indent=1)
        print(name, tr["messages"], "messages ->", path)


if __name__ == "__main__":
    main()
