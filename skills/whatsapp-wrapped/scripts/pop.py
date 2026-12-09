"""Theme "pop": one saturated colour, one giant number, one big moving picture per slide.

Layout is a flex column: label, headline (name and/or number), picture (takes the
space left), footer (fact line and the agent's joke). The picture shrinks to fit,
so long names or long jokes never collide with it.

Motion plays when the slide has class "play" (the story page adds it when a slide
is shown). Without "play" every slide shows its finished state, so a still
screenshot is always complete.
"""

import html
import math
import re


def _e(x):
    return html.escape(str(x))


KIND_PAL = {"cover": "orange", "numbers": "black", "peak": "yellow", "loudest": "pink", "ghost": "paper",
            "emoji": "lime", "night": "cobalt", "laugh": "yellow", "last": "black", "speed": "orange",
            "voice": "pink", "media": "pink", "essay": "paper", "regret": "green", "titles": "black",
            "roast": "cobalt", "cta": "paper"}

POP_CSS = """
.th-pop{background:var(--g);color:var(--i);font-family:"Archivo Black","Rubik","Heebo",sans-serif;font-weight:900;
 display:flex;flex-direction:column;gap:10px;padding:34px 26px 44px}
.th-pop .prog i{background:color-mix(in srgb,var(--i) 25%,transparent)}.th-pop .prog i.on{background:var(--i)}
.th-pop>*{position:relative;z-index:2;min-height:0}
.th-pop .lab{font:800 17px/1.1 "Archivo","Heebo",sans-serif;letter-spacing:.06em;text-transform:uppercase;margin-bottom:6px}
.th-pop[lang=he] .lab{letter-spacing:0;font-size:20px}
.th-pop .lab b{display:inline-block;background:var(--i);color:var(--g);padding:5px 9px 4px;border-radius:4px}
.th-pop .who{line-height:.95;letter-spacing:-.03em;text-wrap:balance;overflow-wrap:anywhere}
.th-pop[lang=he] .who{letter-spacing:-.01em;line-height:1.02}
.th-pop .fig{font-family:"Anton","Archivo Black",sans-serif;font-weight:400;line-height:.9;letter-spacing:-.01em;margin-top:-4px}
.th-pop .unit{font:800 22px/1.1 "Archivo","Heebo",sans-serif;margin-top:10px}
.th-pop .line{font:700 19px/1.3 "Archivo","Heebo",sans-serif;text-wrap:balance}
.th-pop .note{align-self:flex-start;background:var(--i);color:var(--g);font:800 18px/1.3 "Archivo","Heebo",sans-serif;padding:9px 13px;border-radius:6px}
.th-pop .pic{flex:1 1 0;min-height:60px;display:flex;align-items:center;justify-content:center;position:relative;z-index:1}
.th-pop .pic>svg{width:100%;height:100%;overflow:visible}
.th-pop .fill{fill:var(--i)}.th-pop .pz{fill:#1a1a1a}.th-pop .acc{fill:var(--a)}.th-pop .gnd{fill:var(--g)}
.th-pop .ghostyear{position:absolute;z-index:0;top:70px;inset-inline-start:18px;font:400 190px/1 Anton,sans-serif;opacity:.08}
.th-pop .who .em{font-size:.5em;vertical-align:.25em}
bdi{unicode-bidi:isolate}

/* entrances (play once) */
.th-pop.play .in{animation:pin .55s cubic-bezier(.2,1.4,.4,1) both;animation-delay:var(--d,0s)}
.th-pop.play .up{animation:pup .6s cubic-bezier(.2,.9,.3,1) both;animation-delay:var(--d,0s)}
.th-pop.play .grow{transform-box:fill-box;transform-origin:50% 100%;animation:pgrow .7s cubic-bezier(.2,1.2,.4,1) both;animation-delay:var(--d,0s)}
.th-pop.play .growx{transform-origin:0 50%;animation:pgrowx .8s cubic-bezier(.2,1,.3,1) both;animation-delay:var(--d,0s)}
.th-pop[dir=rtl].play .growx{transform-origin:100% 50%}
@keyframes pin{from{transform:scale(.2) rotate(-8deg);opacity:0}}
@keyframes pup{from{transform:translateY(60px);opacity:0}}
@keyframes pgrow{from{transform:scaleY(0)}}
@keyframes pgrowx{from{transform:scaleX(0)}}
/* loops (keep a GIF or video alive) */
.th-pop.play .spin{transform-box:fill-box;transform-origin:center;animation:pspin 14s linear infinite}
.th-pop.play .bob{animation:pbob 2.4s ease-in-out infinite}
.th-pop.play .blink{animation:pblink 1.6s ease-in-out infinite;animation-delay:var(--d,0s)}
.th-pop.play .look{animation:plook 3s ease-in-out infinite}
.th-pop.play .wave{transform-box:fill-box;transform-origin:center;animation:pwave .9s ease-in-out infinite alternate;animation-delay:var(--d,0s)}
.th-pop.play .mq{animation:pmq 9s linear infinite}.th-pop.play .mq.rev{animation-direction:reverse}
.th-pop.play .zap{animation:pzap 2.2s steps(1) infinite}
.th-pop.play .scroll{animation:pscroll 7s linear infinite}
@keyframes pspin{to{transform:rotate(360deg)}}
@keyframes pbob{50%{transform:translateY(-10px)}}
@keyframes pblink{50%{opacity:.15}}
@keyframes plook{0%,20%{transform:translateX(0)}35%,55%{transform:translateX(-22px)}70%,90%{transform:translateX(22px)}}
@keyframes pwave{from{transform:scaleY(.25)}}
@keyframes pmq{to{transform:translateX(-50%)}}
@keyframes pzap{0%,8%{opacity:1}4%{opacity:.2}}
@keyframes pscroll{to{transform:translateY(-50%)}}

.th-pop .board{flex:1 1 0;display:flex;flex-direction:column;justify-content:center;gap:9px}
.th-pop .board .r{position:relative;height:52px;display:flex;align-items:center;justify-content:space-between;padding:0 14px;font:800 19px/1 "Archivo","Heebo",sans-serif}
.th-pop .board .r .bar{position:absolute;inset-block:0;inset-inline-start:0;background:color-mix(in srgb,var(--i) 16%,transparent);border-radius:6px}
.th-pop .board .r:not(.top) .bar{inset-block:auto 0;height:9px;background:var(--i);opacity:.85}
.th-pop .board .r:not(.top){padding:0 2px 12px;align-items:flex-end}
.th-pop .board .r.top .bar{background:var(--i)}.th-pop .board .r.top{color:var(--g)}
.th-pop .board .r>*:not(.bar){position:relative;white-space:nowrap}
.th-pop .aw{flex:1 1 0;display:flex;flex-direction:column;gap:10px}
.th-pop .aw{gap:0;border-top:2px solid color-mix(in srgb,var(--i) 25%,transparent)}
.th-pop .aw .r{flex:1 1 0;max-height:100px;display:flex;flex-direction:column;justify-content:center;gap:4px;padding:0 16px;
 border-inline-start:10px solid var(--c);border-bottom:2px solid color-mix(in srgb,var(--i) 25%,transparent)}
.th-pop .aw .r bdi{font-size:30px;line-height:1.05}.th-pop .aw .r span{color:var(--i);opacity:.8}
.th-pop .aw .r span{font:800 16px/1.2 "Archivo","Heebo",sans-serif;opacity:.85}
.th-pop .punch{text-wrap:balance;max-width:100%;background:var(--a);color:var(--g);align-self:flex-start;padding:8px 14px 10px;border-radius:6px;line-height:1.05}
.th-pop .send{background:#D9FDD3;color:#111b21;border-radius:16px 16px 16px 3px;padding:14px 16px;font:600 19px/1.35 "Heebo","Archivo",sans-serif;box-shadow:5px 5px 0 var(--i)}
.th-pop[dir=rtl] .send{border-radius:16px 16px 3px 16px;box-shadow:-5px 5px 0 var(--i)}
.th-pop .send .url{display:block;font-weight:800;color:#0b6b52;font-size:30px;margin-top:6px;letter-spacing:-.01em}
.th-pop .qrrow{display:flex;align-items:center;gap:18px;margin-top:12px}
.th-pop .qrbox{flex:0 0 128px;height:128px;background:#fff;padding:10px;border-radius:12px;border:4px solid var(--i)}
.th-pop .qrbox svg{width:100%;height:100%;display:block}
.th-pop .del{align-self:flex-start;min-width:265px;font-size:20px!important;background:#fff;color:#54656f;border-radius:12px;padding:12px 16px;font:italic 600 18px Heebo,Archivo,sans-serif;white-space:nowrap}
"""



