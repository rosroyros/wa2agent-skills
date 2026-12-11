#!/usr/bin/env python3
"""Check note attribution against the sampled messages in stats.json.

Usage: python3 scripts/check.py stats.json notes.json
This checks evidence that can be matched mechanically. It cannot judge whether
an unquoted joke is true, kind or funny; review those against the samples.
"""
import json
import re
import sys


DATE = r'\d{2} [A-Za-z]{3}'
CLOCK = r'\d{2}:\d{2}'
AWARDS = {'loudest', 'ghost', 'night_owl', 'early_bird', 'comedian', 'essayist',
          'voice_note_villain', 'media_machine', 'speed_demon', 'regret_award'}


def sample(raw, people):
    """Return (sender, time, body), or None if the format is ambiguous."""
    found = []
    digest = re.match(rf'^{DATE} ({CLOCK}) (.*)$', raw, re.S)
    for name in people:
        prefix = name + ' ('
        if raw.startswith(prefix):
            match = re.match(rf'^{DATE}(?: ({CLOCK}))?\): (.*)$', raw[len(prefix):], re.S)
            if match:
                found.append((name, match.group(1) or '', match.group(2)))
                continue
        if digest and digest.group(2).startswith(name + ': '):
            found.append((name, digest.group(1), digest.group(2)[len(name) + 2:]))
        elif raw.startswith(name + ': '):
            found.append((name, '', raw[len(name) + 2:]))
    return found[0] if len(found) == 1 else None


def normalize(text):
    text = text.translate(str.maketrans({'‘': "'", '’': "'", '“': '"', '”': '"', '\u200e': '', '\u200f': '', '\u061c': ''}))
    return ' '.join(text.split())


def contains(quote, body):
    quote = normalize(quote)
    if quote.endswith('…'):
        quote = quote[:-1].rstrip()
    elif quote.endswith('...'):
        quote = quote[:-3].rstrip()
    return bool(quote) and quote in normalize(body)


def word(char):
    return bool(char) and (char.isalpha() or char.isdigit())


def hebrew(char):
    return bool(char) and 'א' <= char <= 'ת'


def arabic(char):
    return bool(char) and ('\u0600' <= char <= '\u06ff' or '\u0750' <= char <= '\u077f'
                           or '\u08a0' <= char <= '\u08ff' or '\ufb50' <= char <= '\ufdff'
                           or '\ufe70' <= char <= '\ufeff')


def valid_line(line, who, people, bodies, aliases=None):
    # Check each quoted excerpt and hide verified excerpts from attribution
    # scanning: a person may name someone else in their own message.
    visible = list(line)
    quotes = {'"': '"', '“': '”', '„': '“', '«': '»', '‘': '’', "'": "'", '״': '״'}
    i = 0
    while i < len(line):
        start = line[i]
        if start == '"' and i > 0 and i + 1 < len(line) and hebrew(line[i - 1]) and hebrew(line[i + 1]):
            i += 1
            continue
        if start == "'":
            decade = (i + 3 < len(line) and line[i + 1].isdigit() and line[i + 2].isdigit()
                      and line[i + 3] == 's' and (i + 4 == len(line) or not word(line[i + 4])))
            if decade or line[i + 1:i + 3] == "n'":
                i += 1
                continue
        if start not in quotes or (i and word(line[i - 1]) and start in ("'", '‘', '״')):
            i += 1
            continue
        close = quotes[start]
        end = i + 1
        while end < len(line):
            if line[end] == close and (close not in ("'", '’') or end + 1 == len(line) or not word(line[end + 1])):
                break
            end += 1
        if end == len(line) or not any(contains(line[i + 1:end], body) for body in bodies):
            return False
        visible[i:end + 1] = ' ' * (end + 1 - i)
        i = end + 1
    named = ''.join(visible).lower()
    owners = {}
    def add_owner(form, owner):
        form = form.lower()
        if form in owners and owners[form] != owner:
            owners[form] = None
        else:
            owners[form] = owner
    for name in people:
        add_owner(name, name)
        parts = name.split()
        if len(parts) > 1:
            add_owner(parts[0], name)
    for name, alias in (aliases or {}).items():
        add_owner(alias, name)
    names = sorted(owners, key=lambda n: len(n.encode('utf-8')), reverse=True)
    i = 0
    while i < len(named):
        left_ok = not i or not word(named[i - 1])
        j = i - 1
        while j >= 0 and word(named[j]):
            j -= 1
        prefix = named[j + 1:i]
        hebrew_prefix = 0 < len(prefix) <= 3 and all(c in 'ושלמכבה' for c in prefix)
        arabic_prefix = 0 < len(prefix) <= 2 and all(c in 'وفبكل' for c in prefix)
        found = next((name for name in names if (left_ok or (hebrew_prefix and hebrew(name[0]))
                                                 or (arabic_prefix and arabic(name[0]))) and named.startswith(name, i)
                      and (i + len(name) == len(named) or not word(named[i + len(name)]))), None)
        if found:
            if owners[found] != who:
                return False
            i += len(found)
        else:
            i += 1
    return True


