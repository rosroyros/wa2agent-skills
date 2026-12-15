#!/usr/bin/env python3
"""Read WhatsApp exports locally and emit text messages as JSON Lines."""
# Copied from skills/whatsapp-brief/scripts/messages.py for standalone skill installs.
import argparse
import datetime as dt
import importlib.util
import json
from pathlib import Path
import sys

PARSER = Path(__file__).resolve().parents[2] / "whatsapp-wrapped" / "scripts" / "wrapped.py"
if not PARSER.is_file():
    sys.exit("Missing sibling parser: install whatsapp-wrapped alongside whatsapp-group-summary.")
spec = importlib.util.spec_from_file_location("whatsapp_wrapped", PARSER)
wrapped = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wrapped)


def local_time(value):
    try:
        result = dt.datetime.fromisoformat(value)
        if result.tzinfo is not None:
            raise ValueError("time zone offsets are not supported")
        return result
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"Use a local ISO date or date-time: {exc}") from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exports", nargs="+", help="WhatsApp .txt or .zip exports")
    parser.add_argument("--since", type=local_time, help="inclusive local ISO date or date-time")
    parser.add_argument("--until", type=local_time, help="exclusive local ISO date or date-time")
    parser.add_argument("--chat", help="exact chat name, case-insensitive")
    parser.add_argument("--me", help="exact sender name, case-insensitive; own messages only")
    args = parser.parse_args()
    if args.since and args.until and args.since >= args.until:
        parser.error("--since must be earlier than --until")
    matched = False
    for path in args.exports:
        try:
            content, name = wrapped.read_export(path)
            name = name or Path(path).stem
            if args.chat and name.casefold() != args.chat.casefold():
                continue
            matched = True
            messages, _, _ = wrapped.parse(content)
            for msg in messages:
                when = msg["when"]
                if msg["kind"] != "text":
                    continue
                if args.since and when < args.since:
                    continue
                if args.until and when >= args.until:
                    continue
                if args.me and msg["sender"].casefold() != args.me.casefold():
                    continue
                record = {
                    "chat": name,
                    "sender": msg["sender"],
                    "time": when.isoformat(timespec="seconds"),
                    "text": msg["text"],
                }
                print(json.dumps(record, ensure_ascii=False, separators=(",", ":")))
        except (OSError, ValueError, UnicodeError) as exc:
            sys.exit(f"{path}: {exc}")
    if args.chat and not matched:
        sys.exit(f"No input export matches chat: {args.chat}")


if __name__ == "__main__":
    main()