def _size(text, steps):
    n = len(str(text))
    for limit, px in steps:
        if n <= limit:
            return px
    return steps[-1][1]


NAME_STEPS = [(5, 92), (8, 76), (11, 62), (15, 50), (99, 40)]
FIG_STEPS = [(1, 230), (3, 190), (5, 150), (7, 120), (10, 88), (99, 64)]
EMOJI_RE = re.compile(r"\s*[\U0001F000-\U0001FAFF☀-➿️‍]+\s*$")


def _who(name, d=".15s", px=None):
    m = EMOJI_RE.search(name)
    px = px or _size(EMOJI_RE.sub("", name) + ("xx" if m else ""), NAME_STEPS)  # the emoji takes ~2 letters
    txt = _e(name[:m.start()].rstrip()) + f'\u00a0<span class="em">{_e(m.group().strip())}</span>' if m else _e(name)
    return f'<div class="who in" style="font-size:{px}px;--d:{d}"><bdi>{txt}</bdi></div>'


def _fig(fig, d=".35s", px=None):
    px = px or _size(fig, FIG_STEPS)
    return f'<div class="fig in" style="font-size:{px}px;--d:{d}"><bdi dir="ltr">{_e(fig)}</bdi></div>'


def _line(s, d=".6s", shown=None):
    """Fact line. When the big number is already on the slide, drop it from the line
    ("176" then "messages between midnight and 5 am"), so it is not said twice."""
    line = s.get("line") or ""
    if shown and line.startswith(shown + " "):
        line = line[len(shown) + 1:]
    return f'<div class="line up" style="--d:{d}">{_e(line)}</div>' if line else ""


def _note(s, d=".8s"):
    return f'<div class="note up" style="--d:{d}">{_e(s["note"])}</div>' if s.get("note") else ""


def _pic(svg, vb, cls=""):
    return f'<div class="pic {cls}"><svg viewBox="{vb}" preserveAspectRatio="xMidYMid meet">{svg}</svg></div>'


# ---------------------------------------------------------------- pictures

def _bubble(x, y, w, h, r, bx1, bx2, tx, ty):
    """Rounded chat bubble and its tail as ONE path, so the sticker outline has no seam."""
    return (f"M{x + r} {y} H{x + w - r} Q{x + w} {y} {x + w} {y + r} V{y + h - r} Q{x + w} {y + h} {x + w - r} {y + h} "
            f"H{bx2} L{tx} {ty} L{bx1} {y + h} H{x + r} Q{x} {y + h} {x} {y + h - r} V{y + r} Q{x} {y} {x + r} {y}Z")


def _bubbles():
    return _pic('<g class="bob"><g class="in" style="--d:.2s">'
                f'<path class="fill" d="{_bubble(0, 0, 250, 74, 30, 30, 64, 2, 102)}"/></g>'
                '<g class="in" style="--d:.45s">'
                f'<path class="acc" d="{_bubble(110, 100, 240, 74, 30, 284, 320, 356, 202)}"/></g>'
                '<g class="in" style="--d:.7s"><rect class="fill" x="14" y="200" width="150" height="62" rx="28"/>'
                '<circle class="gnd blink" cx="58" cy="231" r="8"/><circle class="gnd blink" style="--d:.2s" cx="89" cy="231" r="8"/>'
                '<circle class="gnd blink" style="--d:.4s" cx="120" cy="231" r="8"/></g></g>', "-10 -10 370 280")


