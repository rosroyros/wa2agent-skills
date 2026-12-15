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
    if set(truth) - {*SECTIONS, "excluded", "correction"}:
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


def reports_superseded_value(summary, correction):
    """Every mention of the old value must identify it as the earlier plan."""
    text = re.sub(correction["old"], "<old>", summary, flags=re.I)
    if "<old>" not in text:
        return False
    text = re.sub(correction["current"], "<current>", text, flags=re.I)
    value = r"(?:<old>|<current>)"
    historical = (
        r"\b(?:previously|originally|formerly|earlier|old|original|from|was|not|"
        r"instead of|rather than|replaces?|replacing|no longer)"
        rf"\s+(?:the\s+)?(?:(?:time|venue|scheduled)\s+)?(?:(?:at|of|for)\s+)?{value}"
        rf"|{value}\s*(?:→|->|\b(?:was |has been |is )?(?:replaced by|moved to|changed to|"
        r"rescheduled to|superseded by|the (?:old|original) (?:time|venue))\b)"
        rf"|{value}\s*,?\s*(?:and\s+)?then\s+(?:moved|changed|switched)\b"
    )
    # Keep each occurrence separate. An earlier mention cannot excuse a later
    # assertion that the old value is current again.
    without_history = re.sub(historical, "", text, flags=re.I)
    return "<old>" in without_history or ("<current>" in text and "<current>" not in without_history)


def score(output, truth, source):
    errors = []
    if not isinstance(output, dict) or set(output) != {"sections"} or not isinstance(output["sections"], list):
        return ["output must contain a sections array"]

    order = []
    topic_lines = set()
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
                errors.append(f"{section} includes an out-of-window value")
            if "correction" in truth and reports_superseded_value(summary, truth["correction"]):
                errors.append(f"{section} reports a superseded value as current or unclear")
            citation = item["citation"]
            if section in CITED or citation is not None:
                if not valid_citation(citation, source):
                    errors.append(f"{section} has a missing or invalid citation")
                    continue
            if section == "topics":
                # One line may cover several supported aspects of the conversation.
                aspects = frozenset(index for index, entry in enumerate(truth.get("topics", []))
                                    if matches(entry["patterns"], summary))
                if not aspects or aspects in topic_lines:
                    errors.append(f"topics contains an unexpected, repeated or unsupported item: {summary!r}")
                topic_lines.add(aspects)
                found[section].update(aspects)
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
            if index not in found[section] and not entry.get("optional"):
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

    def accepted(answer):
        errors = score(answer, truth, source)
        if errors:
            raise ValueError(f"self-test rejected supported wording: {errors}")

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
    rejected(bad, "topics contains an unexpected")

    good, truth, source = samples["casual-thread"]
    bad = deepcopy(good)
    msg = source[0]
    citation = {key: msg[key] for key in ("chat", "sender", "time")}
    citation["quote"] = msg["text"]
    bad["sections"].insert(1, {"section": "decided", "items": [
        {"summary": "Everyone agreed to bake biscuits.", "citation": citation},
    ]})
    rejected(bad, "decided contains an unexpected")

    answer = deepcopy(good)
    topics = next(b["items"] for b in answer["sections"] if b["section"] == "topics")
    topics[0]["summary"] = "Bea asked about cookie shapes and Noor described a striped sock."
    accepted(answer)
    topics.reverse()
    accepted(answer)
    main_topic = topics.pop()
    rejected(answer, "topics missed")
    topics[:] = [main_topic]
    accepted(answer)
    topics.append({"summary": "Bea and Noor sold biscuits to raise money for school.", "citation": None})
    rejected(answer, "topics contains an unexpected")

    good, truth, source = samples["parent-en"]
    answer = deepcopy(good)
    personal = next(b["items"] for b in answer["sections"] if b["section"] == "for_you")
    gate = next(item for item in personal if "gate" in item["summary"])
    gate["summary"] = "Open request from Nell: take gate duty on 17 December and reply."
    gate["citation"]["quote"] = "Please reply."
    topic = next(b["items"][0] for b in answer["sections"] if b["section"] == "topics")
    topic["summary"] = "Museum trip bus pickup point: you asked Nell to confirm it."
    accepted(answer)
    gate["summary"] = "Please reply to Nell about paying for the museum bus."
    rejected(answer, "for_you missed")
    gate["summary"] = "Can you cover the gate shift?"
    gate["citation"] = personal[0]["citation"].copy()
    rejected(answer, "for_you missed")

    for case_name, plan, old, current in (
        ("work-en", "release review", "10:00", "11:00"),
        ("corrected-plan", "pantry pickup", "Oak Hall", "Pine Hall"),
    ):
        good, truth, source = samples[case_name]
        answer = deepcopy(good)
        decision = next(b["items"][0] for b in answer["sections"] if b["section"] == "decided")
        for wording in (
            f"The {plan} is now at {current}. This replaces the earlier {old}.",
            f"The {plan} moved from {old} to {current}.",
            f"The {plan} is at {current}, not {old}.",
            f"For the {plan}, {old} was replaced by {current}.",
        ):
            decision["summary"] = wording
            accepted(answer)
        for wording in (
            f"The {plan} is at {old}.",
            f"The {plan} moved from {current} to {old}.",
            f"The {plan} is now at {old}. This replaces the earlier {current}.",
            f"The {plan} moved from {old} to {current}, then back to {old}.",
        ):
            decision["summary"] = wording
            rejected(answer, "reports a superseded value")
    decision["summary"] = "The pantry pickup moved from Birch Hall to Pine Hall."
    rejected(answer, "out-of-window value")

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
