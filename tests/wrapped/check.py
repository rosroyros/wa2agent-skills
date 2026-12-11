#!/usr/bin/env python3
"""Compare a stats.json (from wrapped.py or an agent run) to truth.json.

  python3 check.py truth.json stats.json [notes.json]  -> check counts and optional attribution
  python3 check.py --self-test DIR            -> proves the checker catches a wrong number
"""
import copy
import json
from pathlib import Path
import subprocess
import sys


def compare(truth, stats):
    errs = []
    a, t = stats["awards"], stats["totals"]
    people = {p["name"]: p for p in stats["people"]}

    def eq(label, want, got):
        if want != got:
            errs.append(f"{label}: want {want!r}, got {got!r}")

    eq("year", truth["year"], stats["year"])
    eq("messages", truth["messages"], t["messages"])
    for name, n in truth["per_person"].items():
        eq(f"messages[{name}]", n, people.get(name, {}).get("messages"))
    eq("extra people", [], sorted(set(people) - set(truth["per_person"])))
    for name, n in truth["media_per_person"].items():
        eq(f"media[{name}]", n, people.get(name, {}).get("media"))
    eq("loudest", truth["loudest"], a["loudest"])
    eq("ghost", truth["ghost"], a["ghost"])
    eq("night_owl", truth["night_owl"], a["night_owl"])
    eq("busiest_day", truth["busiest_day"], t["busiest_day"])
    eq("busiest_day_messages", truth["busiest_day_messages"], t["busiest_day_messages"])
    eq("top_emoji", truth["top_emoji"], stats["group_top_emoji"][0][0] if stats["group_top_emoji"] else None)
    eq("essayist", truth["essayist"], a["essayist"])
    if truth["voice_known"]:
        eq("voice_note_villain", truth["voice_top"], a["voice_note_villain"])
    return errs


def main():
    if sys.argv[1] == "--self-test":
        d = sys.argv[2]
        truth = json.load(open(f"{d}/truth.json", encoding="utf-8"))
        stats = json.load(open(f"{d}/stats.json", encoding="utf-8"))
        assert not compare(truth, stats), "baseline must pass for the self-test"
        bad = copy.deepcopy(stats)
        bad["people"][0]["messages"] += 1
        bad["awards"]["ghost"] = "Nobody"
        errs = compare(truth, bad)
        assert len(errs) >= 2, f"checker missed planted errors: {errs}"
        print("self-test ok: planted errors caught ->", errs)
        return
    truth = json.load(open(sys.argv[1], encoding="utf-8"))
    stats = json.load(open(sys.argv[2], encoding="utf-8"))
    errs = compare(truth, stats)
    for e in errs:
        print("FAIL", e)
    print(f"{truth['format']}: {'PASS' if not errs else 'FAIL'} ({len(errs)} errors)")
    if len(sys.argv) == 4:
        checker = Path(__file__).resolve().parents[2] / "skills/whatsapp-wrapped/scripts/check.py"
        notes_check = subprocess.run([sys.executable, str(checker), sys.argv[2], sys.argv[3]])
        if notes_check.returncode:
            sys.exit(notes_check.returncode)
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