def _month_bars(bars, rtl):
    mx = max(v for _, v in bars) or 1
    w, gap = 24, 6
    seq = list(reversed(bars)) if rtl else bars
    out = []
    for k, (lab, v) in enumerate(seq):
        h = max(4, v / mx * 230)
        x = k * (w + gap)
        out.append(f'<rect class="{"acc" if v == mx else "fill"} grow" style="--d:{.3 + k * .05:.2f}s" x="{x}" y="{230 - h:.0f}" '
                   f'width="{w}" height="{h:.0f}" rx="4"/><text x="{x + w / 2}" y="252" text-anchor="middle" class="fill ml" '
                   f'style="font:700 11px Archivo,Heebo,sans-serif">{_e(lab[:3])}</text>')
    return _pic("".join(out), "-2 0 360 258", "nokl")


def _calendar(day, month):
    return _pic('<g class="in" style="--d:.15s"><g transform="rotate(-4 150 160)">'
                '<rect class="fill" x="6" y="14" width="288" height="300" rx="22"/>'
                '<rect class="gnd" x="18" y="80" width="264" height="222" rx="12"/>'
                '<circle class="gnd" cx="80" cy="34" r="10"/><circle class="gnd" cx="220" cy="34" r="10"/>'
                f'<text x="150" y="66" text-anchor="middle" class="acc cm" style="font:900 30px Archivo Black,Rubik,sans-serif">{_e(month)}</text>'
                f'<text x="150" y="268" text-anchor="middle" class="fill" style="font:400 190px Anton,sans-serif">{_e(day)}</text></g></g>',
                "-6 0 312 330")


def _eyes():
    eye = lambda cx: (f'<ellipse class="gnd" cx="{cx}" cy="110" rx="80" ry="100" stroke="var(--i)" stroke-width="10"/>'
                      f'<g class="look"><circle class="fill" cx="{cx}" cy="128" r="38"/><circle class="gnd" cx="{cx + 13}" cy="113" r="11"/></g>')
    return _pic(f'<g class="in" style="--d:.3s">{eye(90)}{eye(270)}</g>', "0 0 360 220")


def _burst(emoji):
    pts = []
    for k in range(32):
        r = 180 if k % 2 == 0 else 136
        a = math.pi * k / 16
        pts.append(f"{r * math.cos(a):.0f},{r * math.sin(a):.0f}")
    return _pic(f'<polygon class="acc spin" points="{" ".join(pts)}"/>'
                f'<g class="in" style="--d:.2s"><text x="0" y="62" text-anchor="middle" style="font-size:170px">{_e(emoji)}</text></g>',
                "-185 -185 370 370")


def _moon():
    stars = "".join(f'<path class="acc blink" style="--d:{d}s" transform="translate({x} {y}) scale({s})" '
                    'd="M0-12 L3-3 L12 0 L3 3 L0 12 L-3 3 L-12 0 L-3-3Z"/>'
                    for x, y, s, d in [(20, 30, 1.4, 0), (320, 20, 1, .5), (340, 200, 1.6, .9), (40, 220, .9, 1.3)])
    return _pic(stars + '<mask id="moonm"><rect x="0" y="0" width="360" height="250" fill="#fff"/><circle cx="234" cy="86" r="96" fill="#000"/></mask>'
                '<g class="in bob" style="--d:.1s"><circle class="acc" cx="180" cy="125" r="110" mask="url(#moonm)"/></g>', "0 0 360 250")


def _marquee(word):
    row = (" " + word) * 8
    font = "400 104px/1 Anton,sans-serif" if word.isascii() else "900 120px/1 Rubik,Heebo,sans-serif"
    rows = "".join(
        f'<div style="white-space:nowrap;font:{font};opacity:{.95 if k == 0 else .3}" dir="ltr">'
        f'<div class="mq{" rev" if k else ""}" style="display:inline-block">{row}{row}</div></div>' for k in range(2))
    return f'<div class="pic" style="flex-direction:column;align-items:flex-start;margin-inline:-26px;overflow:hidden">{rows}</div>'


def _dots():
    return _pic('<g class="in" style="--d:.2s">'
                f'<path class="acc" d="{_bubble(0, 0, 325, 160, 70, 70, 114, 14, 212)}"/>'
                '<circle class="gnd in" style="--d:.7s" cx="162" cy="80" r="44"/></g>', "0 0 325 215")


def _bolt():
    return _pic('<g class="in" style="--d:.1s"><path class="acc zap" d="M150 0 L10 240 L110 240 L60 420 L240 150 L130 150 L200 0Z" '
                'stroke="var(--i)" stroke-width="8" stroke-linejoin="round"/></g>', "0 -5 250 430")


def _waves():
    hs = [40, 90, 150, 70, 190, 120, 60, 170, 100, 210, 80, 140]
    bars = "".join(f'<rect class="fill wave" style="--d:{(k * .13) % .9:.2f}s" x="{k * 30}" y="{110 - h / 2}" width="18" height="{h}" rx="9"/>'
                   for k, h in enumerate(hs))
    return _pic(bars, "-4 0 360 220")


def _polaroids():
    def p(x, y, r, d, cls):
        return (f'<g class="in" style="--d:{d}s"><g transform="rotate({r} {x + 80} {y + 95})">'
                f'<rect x="{x}" y="{y}" width="160" height="190" rx="6" fill="#fff" stroke="#1a1a1a" stroke-width="3"/>'
                f'<rect class="{cls}" x="{x + 12}" y="{y + 12}" width="136" height="130"/></g></g>')
    scene = ('<g class="in" style="--d:.55s"><g transform="rotate(-2 170 135)"><circle class="acc" cx="190" cy="90" r="20"/>'
             '<path fill="#fff" d="M102 182 L150 120 L180 150 L215 105 L238 182Z"/></g></g>')
    return _pic(p(10, 20, -12, .1, "acc") + p(170, 10, 10, .25, "acc") + p(90, 40, -2, .4, "pz") + scene, "0 0 345 250")


