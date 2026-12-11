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


KIND_PAL = {"cover": "black", "numbers": "black", "peak": "yellow", "loudest": "pink", "ghost": "paper",
            "emoji": "lime", "night": "cobalt", "laugh": "yellow", "speed": "orange",
            "voice": "pink", "media": "pink", "essay": "paper", "regret": "green", "moments": "cobalt", "cta": "black"}

POP_CSS = """
.th-pop{background:var(--g);color:var(--i);font-family:"Archivo Black","Rubik","Heebo","Nunito",sans-serif;font-weight:900;
 display:flex;flex-direction:column;gap:10px;padding:34px 26px 44px}
.th-pop .prog i{background:color-mix(in srgb,var(--i) 25%,transparent)}.th-pop .prog i.on{background:var(--i)}
.th-pop>*{position:relative;z-index:2;min-height:0}
.th-pop .lab{font:800 17px/1.1 "Archivo","Heebo","Nunito",sans-serif;letter-spacing:.06em;text-transform:uppercase;margin-bottom:6px}
.th-pop[dir=rtl] .lab{letter-spacing:0;font-size:20px}
.th-pop[lang=ar],.th-pop[lang=ar] *{font-family:"Baloo Bhaijaan 2","Heebo","Nunito",sans-serif!important}
.th-pop[lang=ar] .lab{letter-spacing:0;font-size:19px}.th-pop[lang=ar] .who{letter-spacing:0;line-height:1.08}.th-pop[lang=ar] .fig{line-height:1}
.th-pop .lab b{display:inline-block;background:var(--i);color:var(--g);padding:5px 9px 4px;border-radius:4px}
.th-pop .who{line-height:.95;letter-spacing:-.03em;text-wrap:balance;overflow-wrap:anywhere}
.th-pop[dir=rtl] .who{letter-spacing:-.01em;line-height:1.02}
.th-pop .fig{font-family:"Anton","Archivo Black",sans-serif;font-weight:400;line-height:.9;letter-spacing:-.01em;margin-top:-4px}
.th-pop .unit{font:800 22px/1.1 "Archivo","Heebo","Nunito",sans-serif;margin-top:10px}
.th-pop .line{font:700 19px/1.3 "Archivo","Heebo","Nunito",sans-serif;text-wrap:balance}
.th-pop .note{align-self:flex-start;background:var(--i);color:var(--g);font:800 18px/1.3 "Archivo","Heebo","Nunito",sans-serif;padding:9px 13px;border-radius:6px}
.th-pop .pic{flex:1 1 0;min-height:60px;display:flex;align-items:center;justify-content:center;position:relative;z-index:1}
.th-pop .pic>svg{width:100%;height:100%;overflow:visible}
.th-pop .fill{fill:var(--i)}.th-pop .pz{fill:#1a1a1a}.th-pop .acc{fill:var(--a)}.th-pop .gnd{fill:var(--g)}
.th-pop .ghostyear{position:absolute;z-index:0;top:70px;inset-inline-start:18px;font:400 190px/1 Anton,Fredoka,Nunito,sans-serif;opacity:.08}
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
.th-pop .board .r{position:relative;height:52px;display:flex;align-items:center;justify-content:space-between;padding:0 14px;font:800 19px/1 "Archivo","Heebo","Nunito",sans-serif}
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
.th-pop .aw .r span{font:800 16px/1.2 "Archivo","Heebo","Nunito",sans-serif;opacity:.85}
.th-pop .send{background:#D9FDD3;color:#111b21;border-radius:16px 16px 16px 3px;padding:14px 16px;font:600 19px/1.35 "Heebo","Nunito","Archivo",sans-serif;box-shadow:5px 5px 0 var(--i)}
.th-pop[dir=rtl] .send{border-radius:16px 16px 3px 16px;box-shadow:-5px 5px 0 var(--i)}
.th-pop .send .url{display:block;font-weight:800;color:#0b6b52;font-size:30px;margin-top:6px;letter-spacing:-.01em}
.th-pop .qrrow{display:flex;align-items:center;gap:18px;margin-top:12px}
.th-pop .qrbox{flex:0 0 128px;height:128px;background:#fff;padding:10px;border-radius:12px;border:4px solid var(--i)}
.th-pop .qrbox svg{width:100%;height:100%;display:block}
.th-pop .del{align-self:flex-start;min-width:265px;font-size:20px!important;background:#fff;color:#54656f;border-radius:12px;padding:12px 16px;font:italic 600 18px Heebo,Nunito,Archivo,sans-serif;white-space:nowrap}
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
                f'<text x="150" y="268" text-anchor="middle" class="fill" style="font:400 190px Anton,Fredoka,Nunito,sans-serif">{_e(day)}</text></g></g>',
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


DELETED = {"en": "This message was deleted", "he": "ההודעה הזו נמחקה"}
LAUGH = {"en": "HAHAHA", "he": "חחחחחח"}


def _marquee(word):
    row = (" " + word) * 8
    font = "400 104px/1 Anton,Fredoka,Nunito,sans-serif" if word.isascii() else "900 120px/1 Rubik,Nunito,Heebo,sans-serif"
    rows = "".join(
        f'<div style="white-space:nowrap;font:{font};opacity:{.95 if k == 0 else .3}" dir="ltr">'
        f'<div class="mq{" rev" if k else ""}" style="display:inline-block">{row}{row}</div></div>' for k in range(2))
    return f'<div class="pic" style="flex-direction:column;align-items:flex-start;margin-inline:-26px;overflow:hidden">{rows}</div>'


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


def pop(s, i, n, m):
    rtl = m["rtl"]
    T = m["T"]
    lang = T["plural_rule"]
    k = s["kind"]
    lab = f'<div class="lab up"><b>{_e(s["label"])}</b></div>'
    if k == "cover":
        return (f'<div class="ghostyear in">{_e(m["year"])}</div>' + lab + _who(s["figure"], ".05s")
                + _line(s, ".4s") + _bubbles())
    if k == "numbers":
        return (lab + _fig(s["figure"], ".1s") + f'<div class="unit up" style="--d:.4s">{_e(s["unit"])}</div>'
                + _line(s) + _month_bars(s["bars"], rtl))
    if k == "peak":
        day, _, month = s["figure"].partition(" ")
        return lab + _line(s) + _note(s, ".5s") + _calendar(day, month)
    if k == "loudest":
        # Podium reveal: 3rd place rises, then 2nd, then the winner in the middle.
        top = s["rows"][:3]
        if len(top) < 2:
            return lab + _who(s["winner"]) + _fig(s["figure"], ".35s", 120) + _line(s, ".5s", s["figure"]) + _note(s, ".7s")
        when = {2: .3, 1: 1.3, 0: 2.3}            # rank -> seconds into the slide
        height = {0: 60, 1: 44, 2: 30}            # rank -> % of the podium height
        cols = ""
        for r in ([1, 0, 2] if len(top) == 3 else [1, 0]):
            name, v = top[r]
            d = when[r]
            crown = '<div class="cr in" style="--d:%.1fs">👑</div>' % (d + .5) if r == 0 else ""
            cols += (f'<div class="pc{" p1" if r == 0 else ""}">{crown}'
                     f'<div class="pn up" style="--d:{d + .25:.2f}s"><bdi>{_e(name)}</bdi></div>'
                     f'<div class="pv up" style="--d:{d + .35:.2f}s">{_e(v)}</div>'
                     f'<div class="pb grow" style="--d:{d:.1f}s;height:{height[r]}%">{r + 1}</div></div>')
        return (lab + f'<div class="podium">{cols}</div>'
                + _line(s, "3.1s") + _note(s, "3.4s"))
    if k == "ghost":
        return lab + _fig(s["figure"], ".1s", 190) + _who(s["winner"], ".4s") + _note(s, ".6s") + _eyes()
    if k == "emoji":
        # The runners-up get real room: big emoji, count underneath.
        rest = "".join(f'<span class="er"><b>{_e(e)}</b>{_e(c)}</span>' for e, c in s["rows"])
        return (lab + _burst(s["figure"]) + f'<div class="line up" style="--d:.4s;font-size:40px;line-height:1">{_e(s["line"])}</div>'
                + f'<div class="erow up" style="--d:.55s">{rest}</div>' + _note(s))
    if k == "speed":
        x = s.get("exchange") or {}
        if not (x.get("ask") and x.get("reply")):
            return lab + _who(s["winner"]) + _fig(s["figure"], ".35s", _size(s["figure"], FIG_STEPS)) + _note(s, ".6s") + _bolt()
        def bub(cls, who, text, t, d):
            tm = f'<i dir="ltr">{_e(t)}</i>' if t else ""
            return (f'<div class="xb {cls} up" style="--d:{d}"><b><bdi>{_e(who)}</bdi></b>{_e(text)}{tm}</div>')
        chat = (bub("xin", x.get("who", ""), x["ask"], x.get("ask_time", ""), ".7s")
                + bub("xout", s["winner"], x["reply"], x.get("reply_time", ""), "1.5s"))
        return (lab + _who(s["winner"], px=min(64, _size(s["winner"], NAME_STEPS)))
                + _fig(s["figure"], ".35s", 96) + f'<div class="xch">{chat}</div>' + _note(s, "2.2s"))
    if k in ("night", "laugh", "voice", "media", "essay", "regret"):
        pic = {"night": _moon, "laugh": lambda: _marquee(T["laugh"]), "voice": _waves,
               "media": _polaroids, "essay": lambda: _essay(rtl), "regret": lambda: _deleted(T["deleted"])}[k]()
        return lab + _who(s["winner"]) + _fig(s["figure"], ".35s", 120) + _line(s, ".5s", s["figure"]) + _note(s, ".7s") + pic
    if k == "moments":
        # Each memory: when, the real message as a WhatsApp bubble (sender on top), one line under it.
        out = ""
        for j, x in enumerate(s["rows"]):
            d = .25 + j * .45
            out += (f'<div class="mo up" style="--d:{d:.2f}s"><div class="md">{_e(x.get("date", ""))}</div>'
                    f'<div class="mqt"><b><bdi>{_e(x.get("who", ""))}</bdi></b>{_e(x["quote"])}</div>'
                    + (f'<div class="ml">{_e(x["line"])}</div>' if x.get("line") else "") + '</div>')
        return lab + f'<div class="mos">{out}</div>'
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
.th-pop.v-sticker{font-family:"Fredoka","Nunito","Heebo",sans-serif;font-weight:700;isolation:isolate;
 background:radial-gradient(95% 62% at 88% -4%,var(--b1) 0%,transparent 62%),radial-gradient(80% 52% at -6% 104%,var(--b2) 0%,transparent 66%),var(--g)}
.th-pop.v-sticker::after{content:"";position:absolute;inset:0;z-index:0;pointer-events:none;background:url("GRAIN");opacity:.2}
.th-pop.v-sticker .lab{align-self:center;text-transform:none;letter-spacing:0;margin-bottom:10px}
.th-pop.v-sticker .lab b{background:#fff;color:#1f2c34;font:700 21px/1.1 "Fredoka","Nunito","Heebo",sans-serif;padding:9px 16px;border-radius:12px;box-shadow:0 2px 3px #0003}
.th-pop.v-sticker[dir=rtl] .lab b{font-size:23px}
.th-pop.v-sticker[lang=ar] .lab b{font-size:21px}
.th-pop.v-sticker .who{font-family:"Fredoka","Nunito","Heebo",sans-serif;font-weight:700;letter-spacing:-.01em;line-height:1}
.th-pop.v-sticker .fig{font-family:"Fredoka","Nunito","Heebo",sans-serif;font-weight:700;color:var(--a);text-shadow:3.0px 0.0px 0 #fff,2.6px 1.5px 0 #fff,1.5px 2.6px 0 #fff,0.0px 3.0px 0 #fff,-1.5px 2.6px 0 #fff,-2.6px 1.5px 0 #fff,-3.0px 0.0px 0 #fff,-2.6px -1.5px 0 #fff,-1.5px -2.6px 0 #fff,-0.0px -3.0px 0 #fff,1.5px -2.6px 0 #fff,2.6px -1.5px 0 #fff,5.5px 0.0px 0 #fff,5.1px 2.1px 0 #fff,3.9px 3.9px 0 #fff,2.1px 5.1px 0 #fff,0.0px 5.5px 0 #fff,-2.1px 5.1px 0 #fff,-3.9px 3.9px 0 #fff,-5.1px 2.1px 0 #fff,-5.5px 0.0px 0 #fff,-5.1px -2.1px 0 #fff,-3.9px -3.9px 0 #fff,-2.1px -5.1px 0 #fff,-0.0px -5.5px 0 #fff,2.1px -5.1px 0 #fff,3.9px -3.9px 0 #fff,5.1px -2.1px 0 #fff,0 11px 0 rgba(0,0,0,.35);align-self:flex-start;transform:rotate(-4deg);margin:6px 0 4px;line-height:.95}
.th-pop.v-sticker[dir=rtl] .fig{transform:rotate(4deg)}
.th-pop.v-sticker .unit,.th-pop.v-sticker .line{font-family:"Fredoka","Nunito","Heebo",sans-serif;font-weight:500}
.th-pop.v-sticker .line{font-size:20px;opacity:.92}
.th-pop .xch{flex:1;display:flex;flex-direction:column;justify-content:center;gap:12px}.th-pop .xb{max-width:86%;color:#111b21;font:500 19px/1.3 "Fredoka","Nunito","Heebo",sans-serif;padding:8px 13px 18px;box-shadow:0 2px 2px #0003;position:relative;min-width:120px}.th-pop .xb b{display:block;font:700 14px/1.2 "Fredoka","Nunito","Heebo",sans-serif;color:#C8326E;margin-bottom:2px}.th-pop .xb i{position:absolute;bottom:4px;inset-inline-end:10px;font:400 12px/1 "Heebo","Nunito",sans-serif;font-style:normal;color:#667781}.th-pop .xin{background:#fff;align-self:flex-start;border-radius:0 14px 14px 14px}.th-pop .xout{background:#D9FDD3;align-self:flex-end;border-radius:14px 0 14px 14px}.th-pop .xout b{color:#1A7F64}.th-pop[dir=rtl] .xin{border-radius:14px 0 14px 14px}.th-pop[dir=rtl] .xout{border-radius:0 14px 14px 14px}
.th-pop .mos{flex:1;display:flex;flex-direction:column;justify-content:center;gap:18px}.th-pop .mo .md{font:600 15px/1 "Fredoka","Nunito","Heebo",sans-serif;opacity:.8;margin-bottom:6px}.th-pop .mo .mqt{background:#fff;color:#111b21;font:500 19px/1.3 "Fredoka","Nunito","Heebo",sans-serif;border-radius:0 14px 14px 14px;padding:8px 13px 10px;box-shadow:0 2px 2px #0003;margin-inline-start:8px;position:relative}.th-pop[dir=rtl] .mo .mqt{border-radius:14px 0 14px 14px}.th-pop .mo .mqt::before{content:"";position:absolute;top:0;inset-inline-start:-8px;border-top:11px solid #fff;border-inline-start:9px solid transparent}.th-pop .mo .mqt b{display:block;font:700 14px/1.2 "Fredoka","Nunito","Heebo",sans-serif;color:#C8326E;margin-bottom:2px}.th-pop .mo .ml{font:600 18px/1.25 "Fredoka","Nunito","Heebo",sans-serif;margin:8px 4px 0}
.th-pop .podium{flex:1;display:flex;align-items:flex-end;gap:10px;margin:8px 0 14px;min-height:0}.th-pop .podium .pc{flex:1;min-width:0;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;text-align:center}.th-pop .podium .pn{font:600 16px/1.15 "Fredoka","Nunito","Heebo",sans-serif;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;margin-bottom:2px}.th-pop .podium .p1 .pn{font-size:21px;font-weight:700}.th-pop .podium .pv{font:700 19px/1.1 "Fredoka","Nunito","Heebo",sans-serif;margin-bottom:6px;opacity:.9}.th-pop .podium .p1 .pv{font-size:24px;color:var(--a);opacity:1}.th-pop .podium .cr{font-size:34px;line-height:1;margin-bottom:2px}.th-pop .podium .pb{width:100%;background:#ffffff2e;border:4px solid #fff;border-bottom:0;border-radius:14px 14px 0 0;font:700 40px/1.4 "Fredoka","Nunito","Heebo",sans-serif;color:#fff;transform-origin:50% 100%}.th-pop .podium .p1 .pb{background:var(--a);color:var(--g)}.th-pop.play .podium .pb.grow{transform-box:border-box}
.th-pop .erow{display:flex;justify-content:center;gap:18px;margin-top:14px}.th-pop .erow .er{display:flex;flex-direction:column;align-items:center;font:600 16px/1 "Fredoka","Nunito","Heebo",sans-serif;opacity:.9}.th-pop .erow .er b{font-size:44px;line-height:1.1;margin-bottom:4px}
.th-pop.v-sticker .note{background:#fff;color:#111b21;font:600 23px/1.3 "Fredoka","Nunito","Heebo",sans-serif;border-radius:0 16px 16px 16px;padding:12px 16px 13px;margin-block:6px 4px;box-shadow:0 2px 2px #0003;position:relative;margin-inline-start:10px}
.th-pop.v-sticker .note::before{content:"";position:absolute;top:0;inset-inline-start:-9px;border-top:12px solid #fff;border-inline-start:10px solid transparent}
.th-pop.v-sticker[dir=rtl] .note{border-radius:14px 0 14px 14px}
/* outlines drawn as strokes, not an SVG filter: a filter over moving parts re-renders every frame and stutters */
.th-pop.v-sticker .pic:not(.nokl) svg :is(.acc,.fill,.pz):not(text){stroke:#fff;stroke-width:9px;stroke-linejoin:round;paint-order:stroke}
.th-pop.v-sticker .del,.th-pop.v-sticker .qrbox{border:5px solid #fff;box-shadow:0 7px 0 rgba(0,0,0,.35)}
.th-pop.v-sticker .pic{padding:12px}
.th-pop.v-sticker .board .r{font-family:"Fredoka","Nunito","Heebo",sans-serif;font-weight:600}
.th-pop.v-sticker .board .r.top .bar{background:var(--a)}.th-pop.v-sticker .board .r.top{color:var(--g)}
.th-pop.v-sticker .aw .r bdi{font-family:"Fredoka","Nunito","Heebo",sans-serif}
.th-pop.v-sticker .aw .r span{font-family:"Fredoka","Nunito","Heebo",sans-serif;font-weight:600}
.th-pop.v-sticker .send{font-family:"Fredoka","Nunito","Heebo",sans-serif;font-weight:500;box-shadow:0 3px 3px #0004}

.th-pop.v-sticker .ghostyear{font-family:"Fredoka","Nunito","Heebo",sans-serif;font-weight:700;opacity:.1;font-size:150px}
.th-pop.v-sticker .pic div[dir]{font-family:"Fredoka","Nunito","Heebo",sans-serif!important;font-weight:700!important}
.th-pop.v-sticker svg text.ml{fill:var(--i);opacity:.85}.th-pop.v-sticker svg text.cm{fill:var(--g)}
.th-pop.v-sticker svg text{font-family:"Fredoka","Nunito","Heebo",sans-serif!important;font-weight:700!important}
.th-pop.v-sticker[lang=ar] svg text,.th-pop.v-sticker[lang=ar] .pic div[dir]{font-family:"Baloo Bhaijaan 2","Heebo","Nunito",sans-serif!important}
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


# ------------------------------------------------ summary card: who won what, on one image
# One message in the group instead of an album (an album counts as one message per photo).
# One row per person: the emoji of their first award, their name, the awards they won.
# It ends with the prompt and QR, so this is the image people forward to their own AI.

CARD_ICON = {"loudest": "📣", "ghost": "👀", "night": "🌙", "laugh": "😂", "speed": "⚡",
             "voice": "🎙️", "media": "📸", "essay": "📜", "regret": "🫣"}
AV = ["#25D366", "#FF7A59", "#53BDEB", "#FFB020", "#C8326E", "#0FA3A3", "#E2341D", "#C8F031"]

CARD_CSS = """
.lp{width:405px;height:720px;position:relative;overflow:hidden;background:radial-gradient(95% 62% at 88% -4%,#0FA36B66 0%,transparent 62%),radial-gradient(80% 52% at -6% 104%,#075E5499 0%,transparent 66%),#04332C;color:#fff;font-family:"Heebo","Nunito",sans-serif;
 display:flex;flex-direction:column;padding:30px 24px 20px}
.lp .yr{font:700 14px/1 "Heebo","Nunito",sans-serif;color:#25D366;letter-spacing:.01em}
.lp .gname{font:800 38px/1.02 "Heebo","Nunito",sans-serif;letter-spacing:-.02em;margin:10px 0 6px;text-wrap:balance}.lp .gname .em{font-size:.6em}
.lp .tot{font:400 15px/1.3 "Heebo","Nunito",sans-serif;color:#ffffffb3;margin-bottom:14px}
.lp .ppl{flex:1;display:flex;flex-direction:column;justify-content:center;margin-bottom:14px}
.lp .who{display:flex;gap:14px;align-items:center;padding:12px 0;border-top:1px solid #ffffff1a}
.lp .who .av{flex:0 0 46px;height:46px;border-radius:50%;display:grid;place-items:center;font-size:24px;line-height:1;background:radial-gradient(circle at 35% 28%,#2E7A66 0%,#175746 60%,#11483A 100%);box-shadow:0 6px 14px #00140f66,inset 0 1px 0 #ffffff2e}.lp .who .av>span{filter:drop-shadow(0 2px 2px #0006)}
.lp .who .bd{min-width:0;flex:1}
.lp .who .nm{font:700 19px/1.2 "Heebo","Nunito",sans-serif;color:#fff}
.lp .who .aw{font:500 15px/1.35 "Heebo","Nunito",sans-serif;color:#D9FDD3;margin-top:2px}
.lp .who .aw span+span::before{content:"•";margin-inline:6px;color:#25D366}
.lp .cta{background:#D9FDD3;color:#0B1F1A;border-radius:16px;padding:14px;display:flex;gap:14px;align-items:center}
.lp .cta .qr{flex:0 0 88px;height:88px;background:#fff;border-radius:10px;padding:5px}.lp .cta .qr svg{width:100%;height:100%;display:block}
.lp .cta .t{min-width:0;display:flex;flex-direction:column;gap:3px}
.lp .cta .h{font:800 17px/1.2 "Heebo","Nunito",sans-serif}
.lp .cta .s{font:400 14px/1.3 "Heebo","Nunito",sans-serif;color:#0B1F1Acc}
.lp .cta .url{font:700 15px/1.2 "Heebo","Nunito",sans-serif;color:#0b6b52;margin-top:4px}
.lp[lang=ar],.lp[lang=ar] *{font-family:"Baloo Bhaijaan 2","Heebo","Nunito",sans-serif!important}.lp[lang=ar] .yr,.lp[lang=ar] .gname{letter-spacing:0}
"""


def _name_html(name):
    em = EMOJI_RE.search(name)
    return (_e(name[:em.start()].rstrip()) + f' <span class="em">{_e(em.group().strip())}</span>') if em else _e(name)


def card(slides, m):
    cover, cta = slides[0], slides[-1]
    T = m["T"]
    won = {}
    for s in slides:
        if s.get("winner"):
            won.setdefault(s["winner"], []).append((CARD_ICON.get(s["kind"], "🏆"), s["label"]))
    people = sorted(won.items(), key=lambda kv: -len(kv[1]))[:5]
    def row(n, aw):
        # Name first, then every award in one style; the circle carries the top award's emoji.
        labs = "".join(f"<span>{_e(lab)}</span>" for _, lab in aw)
        return (f'<div class="who"><div class="av"><span>{_e(aw[0][0])}</span></div><div class="bd">'
                f'<div class="nm"><bdi>{_e(n)}</bdi></div><div class="aw">{labs}</div></div></div>')
    rows = "".join(row(n, aw) for n, aw in people)
    return (f'<div class="yr">{_e(cover["label"])}</div><div class="gname"><bdi>{_name_html(cover["figure"])}</bdi></div>'
            f'<div class="tot">{_e(cover["line"])}</div><div class="ppl">{rows}</div>'
            f'<div class="cta"><div class="qr">{m["qr"]}</div><div class="t"><div class="h">{_e(T["card_forward"])}</div>'
            f'<div class="s">{_e(T["card_send"])}</div><bdi dir="ltr" class="url">{_e(cta["url"])}</bdi></div></div>')
