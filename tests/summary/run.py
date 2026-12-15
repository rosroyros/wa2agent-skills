#!/usr/bin/env python3
"""Run a synthetic group summary through an agent and score it, or print its exact prompt."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
SKILL = HERE.parents[1] / "skills" / "whatsapp-group-summary"


def read_messages(case, setup):
    return subprocess.check_output([
        sys.executable, str(SKILL / "scripts" / "messages.py"), str(case / setup["export"]),
        "--chat", setup["chat"], "--since", setup["since"], "--until", setup["until"],
    ], encoding="utf-8")


def make_prompt(case, schema):
    setup = json.loads((case / "setup.json").read_text())
    messages = read_messages(case, setup)
    return "\n\n".join([
        (SKILL / "SKILL.md").read_text(),
        "Summarize this chat for me. My name, the period and the complete read follow. "
        "I already have whatsapp-brief. Use only these inputs. Do not call tools.",
        json.dumps(setup, ensure_ascii=False),
        "Messages (JSON Lines)\n" + messages,
        "For this test, return the five sections as one JSON object using the schema below. "
        "Use the section keys in order and omit empty sections. Put the 2 to 4 sentences "
        "of In short in one item. Give each other thread or fact its own item within a section. "
        "Report only the final value of a corrected plan in your summaries. For Decided, Dates "
        "and deadlines and For you, cite the decisive message using its exact local timestamp "
        "and a short continuous quote. In short and Topics may use a null citation.",
        schema,
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", help="directory name under fixtures/")
    parser.add_argument("agent", choices=["prompt", "codex", "claude"])
    parser.add_argument("--model", help="explicit model for an agent run")
    args = parser.parse_args()
    case = HERE / "fixtures" / args.case
    if not (case / "setup.json").is_file():
        parser.error(f"unknown fixture: {args.case}")
    schema_file = HERE / "schema.json"
    schema = schema_file.read_text()
    prompt = make_prompt(case, schema)
    if args.agent == "prompt":
        print(prompt)
        return 0
    if not args.model:
        parser.error("select an agent model with --model")

    # Keep the answer key out of the model's prompt and working directory.
    with tempfile.TemporaryDirectory() as work:
        answer = Path(work) / "answer.json"
        if args.agent == "codex":
            subprocess.run([
                "codex", "exec", "--ephemeral", "--ignore-user-config", "--skip-git-repo-check",
                "--sandbox", "read-only", "--model", args.model, "-c", "model_reasoning_effort=high",
                "--output-schema", str(schema_file), "--output-last-message", str(answer), "-",
            ], cwd=work, input=prompt, text=True, stdout=subprocess.DEVNULL, check=True)
        else:
            response = subprocess.check_output([
                "claude", "-p", "--model", args.model, "--effort", "high", "--safe-mode",
                "--no-session-persistence", "--tools", "", "--output-format", "json",
                "--json-schema", schema,
            ], cwd=work, input=prompt, text=True)
            result = json.loads(response)
            if result.get("is_error") or "structured_output" not in result:
                sys.exit(f"Claude did not return a structured summary: {result.get('result', '')}")
            answer.write_text(json.dumps(result["structured_output"], ensure_ascii=False))

        print(answer.read_text(), flush=True)
        return subprocess.run([sys.executable, str(HERE / "check.py"), args.case, str(answer)]).returncode


if __name__ == "__main__":
    sys.exit(main())