def _essay(rtl):
    ws = [92, 70, 85, 60, 95, 78, 66, 88, 55, 90, 72, 83, 64, 94]
    lines = "".join(f'<rect class="fill" x="{(300 - w * 2.8) if rtl else 24:.0f}" y="{k * 30}" width="{w * 2.8:.0f}" height="13" rx="6.5"/>'
                    for k, w in enumerate(ws + ws))
    body = "M22 0 H302 Q324 0 324 22 V218 Q324 240 302 240 H70 L4 272 L34 240 H22 Q0 240 0 218 V22 Q0 0 22 0Z"
    flip = ' transform="translate(324 0) scale(-1 1)"' if rtl else ""
    return _pic(f'<g class="in" style="--d:.2s"><path{flip} class="gnd" d="{body}" stroke="var(--i)" stroke-width="5" stroke-linejoin="round"/>'
                '<clipPath id="ec"><rect x="0" y="26" width="324" height="200"/></clipPath>'
                f'<g clip-path="url(#ec)"><g class="scroll" style="transform:translateY(30px)">{lines}</g></g></g>',
                "-6 -4 336 282")


def _deleted(text):
    return ('<div class="pic" style="flex-direction:column;align-items:stretch;justify-content:center;gap:14px">' + "".join(
        f'<div class="del up" style="--d:{.3 + k * .2}s;margin-inline-start:{k * 26}px;transform:rotate({(-3, 2, -1)[k]}deg)">🚫 {_e(text)}</div>'
        for k in range(3)) + "</div>")


def _quote():
    return ('<svg class="in" viewBox="0 0 200 160" style="--d:.05s;width:110px;height:88px;flex:0 0 auto">'
            '<path class="acc" d="M10 150 V90 Q10 20 80 10 V40 Q45 50 45 85 H80 V150Z M110 150 V90 Q110 20 180 10 V40 Q145 50 145 85 H180 V150Z"/></svg>')


DELETED = {"en": "This message was deleted", "he": "ההודעה הזו נמחקה"}
LAUGH = {"en": "HAHAHA", "he": "חחחחחח"}


def _split_last(text):
    """Split a joke at its last sentence break so the payoff gets its own block."""
    parts = re.split(r"(?<=[.!?])\s+|\.\s*$", text.strip())
    parts = [p for p in parts if p]
    if len(parts) >= 2:
        return " ".join(parts[:-1]), parts[-1]
    # Hebrew notes often skip the full stop: split before a leading "ו" clause.
    m = re.search(r"\.\s+|\s(?=ו\S)", text)
    if m and m.start() > 10:
        return text[:m.start()].strip(" ."), text[m.end():].strip()
    return text, ""


def pop(s, i, n, m):
    rtl = m["rtl"]
    lang = "he" if rtl else "en"
    k = s["kind"]
    lab = f'<div class="lab up"><b>{_e(s["label"])}</b></div>'
    if k == "cover":
        return (f'<div class="ghostyear in">{m["year"]}</div>' + lab + _who(s["figure"], ".05s")
                + _line(s, ".4s") + _bubbles())
    if k == "numbers":
        return (lab + _fig(s["figure"], ".1s") + f'<div class="unit up" style="--d:.4s">{_e(s["unit"])}</div>'
                + _line(s) + _month_bars(s["bars"], rtl))
    if k == "peak":
        day, _, month = s["figure"].partition(" ")
        return lab + _calendar(day, month) + _line(s) + _note(s)
    if k == "loudest":
        rows = s["rows"][:5]
        num = lambda v: int(str(v).replace(",", ""))
        mx = max(num(v) for _, v in rows) or 1
        board = "".join(
            f'<div class="r{" top" if j == 0 else ""} up" style="--d:{.4 + j * .1:.1f}s">'
            f'<i class="bar growx" style="width:{max(num(v) / mx * 100, 4):.0f}%;--d:{.5 + j * .1:.1f}s"></i>'
            f'<bdi>{_e(a)}</bdi><span>{_e(v)}</span></div>' for j, (a, v) in enumerate(rows))
        return lab + _who(s["winner"]) + f'<div class="board">{board}</div>' + _line(s, "1s") + _note(s, "1.2s")
    if k == "ghost":
        return lab + _fig(s["figure"], ".1s", 190) + _who(s["winner"], ".4s") + _eyes() + _note(s)
    if k == "emoji":
        rest = "  ".join(f'{e} {c}' for e, c in s["rows"])
        return (lab + _burst(s["figure"]) + f'<div class="line up" style="--d:.5s;font-size:40px;line-height:1">{_e(s["line"])}</div>'
                + f'<div class="line up" style="--d:.7s;font-size:17px;opacity:.85">{_e(rest)}</div>' + _note(s))
    if k == "speed":
        return lab + _who(s["winner"]) + _fig(s["figure"], ".35s", _size(s["figure"], FIG_STEPS)) + _bolt() + _note(s)
    if k in ("night", "laugh", "last", "voice", "media", "essay", "regret"):
        pic = {"night": _moon, "laugh": lambda: _marquee(LAUGH[lang]), "last": _dots, "voice": _waves,
               "media": _polaroids, "essay": lambda: _essay(rtl), "regret": lambda: _deleted(DELETED[lang])}[k]()
        return lab + _who(s["winner"]) + _fig(s["figure"], ".35s", 120) + _line(s, ".5s", s["figure"]) + pic + _note(s)
    if k == "titles":
        cols = ["#C8F031", "#FF3D8B", "#FFD400", "#FF4F1F", "#1E4DFF", "#00A884", "#F4EDE1", "#D9FDD3"]
        ink = ["#0E1A05", "#1C0612", "#151100", "#170903", "#FFF6D6", "#03140E", "#171512", "#0E1A05"]
        rows = "".join(f'<div class="r up" style="--d:{.2 + j * .08:.2f}s;--c:{cols[j % 8]}">'
                       f'<bdi>{_e(a)}</bdi><span>{_e(b)}</span></div>' for j, (a, b) in enumerate(s["rows"][:8]))
        return lab + f'<div class="aw">{rows}</div>'
    if k == "roast":
        head, punch = _split_last(s["note"])
        px = 36 if len(head) < 60 else 30 if len(head) < 100 else 24
        out = lab + '<div style="flex:1"></div>' + _quote() + f'<div class="in" style="font-size:{px}px;line-height:1.12;--d:.3s">{_e(head)}</div>'
        if punch:
            out += f'<div class="punch in" style="font-size:{min(px + 10, 46)}px;--d:.9s">{_e(punch)}</div>'
        return out + '<div style="flex:1.4"></div>'
    if k == "cta":
        big = s["figure"]
        if lang == "he":  # keep "ל-AI" together on the second line
            big = big.replace("ל-AI", "⁠ל‑AI")
            big = _e(big).replace(" ⁠", "<br>")
        else:
            big = _e(big)
        return (lab + '<div style="flex:1"></div>' + f'<div class="who in" style="font-size:48px;--d:.1s">{big}</div>'
                + f'<div class="send up" style="--d:.4s">{_e(s["prompt"])}<bdi dir="ltr" class="url">{_e(s["url"])}</bdi></div>'
                + f'<div class="qrrow up" style="--d:.7s"><div class="qrbox">{m["qr"]}</div>'
                + f'<div class="line" style="font-size:17px">{_e(s["line"])}</div></div><div style="flex:1.4"></div>')
    return lab + (_who(s["winner"]) if s.get("winner") else "") + _line(s) + _note(s)


