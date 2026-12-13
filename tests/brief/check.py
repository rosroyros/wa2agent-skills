#!/usr/bin/env python3
"""Score structured WhatsApp Brief fixture output against its truth and export."""

import argparse
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import re
import subprocess
import sys


HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures"
READER = HERE.parents[1] / "skills" / "whatsapp-brief" / "scripts" / "messages.py"
SECTIONS = ("urgent", "events", "todos", "followups", "waiting", "check")
TOGGLES = ("events", "todos", "followups")
CITATION_FIELDS = {"chat", "sender", "time", "quote"}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def has_text(value):
    return isinstance(value, str) and bool(value.strip())


def load_case(case):
    setup = read_json(case / "setup.json")
    truth = read_json(case / "truth.json")
    if not isinstance(truth, dict) or set(truth) - set(SECTIONS):
        raise ValueError(f"{case.name} has an invalid truth section")
    if any(type(setup[field]) is not bool for field in TOGGLES):
        raise ValueError(f"{case.name} has a non-boolean section toggle")
    disabled = {field for field in TOGGLES if not setup[field]}
    if any(truth.get(section) for section in disabled) or len(truth.get("check", [])) > 1:
        raise ValueError(f"{case.name} has truth in a disabled section or more than one Check item")

    content = subprocess.check_output([
        sys.executable, str(READER), str(case / setup["export"]), "--chat", setup["chat"],
        "--since", setup["since"], "--until", setup["until"],
    ], encoding="utf-8")
    since = datetime.fromisoformat(setup["since"])
    until = datetime.fromisoformat(setup["until"])
    source = {}
    for line in content.split("\n"):
        if not line:
            continue
        message = json.loads(line)
        when = datetime.fromisoformat(message["time"])
        if (message["time"] != when.isoformat(timespec="seconds")
                or not since <= when < until
                or message["chat"].casefold() != setup["chat"].casefold()
                or not all(has_text(message[key]) for key in ("chat", "sender", "text"))):
            raise ValueError(f"{case.name} reader returned an invalid source message")
        source.setdefault(message["time"], []).append(message)

    for section, entries in truth.items():
        if not isinstance(entries, list):
            raise ValueError(f"{case.name} {section} truth must be an array")
        for entry in entries:
            patterns = entry["patterns"]
            if (not isinstance(patterns, list) or not patterns
                    or not all(has_text(pattern) for pattern in patterns)
                    or not has_text(entry["summary"])
                    or not all(re.search(pattern, entry["summary"], re.I) for pattern in patterns)):
                raise ValueError(f"{case.name} {section} has invalid truth patterns or summary")
            if len(source.get(entry["time"], [])) != 1:
                raise ValueError(f"{case.name} {section} needs one source message at {entry['time']}")
    return truth, disabled, source


def citation_issue(citation, source):
    if citation is None:
        return "missing_citations"
    if not isinstance(citation, dict) or set(citation) - CITATION_FIELDS:
        return "invalid_citations"
    if not CITATION_FIELDS <= citation.keys() or any(
        citation[field] is None or citation[field] == "" for field in CITATION_FIELDS
    ):
        return "missing_citations"
    if not all(has_text(citation[field]) for field in CITATION_FIELDS):
        return "invalid_citations"
    if not any(char.isalnum() for char in citation["quote"]):
        return "invalid_citations"
    if not any(
        citation["chat"] == message["chat"] and citation["sender"] == message["sender"]
        and citation["quote"] in message["text"]
        for message in source.get(citation["time"], [])
    ):
        return "invalid_citations"
    return None


def match_items(items, entries, cited_times):
    candidates = []
    for item, cited_time in zip(items, cited_times):
        summary = item.get("summary") if isinstance(item, dict) else None
        matches = [
            index for index, entry in enumerate(entries)
            if has_text(summary) and all(re.search(p, summary, re.I) for p in entry["patterns"])
        ]
        candidates.append(sorted(matches, key=lambda index: entries[index]["time"] != cited_time))

    # Find a one-to-one assignment, moving earlier matches when needed to preserve recall.
    owners = {}

    def assign(item_number, seen):
        for index in candidates[item_number]:
            if index not in owners:
                owners[index] = item_number
                return True
        for index in candidates[item_number]:
            if index not in seen:
                seen.add(index)
                if assign(owners[index], seen):
                    owners[index] = item_number
                    return True
        return False

    for item_number in sorted(range(len(items)), key=lambda index: cited_times[index] is None):
        assign(item_number, set())
    return {item: entry for entry, item in owners.items()}


