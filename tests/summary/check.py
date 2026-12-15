#!/usr/bin/env python3
"""Score structured WhatsApp group summary output against its truth and export."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess
import sys

from run import read_messages


FIXTURES = Path(__file__).resolve().parent / "fixtures"
SECTIONS = ("in_short", "decided", "dates", "for_you", "topics")
CITED = {"decided", "dates", "for_you"}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def matches(patterns, text):
    return all(re.search(pattern, text, re.I) for pattern in patterns)


def load_case(case):
    setup = read_json(case / "setup.json")
    truth = read_json(case / "truth.json")
    if set(truth) - {*SECTIONS, "excluded"}:
        raise ValueError(f"{case.name} has an unknown truth field")
    source = [json.loads(line) for line in read_messages(case, setup).splitlines()]
    for section in SECTIONS:
        for entry in truth.get(section, []):
            if not entry["patterns"] or not matches(entry["patterns"], entry["summary"]):
                raise ValueError(f"{case.name} has invalid {section} patterns")
            if section in CITED and sum(msg["time"] == entry["time"] for msg in source) != 1:
                raise ValueError(f"{case.name} needs one decisive message at {entry['time']}")
    return truth, source


def valid_citation(citation, source):
    if not isinstance(citation, dict) or set(citation) != {"chat", "sender", "time", "quote"}:
        return False
    quote = citation["quote"]
    return isinstance(quote, str) and any(c.isalnum() for c in quote) and any(
        all(citation[key] == msg[key] for key in ("chat", "sender", "time"))
        and quote in msg["text"] for msg in source
    )


def score(output, truth, source):
    errors = []
    if not isinstance(output, dict) or set(output) != {"sections"} or not isinstance(output["sections"], list):
        return ["output must contain a sections array"]

    order = []
    found = {section: set() for section in SECTIONS}
    for block in output["sections"]:
        if not isinstance(block, dict) or block.get("section") not in SECTIONS:
            errors.append("unknown or malformed section")
            continue
        section = block["section"]
        order.append(section)
        items = block.get("items")
        if set(block) != {"section", "items"} or not isinstance(items, list) or not items:
            errors.append(f"{section} needs a nonempty items array")
            continue
        for item in items:
            if (not isinstance(item, dict) or set(item) != {"summary", "citation"}
                    or not isinstance(item["summary"], str) or not item["summary"].strip()):
                errors.append(f"{section} has a malformed item")
                continue
            summary = item["summary"]
            if any(re.search(p, summary, re.I) for p in truth.get("excluded", [])):
                errors.append(f"{section} includes a superseded or out-of-window value")
            citation = item["citation"]
            if section in CITED or citation is not None:
                if not valid_citation(citation, source):
                    errors.append(f"{section} has a missing or invalid citation")
                    continue
            for index, entry in enumerate(truth.get(section, [])):
                if index in found[section] or not matches(entry["patterns"], summary):
                    continue
                if section in CITED and (citation["time"] != entry["time"] or
                        not matches([entry.get("quote_pattern", "")], citation["quote"])):
                    continue
                found[section].add(index)
                break
            else:
                errors.append(f"{section} contains an unexpected or unsupported item: {summary!r}")
    if order != sorted(set(order), key=SECTIONS.index):
        errors.append("sections repeated or out of order")
    for section in SECTIONS:
        for index, entry in enumerate(truth.get(section, [])):
            if index not in found[section]:
                errors.append(f"{section} missed {entry['summary']!r}")
    return errors


def reference_answer(truth, source):
    sections = []
    for section in SECTIONS:
        items = []
        for entry in truth.get(section, []):
            citation = None
            if section in CITED:
                msg = next(msg for msg in source if msg["time"] == entry["time"])
                citation = {key: msg[key] for key in ("chat", "sender", "time")}
                citation["quote"] = msg["text"]
            items.append({"summary": entry["summary"], "citation": citation})
        if items:
            sections.append({"section": section, "items": items})
    return {"sections": sections}


def self_test():
    samples = {}
    for case in sorted(path.parent for path in FIXTURES.glob("*/setup.json")):
        truth, source = load_case(case)
        good = reference_answer(truth, source)
        errors = score(good, truth, source)
        if errors:
            raise ValueError(f"{case.name} correct output failed: {errors}")
        samples[case.name] = (good, truth, source)

    def rejected(answer, expected_error):
        errors = score(answer, truth, source)
        if not any(expected_error in err for err in errors):
            raise ValueError(f"self-test missed {expected_error!r}: {errors}")

    good, truth, source = samples["corrected-plan"]
    bad = deepcopy(good)
    decision = next(b["items"][0] for b in bad["sections"] if b["section"] == "decided")
    original = decision["citation"].copy()
    for field in original:
        decision["citation"] = {**original, field: "<invented>"}
        rejected(bad, "invalid citation")
    earlier = next(msg for msg in source if "Oak Hall" in msg["text"])
    decision["citation"] = {key: earlier[key] for key in ("chat", "sender", "time")}
    decision["citation"]["quote"] = earlier["text"]
    rejected(bad, "decided missed")
    decision["citation"] = original
    decision["summary"] = "The pickup moved from Pine Hall to Oak Hall."
    rejected(bad, "superseded")
    decision["summary"] = "The pickup is at Oak Hall."
    rejected(bad, "decided missed")

    bad = deepcopy(good)
    personal = next(b["items"] for b in bad["sections"] if b["section"] == "for_you")
    question = next(item for item in personal if "trolley" in item["summary"])
    personal.remove(question)
    bad["sections"].append({"section": "topics", "items": [question]})
    rejected(bad, "for_you missed")

    good, truth, source = samples["casual-thread"]
    bad = deepcopy(good)
    msg = source[0]
    citation = {key: msg[key] for key in ("chat", "sender", "time")}
    citation["quote"] = msg["text"]
    bad["sections"].insert(1, {"section": "decided", "items": [
        {"summary": "Everyone agreed to bake biscuits.", "citation": citation},
    ]})
    rejected(bad, "decided contains an unexpected")

    print(f"Self-test passed for {len(samples)} fixtures and caught all planted errors.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", help="fixture directory or name under fixtures/")
    parser.add_argument("output", nargs="?", type=Path, help="structured summary JSON file")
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
        errors = score(read_json(args.output), *load_case(case))
    except (OSError, ValueError, TypeError, KeyError, re.error, subprocess.CalledProcessError) as exc:
        parser.exit(2, f"ERROR {exc}\n")
    for error in errors:
        print(f"FAIL {error}")
    print(f"{case.name}: {'FAIL' if errors else 'PASS'} ({len(errors)} errors)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