# Film grain over the glow, so the gradient reads as print, not as a generic AI wash.

GRAIN = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'>"
         "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/>"
         "<feColorMatrix values='0 0 0 0 .5 0 0 0 0 .5 0 0 0 0 .5 0 0 0 1.2 -.25'/></filter>"
         "<rect width='100%' height='100%' filter='url(%23n)'/></svg>")

# ------------------------------------------------ sticker: the year as WhatsApp stickers
# Grounded in the chat itself: date-pill labels, chat-bubble jokes, and every number
# and picture cut out as a sticker (white keyline + drop shadow) on a glowing ground.

STICKER_CSS = """
.th-pop.v-sticker{font-family:"Fredoka","Heebo",sans-serif;font-weight:700;isolation:isolate;
 background:radial-gradient(95% 62% at 88% -4%,var(--b1) 0%,transparent 62%),radial-gradient(80% 52% at -6% 104%,var(--b2) 0%,transparent 66%),var(--g)}
.th-pop.v-sticker::after{content:"";position:absolute;inset:0;z-index:0;pointer-events:none;background:url("GRAIN");opacity:.2}
.th-pop.v-sticker .lab{align-self:center;text-transform:none;letter-spacing:0;margin-bottom:10px}
.th-pop.v-sticker .lab b{background:#ffffffe6;color:#3b4a54;font:600 15px/1 "Fredoka","Heebo",sans-serif;padding:7px 12px;border-radius:8px;box-shadow:0 1px 1px #0003}
.th-pop.v-sticker[lang=he] .lab b{font-size:17px}
.th-pop.v-sticker .who{font-family:"Fredoka","Heebo",sans-serif;font-weight:700;letter-spacing:-.01em;line-height:1}
.th-pop.v-sticker .fig{font-family:"Fredoka",sans-serif;font-weight:700;color:var(--a);text-shadow:3.0px 0.0px 0 #fff,2.6px 1.5px 0 #fff,1.5px 2.6px 0 #fff,0.0px 3.0px 0 #fff,-1.5px 2.6px 0 #fff,-2.6px 1.5px 0 #fff,-3.0px 0.0px 0 #fff,-2.6px -1.5px 0 #fff,-1.5px -2.6px 0 #fff,-0.0px -3.0px 0 #fff,1.5px -2.6px 0 #fff,2.6px -1.5px 0 #fff,5.5px 0.0px 0 #fff,5.1px 2.1px 0 #fff,3.9px 3.9px 0 #fff,2.1px 5.1px 0 #fff,0.0px 5.5px 0 #fff,-2.1px 5.1px 0 #fff,-3.9px 3.9px 0 #fff,-5.1px 2.1px 0 #fff,-5.5px 0.0px 0 #fff,-5.1px -2.1px 0 #fff,-3.9px -3.9px 0 #fff,-2.1px -5.1px 0 #fff,-0.0px -5.5px 0 #fff,2.1px -5.1px 0 #fff,3.9px -3.9px 0 #fff,5.1px -2.1px 0 #fff,0 11px 0 rgba(0,0,0,.35);align-self:flex-start;transform:rotate(-4deg);margin:6px 0 4px;line-height:.95}
.th-pop.v-sticker[dir=rtl] .fig{transform:rotate(4deg)}
.th-pop.v-sticker .unit,.th-pop.v-sticker .line{font-family:"Fredoka","Heebo",sans-serif;font-weight:500}
.th-pop.v-sticker .line{font-size:20px;opacity:.92}
.th-pop.v-sticker .note{background:#fff;color:#111b21;font:500 18px/1.35 "Fredoka","Heebo",sans-serif;border-radius:0 14px 14px 14px;padding:10px 14px 11px;box-shadow:0 2px 2px #0003;position:relative;margin-inline-start:10px}
.th-pop.v-sticker .note::before{content:"";position:absolute;top:0;inset-inline-start:-9px;border-top:12px solid #fff;border-inline-start:10px solid transparent}
.th-pop.v-sticker[dir=rtl] .note{border-radius:14px 0 14px 14px}
/* outlines drawn as strokes, not an SVG filter: a filter over moving parts re-renders every frame and stutters */
.th-pop.v-sticker .pic:not(.nokl) svg :is(.acc,.fill,.pz):not(text){stroke:#fff;stroke-width:9px;stroke-linejoin:round;paint-order:stroke}
.th-pop.v-sticker .del,.th-pop.v-sticker .qrbox{border:5px solid #fff;box-shadow:0 7px 0 rgba(0,0,0,.35)}
.th-pop.v-sticker .pic{padding:12px}
.th-pop.v-sticker .board .r{font-family:"Fredoka","Heebo",sans-serif;font-weight:600}
.th-pop.v-sticker .board .r.top .bar{background:var(--a)}.th-pop.v-sticker .board .r.top{color:var(--g)}
.th-pop.v-sticker .aw .r bdi{font-family:"Fredoka","Heebo",sans-serif}
.th-pop.v-sticker .aw .r span{font-family:"Fredoka","Heebo",sans-serif;font-weight:600}
.th-pop.v-sticker .punch{font-family:"Fredoka","Heebo",sans-serif;border:5px solid #fff;box-shadow:0 7px 0 rgba(0,0,0,.35);background:var(--a);color:var(--g);transform:rotate(-2deg)}
.th-pop.v-sticker .send{font-family:"Fredoka","Heebo",sans-serif;font-weight:500;box-shadow:0 3px 3px #0004}

.th-pop.v-sticker .ghostyear{font-family:"Fredoka",sans-serif;font-weight:700;opacity:.1;font-size:150px}
.th-pop.v-sticker .pic div[dir]{font-family:"Fredoka","Rubik",sans-serif!important;font-weight:700!important}
.th-pop.v-sticker svg text.ml{fill:var(--i);opacity:.85}.th-pop.v-sticker svg text.cm{fill:var(--g)}
.th-pop.v-sticker svg text{font-family:"Fredoka","Heebo",sans-serif!important;font-weight:700!important}
""".replace("GRAIN", GRAIN.replace('"', "%22"))