def score(output, truth, disabled, source):
    errors = []
    reported = {section: [] for section in SECTIONS}
    if not isinstance(output, dict) or set(output) != {"sections"} or not isinstance(output["sections"], list):
        errors.append("output must be an object with a sections array")
    else:
        order = []
        for block in output["sections"]:
            if not isinstance(block, dict) or block.get("section") not in SECTIONS:
                errors.append("unknown or malformed section")
                continue
            section = block["section"]
            if section in order:
                errors.append(f"{section} is repeated")
            order.append(section)
            if section in disabled:
                errors.append(f"{section} is disabled")
            if set(block) != {"section", "items"} or not isinstance(block["items"], list) or not block["items"]:
                errors.append(f"{section} must contain a nonempty items array and no extra fields")
                continue
            reported[section].extend(block["items"])
        if order != sorted(order, key=SECTIONS.index):
            errors.append("sections are out of order")
    if len(reported["check"]) > 1:
        errors.append("check can contain at most one item")

    results = {}
    for section, items in reported.items():
        entries = truth.get(section, [])
        citations = [item.get("citation") if isinstance(item, dict) else None for item in items]
        issues = [citation_issue(citation, source) for citation in citations]
        times = [citation["time"] if issue is None else None for citation, issue in zip(citations, issues)]
        matched = match_items(items, entries, times)
        counts = {
            "recalled": len(matched), "expected": len(entries),
            "false_items": len(items) - len(matched), "missing_citations": 0, "invalid_citations": 0,
        }
        for index, item in enumerate(items):
            label = f"{section} item {index + 1}"
            if (not isinstance(item, dict) or set(item) - {"summary", "citation"}
                    or not has_text(item.get("summary"))):
                errors.append(f"{label} must contain a summary and citation with no extra fields")
            expected = entries[matched[index]] if index in matched else None
            if expected is None:
                errors.append(f"{label} does not match an unused expected item")
            issue = issues[index]
            if issue is None and expected is not None and times[index] != expected["time"]:
                issue = "invalid_citations"
            if issue:
                counts[issue] += 1
                errors.append(f"{label} has a {'missing' if issue == 'missing_citations' else 'wrong'} citation")
        for index, entry in enumerate(entries):
            if index not in matched.values():
                errors.append(f"{section} missed {entry['summary']!r}")
        results[section] = counts
    return results, errors


def perfect_output(truth, source):
    sections = []
    for section in SECTIONS:
        items = []
        for entry in truth.get(section, []):
            message = source[entry["time"]][0]
            citation = {key: message[key] for key in ("chat", "sender", "time")}
            citation["quote"] = message["text"].strip()[:80].rstrip()
            items.append({"summary": entry["summary"], "citation": citation})
        if items:
            sections.append({"section": section, "items": items})
    return {"sections": sections}