def check(stats, notes):
    errors = []
    people = {p['name'] for p in stats['people']}
    aliases = {}
    for name, short in notes.get('names', {}).items():
        if (name in people and isinstance(short, str) and short.strip() and len(short) <= 30
                and all(ord(c) >= 32 and not 0x7f <= ord(c) <= 0x9f and not 0x202a <= ord(c) <= 0x202e
                        and not 0x2066 <= ord(c) <= 0x2069 for c in short)
                and not any(bad in normalize(short).lower() for bad in ('http', '://', 'www.', 't.me', 'wa.me', '<', '>'))):
            aliases[name] = short
    shown = [' '.join(aliases.get(name, name).lower().split()) for name in people]
    if len(shown) != len(set(shown)):
        aliases = {}
    samples = []
    def collect(items, paired=False):
        for item in items:
            parts = item.split('  →  ') if paired else [item]
            if paired and len(parts) != 2:
                continue
            for part in parts:
                parsed = sample(part, people)
                if parsed:
                    samples.append(parsed)
    collect(stats.get('busiest_day_sample', []))
    for key, items in stats.get('award_samples', {}).items():
        collect(items, key in ('comedian', 'speed_demon'))
    digest = stats.get('digest', {})
    for items in digest.get('months', {}).values():
        collect(items)
    for items in digest.get('busy_days', {}).values():
        collect(items)
    for item in digest.get('laugh_moments', []):
        collect(item.get('before', []))
        collect([item.get('message', '')])
        collect(item.get('laughs', []))
    for index, moment in enumerate(notes.get('moments', [])):
        who, quote, line = moment.get('who', ''), moment.get('quote', ''), moment.get('line', '')
        if not any(sender == who and contains(quote, body) for sender, _, body in samples):
            errors.append(f'moments[{index}]: quote does not match the named sender')
        bodies = [body for sender, _, body in samples if sender == who]
        if not valid_line(line, who, people, bodies, aliases):
            errors.append(f'moments[{index}]: line names another sender or has an unsupported quote')
    for key, line in notes.get('award_lines', {}).items():
        winner = stats.get('awards', {}).get(key)
        if key not in AWARDS or not winner or winner not in people:
            errors.append(f'award_lines.{key}: unknown award or winner')
            continue
        bodies = []
        for item in stats.get('award_samples', {}).get(key, []):
            parts = item.split('  →  ') if key in ('comedian', 'speed_demon') else [item]
            if key in ('comedian', 'speed_demon') and len(parts) != 2:
                continue
            for part in parts:
                parsed = sample(part, people)
                if parsed and parsed[0] == winner:
                    bodies.append(parsed[2])
        if not valid_line(line, winner, people, bodies, aliases):
            errors.append(f'award_lines.{key}: line names another sender or has an unsupported quote')
    exchange = notes.get('speed_exchange')
    if exchange:
        winner = stats.get('awards', {}).get('speed_demon')
        matches = False
        for item in stats.get('award_samples', {}).get('speed_demon', []):
            parts = item.split('  →  ')
            if len(parts) != 2:
                continue
            ask, reply = (sample(part, people) for part in parts)
            if (ask and reply and winner in people and ask[0] == exchange.get('who')
                    and ask[0] != winner and reply[0] == winner
                    and ask[1] and ask[1] == exchange.get('ask_time')
                    and reply[1] and reply[1] == exchange.get('reply_time')
                    and contains(exchange.get('ask', ''), ask[2])
                    and contains(exchange.get('reply', ''), reply[2])):
                matches = True
                break
        if not matches:
            errors.append('speed_exchange: ask and reply must match one sampled pair and its senders and times')
    return errors


def main():
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        with open(sys.argv[1], encoding='utf-8') as f:
            stats = json.load(f)
        with open(sys.argv[2], encoding='utf-8') as f:
            notes = json.load(f)
        errors = check(stats, notes)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        print(f'Cannot check notes: {exc}', file=sys.stderr)
        return 2
    for error in errors:
        print('FAIL', error)
    if errors:
        return 1
    print('Attribution checks passed. Review unquoted claims and jokes against the samples.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