# deep saturated base, white ink, hot sticker colour, two light sources
STICKER = {
    "orange": ("#4A1207", "#FFFFFF", "#FFC15E", "#FF5A2C", "#C2271A"),
    "lime": ("#0D2E0A", "#FFFFFF", "#C8F031", "#3FA80F", "#0E6B4F"),
    "pink": ("#3D0718", "#FFFFFF", "#FF7AA8", "#E8245F", "#FF8A3D"),
    "yellow": ("#3B1E02", "#FFFFFF", "#FFC21A", "#E27A10", "#FF4F1F"),
    "black": ("#04332C", "#FFFFFF", "#25D366", "#0FA36B", "#075E54"),
    "cobalt": ("#081E4A", "#FFFFFF", "#FFD23F", "#1A6BFF", "#0AA2B8"),
    "green": ("#053D33", "#FFFFFF", "#53BDEB", "#00A884", "#0A6E86"),
    "paper": ("#2A0F3A", "#FFFFFF", "#FF8A3D", "#C8326E", "#7A1FA0"),
}


def sticker_style(kind):
    g, i, a, b1, b2 = STICKER[KIND_PAL.get(kind, "orange")]
    return f"--g:{g};--i:{i};--a:{a};--b1:{b1};--b2:{b2}"


# ------------------------------------------------ summary card: one image for the whole year
# One message in the group instead of an album (an album counts as one message per photo).
# It ends with the prompt and QR, so this is the image people forward to their own AI.

CARD_CSS = """
.sheet{--bg:#FF5A1F;--ink:#1A0A04;background:var(--bg);color:var(--ink);font-family:"Fredoka","Heebo",sans-serif;
 display:flex;flex-direction:column;padding:26px 22px 22px;gap:0;
 background-image:radial-gradient(color-mix(in srgb,var(--ink) 13%,transparent) 1.6px,transparent 1.8px);background-size:18px 18px}
.sheet .pill{align-self:center;background:#fff;color:#3b4a54;font:600 15px/1 "Fredoka","Heebo",sans-serif;padding:7px 12px;border-radius:8px;box-shadow:0 2px 0 #0002}
.sheet .name{font:700 44px/1 "Fredoka","Heebo",sans-serif;letter-spacing:-.01em;text-align:center;margin:12px 0 4px;text-wrap:balance}
.sheet .name .em{font-size:.6em}
.sheet .tot{font:600 17px/1.2 "Fredoka","Heebo",sans-serif;text-align:center;margin-bottom:14px}
.sheet .grid{display:grid;grid-template-columns:1fr 1fr;gap:11px 12px}
.sheet .bd{min-width:0;background:var(--c);color:#16120f;border:4px solid #fff;border-radius:16px;padding:6px 10px 7px;
 box-shadow:0 5px 0 rgba(0,0,0,.28);transform:rotate(var(--r))}
.sheet .bd .k{display:flex;align-items:center;gap:5px;font:600 12.5px/1.15 "Fredoka","Heebo",sans-serif;opacity:.85;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sheet .bd .k i{font-style:normal;font-size:17px;opacity:1}
.sheet .bd b{display:block;font:700 21px/1.1 "Fredoka","Heebo",sans-serif;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:2px}
.sheet .foot{margin-top:auto;display:flex;align-items:flex-end;gap:12px;padding-top:14px}
.sheet .ask{flex:1;min-width:0}
.sheet .fwd{font:700 16px/1.2 "Fredoka","Heebo",sans-serif;margin-bottom:6px}
.sheet .bub{background:#D9FDD3;color:#111b21;border-radius:14px 14px 14px 3px;padding:9px 12px;font:500 15px/1.3 "Fredoka","Heebo",sans-serif;box-shadow:0 4px 0 rgba(0,0,0,.25)}
.sheet[dir=rtl] .bub{border-radius:14px 14px 3px 14px}
.sheet .bub .url{display:block;font:700 19px/1.2 "Fredoka",sans-serif;color:#0b6b52;margin-top:2px}
.sheet .qr{flex:0 0 104px;height:104px;background:#fff;border:4px solid #fff;border-radius:12px;padding:4px;box-shadow:0 5px 0 rgba(0,0,0,.28);transform:rotate(3deg)}
.sheet[dir=rtl] .qr{transform:rotate(-3deg)}
.sheet .qr svg{width:100%;height:100%;display:block}
.sheet .works{font:500 12.5px/1.2 "Fredoka","Heebo",sans-serif;margin-top:8px;opacity:.85}
"""

CARD_ICON = {"loudest": "📣", "ghost": "👀", "night": "🌙", "laugh": "😂", "last": "🎤", "speed": "⚡",
             "voice": "🎙️", "media": "📸", "essay": "📜", "regret": "🫣"}
BADGE = ["#FFD23F", "#FFFFFF", "#C8F031", "#FF9EC0", "#8FD8FF", "#FFC9A8"]
TILT = [-2.5, 2, 1.5, -2, -1, 2.5, 2, -1.5, -2, 1]