def self_test():
    cases = sorted(path.parent for path in FIXTURES.glob("*/setup.json"))
    samples = {}
    for case in cases:
        fixture = load_case(case)
        output = perfect_output(fixture[0], fixture[2])
        _, errors = score(output, *fixture)
        if errors:
            raise ValueError(f"{case.name} correct output failed: {errors}")
        samples[case.name] = (output, fixture)

    def planted(output, fixture, expected_error, section=None, **expected_counts):
        results, errors = score(output, *fixture)
        if not any(expected_error in error for error in errors) or any(
            results[section][key] != value for key, value in expected_counts.items()
        ):
            raise ValueError(f"self-test missed {expected_error!r}: {errors}, {results}")

    populated = next(((output, fixture) for output, fixture in samples.values()
                      if len(output["sections"]) > 1 and not fixture[1]), None)
    toggled = next(((output, fixture) for output, fixture in samples.values()
                    if output["sections"] and fixture[1]), None)
    if populated is None or toggled is None:
        raise ValueError("self-test needs a multi-section fixture and a fixture with a disabled section")

    output, fixture = populated
    section = output["sections"][0]["section"]
    original = output["sections"][0]["items"][0]
    for field in sorted(CITATION_FIELDS):
        bad = deepcopy(output)
        bad["sections"][0]["items"][0]["citation"][field] = "<invented>"
        planted(bad, fixture, "wrong citation", section, invalid_citations=1)
    bad = deepcopy(output)
    cited_message = fixture[2][original["citation"]["time"]][0]
    if "." not in cited_message["text"]:
        raise ValueError("self-test needs a literal period in the cited message")
    bad["sections"][0]["items"][0]["citation"]["quote"] = "."
    planted(bad, fixture, "wrong citation", section, invalid_citations=1)
    bad = deepcopy(output)
    del bad["sections"][0]["items"][0]["citation"]
    planted(bad, fixture, "missing citation", section, missing_citations=1)

    bad = deepcopy(output)
    other_message = next(rows[0] for time, rows in fixture[2].items()
                         if time != original["citation"]["time"])
    bad["sections"][0]["items"][0]["citation"] = {
        "chat": other_message["chat"], "sender": other_message["sender"], "time": other_message["time"],
        "quote": other_message["text"].strip()[:20],
    }
    planted(bad, fixture, "wrong citation", section, invalid_citations=1)

    bad = deepcopy(output)
    bad["sections"][0]["items"][0]["summary"] = "Unrelated noise"
    planted(bad, fixture, "does not match", section, false_items=1, invalid_citations=0)
    planted(bad, fixture, f"{section} missed")
    bad = deepcopy(output)
    bad["sections"][0]["items"].append(original)
    planted(bad, fixture, "does not match", section, false_items=1)

    bad = deepcopy(output)
    bad["sections"].append(bad["sections"][0])
    planted(bad, fixture, "is repeated")
    bad = deepcopy(output)
    bad["sections"][0]["items"] = []
    planted(bad, fixture, "nonempty items")
    bad = deepcopy(output)
    bad["sections"].reverse()
    planted(bad, fixture, "out of order")
    bad = deepcopy(output)
    check = next((block for block in bad["sections"] if block["section"] == "check"), None)
    if check is None:
        bad["sections"].append({"section": "check", "items": [original, original]})
    else:
        check["items"].append(check["items"][0])
    planted(bad, fixture, "at most one item")

    output, fixture = toggled
    bad = deepcopy(output)
    disabled = sorted(fixture[1])[0]
    bad["sections"].append({"section": disabled, "items": [original]})
    planted(bad, fixture, f"{disabled} is disabled")

    output, fixture = samples["work-en"]
    for wrong_amount in ("$450", "$45.99"):
        bad = deepcopy(output)
        todos = next(block["items"] for block in bad["sections"] if block["section"] == "todos")
        invoice = next(item for item in todos if "$45" in item["summary"])
        invoice["summary"] = invoice["summary"].replace("$45", wrong_amount)
        planted(bad, fixture, "does not match", "todos", false_items=1, invalid_citations=0)

    for case_name, event, venue, old_time, new_time, new_time_12h in (
        ("parent-en", "school concert", "town hall", "18:00", "19:00", "7:00 PM"),
        ("work-en", "release review", "Room Pine", "10:00", "11:00", "11 a.m."),
    ):
        output, fixture = samples[case_name]
        output = deepcopy(output)
        changed = next(block["items"][0] for block in output["sections"]
                       if block["section"] == "events")
        dated_event = f"the {event} on 13 December"
        for correct_summary in (
            f"Update {dated_event} to {new_time} in {venue}. It was previously at {old_time}.",
            f"Suggest updating {dated_event}. It is now at {new_time} in {venue}, not {old_time}.",
            f"For {dated_event} in {venue}, the time went from {old_time} to {new_time}.",
            f"Update: {dated_event} is at {new_time_12h} in {venue}.",
        ):
            changed["summary"] = correct_summary
            _, errors = score(output, *fixture)
            if errors:
                raise ValueError(f"self-test rejected a valid {case_name} event change: {errors}")
        for wrong_summary in (
            f"Update: {dated_event} is now at {old_time} in {venue}, not {new_time_12h}.",
            f"{dated_event} moved from {new_time} to {old_time} in {venue}.",
            f"Update: {dated_event} remains at {new_time} in {venue}.",
            f"{dated_event} is at {new_time} in {venue}.",
            f"{dated_event} moved from {old_time} to 12:30 in {venue}.",
            f"{dated_event} is now at 12:30 in {venue}. It was previously at {new_time}.",
            f"{dated_event} moved to {new_time} in the main office.",
        ):
            changed["summary"] = wrong_summary
            planted(output, fixture, "does not match", "events", false_items=1, invalid_citations=0)

    output, fixture = samples["parent-he"]
    output = deepcopy(output)
    party, excursion = next(block["items"] for block in output["sections"]
                            if block["section"] == "events")
    saved_summary = "שינוי: מסיבת הגן ב-13 בדצמבר באולם העירייה תתחיל ב-18:00 ולא ב-17:00. מומלץ לעדכן ביומן."
    for correct_summary in (
        saved_summary,
        "שעת חגיגת הגן היום נדחתה ל-18:00 באולם העירוני.",
        "מסיבת הגן ב-13.12 באולם העירייה זזה מ-17:00 ל-18:00.",
        "מסיבת הגן ב-13 בדצמבר באולם העירייה תתחיל עכשיו ב-18:00 (קודם ב-17:00).",
        "עדכון: מסיבת הגן ב-13 בדצמבר תתחיל ב-18:00 באולם העירייה.",
    ):
        party["summary"] = correct_summary
        _, errors = score(output, *fixture)
        if errors:
            raise ValueError(f"self-test rejected a valid Hebrew party change: {errors}")
    for wrong_summary in (
        "שינוי: מסיבת הגן ב-13 בדצמבר באולם העירייה תתחיל ב-17:00 ולא ב-18:00.",
        "מסיבת הגן ב-13 בדצמבר באולם העירייה זזה מ-18:00 ל-17:00.",
        "במקום 18:00, מסיבת הגן ב-13 בדצמבר תתחיל ב-17:00 באולם העירייה.",
        saved_summary.replace("אולם העירייה", "בית הספר"),
        saved_summary.replace("13 בדצמבר", "14 בדצמבר"),
        "מסיבת הגן ב-13 בדצמבר תתחיל ב-18:00 באולם העירייה.",
    ):
        party["summary"] = wrong_summary
        planted(output, fixture, "does not match", "events", false_items=1, invalid_citations=0)
    party["summary"] = saved_summary

    bad = deepcopy(output)
    earlier = fixture[2]["2026-12-12T09:00:00"][0]
    citation = next(block["items"][0]["citation"] for block in bad["sections"]
                    if block["section"] == "events")
    citation.update(time=earlier["time"], quote=earlier["text"])
    planted(bad, fixture, "wrong citation", "events", recalled=2, false_items=0, invalid_citations=1)

    excursion["summary"] = "הטיול למוזיאון ב-15 בדצמבר בוטל."
    planted(output, fixture, "does not match", "events", false_items=1, invalid_citations=0)

    _, errors = score({"sections": []}, {}, set(), {})
    if errors:
        raise ValueError(f"self-test rejected a valid empty brief: {errors}")
    print(f"Self-test passed for {len(samples)} fixtures and caught all planted errors.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", help="fixture directory or name under fixtures/")
    parser.add_argument("output", nargs="?", type=Path, help="structured brief JSON file")
    parser.add_argument("--self-test", action="store_true", help="check correct and deliberately wrong output")
    args = parser.parse_args()
    if args.self_test and (args.case or args.output):
        parser.error("--self-test takes no positional arguments")
    if not args.self_test and (not args.case or not args.output):
        parser.error("provide a fixture and output JSON, or use --self-test")
    try:
        if args.self_test:
            self_test()
            return 0
        case = Path(args.case)
        if not (case / "setup.json").is_file():
            case = FIXTURES / args.case
        results, errors = score(read_json(args.output), *load_case(case))
    except (OSError, ValueError, TypeError, KeyError, re.error, subprocess.CalledProcessError) as exc:
        parser.exit(2, f"ERROR {exc}\n")
    for section, counts in results.items():
        print(f"{section}: recall {counts['recalled']}/{counts['expected']}, "
              f"false items {counts['false_items']}, missing citations {counts['missing_citations']}, "
              f"invalid citations {counts['invalid_citations']}")
    for error in errors:
        print(f"FAIL {error}")
    print(f"{case.name}: {'FAIL' if errors else 'PASS'} ({len(errors)} errors)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