def card(slides, m):
    """A sticker sheet: the group name, then one sticker per award, then the prompt and QR."""
    cover, cta = slides[0], slides[-1]
    items = []
    for s in slides:
        if s.get("winner"):
            items.append((CARD_ICON.get(s["kind"], "🏆"), s["label"], s["winner"]))
        elif s["kind"] == "emoji":
            count = re.search(r"[\d,]+", s["line"] or "")
            items.append((s["figure"], s["label"], s["figure"] + (" × " + count.group() if count else "")))
    badges = "".join(
        f'<div class="bd" style="--c:{BADGE[j % len(BADGE)]};--r:{TILT[j % len(TILT)]}deg">'
        f'<div class="k"><i>{_e(ic)}</i>{_e(lab)}</div><b><bdi>{_e(win)}</bdi></b></div>'
        for j, (ic, lab, win) in enumerate(items[:10]))
    name = cover["figure"]
    em = EMOJI_RE.search(name)
    name_html = (_e(name[:em.start()].rstrip()) + f' <span class="em">{_e(em.group().strip())}</span>') if em else _e(name)
    return (f'<div class="pill">{_e(cover["label"])}</div><div class="name"><bdi>{name_html}</bdi></div>'
            f'<div class="tot">{_e(cover["line"])}</div><div class="grid">{badges}</div>'
            f'<div class="foot"><div class="ask"><div class="fwd">{_e(m["T"]["card_forward"])}</div>'
            f'<div class="bub">{_e(cta["prompt"])}<bdi dir="ltr" class="url">{_e(cta["url"])}</bdi></div>'
            f'<div class="works">{_e(cta["line"])}</div></div><div class="qr">{m["qr"]}</div></div>')


# ------------------------------------------------ summary layouts to compare (no tilted boxes)

def _items(slides):
    out = []
    for s in slides:
        if s.get("winner"):
            out.append((CARD_ICON.get(s["kind"], "🏆"), s["label"], s["winner"]))
        elif s["kind"] == "emoji":
            count = re.search(r"[\d,]+", s["line"] or "")
            out.append((s["figure"], s["label"], s["figure"] + (" × " + count.group() if count else "")))
    return out[:10]


def _name_html(name):
    em = EMOJI_RE.search(name)
    return (_e(name[:em.start()].rstrip()) + f' <span class="em">{_e(em.group().strip())}</span>') if em else _e(name)


AV = ["#25D366", "#FF7A59", "#53BDEB", "#FFB020", "#C8326E", "#7A5CFA", "#0FA3A3", "#E2341D"]

LAYOUT_CSS = """
/* A. chat: the summary is a WhatsApp chat screen */
.lc{background:#EFEAE2;color:#111b21;font-family:"Fredoka","Heebo",sans-serif;display:flex;flex-direction:column}
.lc .bar{background:#008069;color:#fff;height:58px;display:flex;align-items:center;gap:10px;padding:0 14px;flex:none}
.lc .bar .av{width:38px;height:38px;border-radius:50%;background:#DFE5E7;display:grid;place-items:center;font-size:20px}
.lc .bar .gn{font:600 17px/1.1 "Fredoka","Heebo",sans-serif}.lc .bar .gs{font:400 12.5px/1.2 "Fredoka","Heebo",sans-serif;opacity:.85}
.lc .body{flex:1;display:flex;flex-direction:column;gap:5px;padding:10px 12px 12px;
 background-image:radial-gradient(#d6cfc3 1.4px,transparent 1.6px);background-size:22px 22px}
.lc .pill{align-self:center;background:#fff;color:#54656f;font:600 13px/1 "Fredoka","Heebo",sans-serif;padding:6px 10px;border-radius:8px;box-shadow:0 1px .5px #0b141a21;margin-bottom:3px}
.lc .m{align-self:flex-start;max-width:88%;background:#fff;border-radius:0 10px 10px 10px;padding:5px 10px 6px;box-shadow:0 1px .5px #0b141a21;font:400 15px/1.3 "Fredoka","Heebo",sans-serif}
.lc[dir=rtl] .m{border-radius:10px 0 10px 10px}
.lc .m .from{font:600 13px/1.2 "Fredoka","Heebo",sans-serif;color:#1f7aec}
.lc .m b{font-weight:600}
.lc .out{align-self:flex-end;background:#D9FDD3;border-radius:10px 0 10px 10px;margin-top:auto;display:flex;gap:10px;align-items:center;padding:8px;max-width:100%}
.lc[dir=rtl] .out{border-radius:0 10px 10px 10px}
.lc .out .qr{flex:0 0 92px;height:92px;background:#fff;border-radius:6px;padding:4px}
.lc .out .qr svg{width:100%;height:100%;display:block}
.lc .out .t{font:400 14px/1.3 "Fredoka","Heebo",sans-serif}.lc .out .t b{display:block;font-weight:600;margin-bottom:2px}
.lc .out .url{display:block;font:600 17px/1.2 "Fredoka",sans-serif;color:#027eb5;text-decoration:underline;margin-top:2px}

/* B. people: who won what, one row per person */
.lp{background:#0B3D33;color:#fff;font-family:"Fredoka","Heebo",sans-serif;display:flex;flex-direction:column;padding:28px 22px 20px}
.lp .yr{font:600 15px/1 "Fredoka","Heebo",sans-serif;color:#25D366}
.lp .gname{font:700 40px/1.02 "Fredoka","Heebo",sans-serif;margin:8px 0 4px}.lp .gname .em{font-size:.6em}
.lp .tot{font:500 16px/1.2 "Fredoka","Heebo",sans-serif;opacity:.85;margin-bottom:16px}
.lp .ppl{flex:1;display:flex;flex-direction:column;justify-content:center;margin-bottom:14px}
.lp .who{display:flex;gap:14px;align-items:center;padding:13px 0;border-top:1px solid #ffffff26}
.lp .who .av{flex:0 0 56px;height:56px;border-radius:50%;display:grid;place-items:center;font:700 25px/1 "Fredoka","Heebo",sans-serif;color:#0B1F1A}
.lp .who .nm{font:700 26px/1.1 "Fredoka","Heebo",sans-serif}
.lp .who .aw{display:flex;flex-wrap:wrap;gap:4px 10px;margin-top:4px;font:500 15.5px/1.3 "Fredoka","Heebo",sans-serif;color:#D9FDD3}
.lp .cta{margin-top:auto;background:#D9FDD3;color:#0B1F1A;border-radius:14px;padding:12px;display:flex;gap:12px;align-items:center}
.lp .cta .qr{flex:0 0 88px;height:88px;background:#fff;border-radius:8px;padding:4px}.lp .cta .qr svg{width:100%;height:100%;display:block}
.lp .cta .t{font:500 14px/1.3 "Fredoka","Heebo",sans-serif}.lp .cta .t b{display:block;font-weight:700;font-size:15px;margin-bottom:3px}
.lp .cta .url{display:block;font:700 18px/1.2 "Fredoka",sans-serif;color:#0b6b52;margin-top:2px}

/* C. poster: one giant number, a typographic list, a solid prompt band */
.lo{background:#FFD23F;color:#141100;font-family:"Fredoka","Heebo",sans-serif;display:flex;flex-direction:column}
.lo .top{padding:26px 24px 0}
.lo .gname{font:700 30px/1.05 "Fredoka","Heebo",sans-serif}.lo .gname .em{font-size:.7em}
.lo .big{font:700 112px/.9 "Fredoka",sans-serif;letter-spacing:-.03em;margin-top:6px}
.lo .bigl{font:600 18px/1.2 "Fredoka","Heebo",sans-serif;margin-top:2px}
.lo .list{flex:1;align-content:center;padding:14px 24px;display:grid;grid-template-columns:auto 1fr;gap:5px 10px;align-items:baseline}
.lo .list .i{font-size:18px;line-height:1}
.lo .list .r{display:flex;justify-content:space-between;gap:10px;font:500 15.5px/1.2 "Fredoka","Heebo",sans-serif;min-width:0}
.lo .list .r b{font-weight:700;white-space:nowrap}
.lo .band{background:#141100;color:#FFD23F;padding:16px 24px 18px;display:flex;gap:14px;align-items:center}
.lo .band .qr{flex:0 0 96px;height:96px;background:#fff;border-radius:8px;padding:5px}.lo .band .qr svg{width:100%;height:100%;display:block}
.lo .band .t{font:500 14px/1.3 "Fredoka","Heebo",sans-serif;color:#fff}.lo .band .t b{display:block;color:#FFD23F;font-weight:700;font-size:16px;margin-bottom:3px}
.lo .band .url{display:block;font:700 19px/1.2 "Fredoka",sans-serif;color:#FFD23F;margin-top:3px}
"""


def card_chat(slides, m):
    cover, cta = slides[0], slides[-1]
    T = m["T"]
    msgs = "".join(
        f'<div class="m">{f"""<div class="from">Wrapped 🏆</div>""" if j == 0 else ""}{_e(ic)} {_e(lab)}: <b><bdi>{_e(w)}</bdi></b></div>'
        for j, (ic, lab, w) in enumerate(_items(slides)))
    return (f'<div class="bar"><div class="av">👥</div><div><div class="gn"><bdi>{_name_html(cover["figure"])}</bdi></div>'
            f'<div class="gs">{_e(cover["line"])}</div></div></div>'
            f'<div class="body"><div class="pill">{_e(cover["label"])}</div>{msgs}'
            f'<div class="out"><div class="qr">{m["qr"]}</div><div class="t"><b>{_e(T["card_forward"])}</b>'
            f'{_e(cta["prompt"])}<bdi dir="ltr" class="url">{_e(cta["url"])}</bdi></div></div></div>')


def card_people(slides, m):
    cover, cta = slides[0], slides[-1]
    T = m["T"]
    by = {}
    for ic, lab, w in _items(slides):
        if slides and any(s.get("winner") == w for s in slides):
            by.setdefault(w, []).append(f"{ic} {lab}")
    people = sorted(by.items(), key=lambda kv: -len(kv[1]))[:5]
    rows = "".join(
        f'<div class="who"><div class="av" style="background:{AV[j % len(AV)]}">{_e(EMOJI_RE.sub("", n).strip()[:1] or n[:1])}</div>'
        f'<div><div class="nm"><bdi>{_e(n)}</bdi></div><div class="aw">' + "".join(f"<span>{_e(a)}</span>" for a in aw) + "</div></div></div>"
        for j, (n, aw) in enumerate(people))
    return (f'<div class="yr">{_e(cover["label"])}</div><div class="gname"><bdi>{_name_html(cover["figure"])}</bdi></div>'
            f'<div class="tot">{_e(cover["line"])}</div><div class="ppl">{rows}</div>'
            f'<div class="cta"><div class="qr">{m["qr"]}</div><div class="t"><b>{_e(T["card_forward"])}</b>'
            f'{_e(cta["prompt"])}<bdi dir="ltr" class="url">{_e(cta["url"])}</bdi></div></div>')


def card_poster(slides, m):
    cover, cta = slides[0], slides[-1]
    T = m["T"]
    nums = next((s for s in slides if s["kind"] == "numbers"), None)
    big = nums["figure"] if nums else ""
    unit = nums["unit"] if nums else ""
    rows = "".join(f'<span class="i">{_e(ic)}</span><div class="r"><span>{_e(lab)}</span><b><bdi>{_e(w)}</bdi></b></div>'
                   for ic, lab, w in _items(slides))
    return (f'<div class="top"><div class="gname"><bdi>{_name_html(cover["figure"])}</bdi></div>'
            f'<div class="big">{_e(big)}</div><div class="bigl">{_e(unit)}, {m["year"]}</div></div>'
            f'<div class="list">{rows}</div>'
            f'<div class="band"><div class="qr">{m["qr"]}</div><div class="t"><b>{_e(T["card_forward"])}</b>'
            f'{_e(cta["prompt"])}<bdi dir="ltr" class="url">{_e(cta["url"])}</bdi></div></div>')


LAYOUTS = {"sheet": ("sheet", card), "chat": ("lc", card_chat), "people": ("lp", card_people), "poster": ("lo", card_poster)}
