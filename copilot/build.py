#!/usr/bin/env python3
"""Build the Microsoft Copilot release files for the zh-ebn-report skill.

Some Copilot chats do not accept .zip uploads, so this script flattens the
skill's knowledge base (SKILL.md + references/*.md) into one Markdown file and
copies the condensed agent instructions next to it. Stdlib only.

Outputs (in --out, default dist/):
  zh-ebn-report-copilot.md / .txt               knowledge file (identical content)
  zh-ebn-report-copilot-instructions.md / .txt  agent instructions (<= 8000 chars)

Usage: python copilot/build.py [--out dist] [--version <label>]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "zh-ebn-report"
COPILOT_DIR = ROOT / "copilot"

# Copilot agent "Instructions" field limit.
INSTRUCTIONS_MAX_CHARS = 8000

# Reading order in the bundle. References not listed here are appended
# alphabetically so a newly added file is never silently dropped.
REFERENCE_ORDER = [
    "topic-selection.md",
    "pico-and-search.md",
    "appraisal-tools.md",
    "reading-report-template.md",
    "case-report-template.md",
    "gordon-11-patterns.md",
    "phrasing-bank.md",
    "ai-disclosure.md",
]
# Pipeline-only material that cannot be used inside Copilot.
REFERENCE_EXCLUDE = {"subagent-roles.md"}

# SKILL.md sections (by H2 heading prefix) that only describe the Python pipeline.
SKILL_SECTIONS_DROP = ["## 自動化 Pipeline"]

FENCE_RE = re.compile(r"^\s*(```|~~~)")
HEADING_RE = re.compile(r"^(#{1,5}) ")


def strip_frontmatter(text: str) -> str:
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[end + 5 :].lstrip("\n")
    return text


def drop_sections(text: str, prefixes: list[str]) -> str:
    out, skipping, in_fence = [], False, False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
        if not in_fence and line.startswith("## "):
            skipping = any(line.startswith(p) for p in prefixes)
        if not skipping:
            out.append(line)
    return "\n".join(out) + "\n"


def demote_headings(text: str) -> str:
    """Shift every heading down one level (outside code fences)."""
    out, in_fence = [], False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
        elif not in_fence and HEADING_RE.match(line):
            line = "#" + line
        out.append(line)
    return "\n".join(out) + "\n"


def first_heading(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


def adapt_skill(text: str) -> str:
    text = strip_frontmatter(text)
    text = drop_sections(text, SKILL_SECTIONS_DROP)
    text = text.replace("先用 `ask_user_input_v0` 工具詢問", "先向使用者提問")
    lines = [
        ln
        for ln in text.splitlines()
        if not ln.startswith("**本階段 dispatch**")
        and not any(f"references/{name}" in ln for name in REFERENCE_EXCLUDE)
    ]
    return "\n".join(lines) + "\n"


def link_references(text: str, titles: dict[str, str]) -> str:
    """Rewrite `references/x.md` file paths as section names in this bundle."""
    for name, title in titles.items():
        text = text.replace(f"`references/{name}`", f"〈{title}〉一節")
        text = text.replace(f"references/{name}", f"〈{title}〉一節")
    return text


def ordered_references() -> list[Path]:
    ref_dir = SKILL_DIR / "references"
    available = {p.name: p for p in ref_dir.glob("*.md")}
    names = [n for n in REFERENCE_ORDER if n in available]
    names += sorted(n for n in available if n not in names and n not in REFERENCE_EXCLUDE)
    missing = [n for n in REFERENCE_ORDER if n not in available]
    if missing:
        print(f"warning: listed references not found: {missing}", file=sys.stderr)
    return [available[n] for n in names]


def build_knowledge(version: str) -> str:
    refs = ordered_references()
    ref_texts = {p.name: p.read_text(encoding="utf-8") for p in refs}
    titles = {name: first_heading(t, name) for name, t in ref_texts.items()}

    parts = [(COPILOT_DIR / "preamble.md").read_text(encoding="utf-8").replace("{version}", version)]
    parts.append(demote_headings(adapt_skill((SKILL_DIR / "SKILL.md").read_text(encoding="utf-8"))))
    for name, text in ref_texts.items():
        parts.append(f"---\n\n<!-- 來源：references/{name} -->\n\n" + demote_headings(text))

    bundle = "\n".join(p.rstrip("\n") + "\n" for p in parts)
    return link_references(bundle, titles)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=ROOT / "dist")
    ap.add_argument("--version", default="local")
    args = ap.parse_args()

    instructions = (COPILOT_DIR / "instructions.md").read_text(encoding="utf-8")
    if len(instructions) > INSTRUCTIONS_MAX_CHARS:
        print(
            f"error: copilot/instructions.md is {len(instructions)} chars; "
            f"Copilot agents accept at most {INSTRUCTIONS_MAX_CHARS}",
            file=sys.stderr,
        )
        return 1

    knowledge = build_knowledge(args.version)

    args.out.mkdir(parents=True, exist_ok=True)
    outputs = {
        "zh-ebn-report-copilot": knowledge,
        "zh-ebn-report-copilot-instructions": instructions,
    }
    for stem, content in outputs.items():
        for ext in (".md", ".txt"):
            path = args.out / f"{stem}{ext}"
            path.write_text(content, encoding="utf-8")
            print(f"wrote {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path} "
                  f"({len(content)} chars, {len(content.encode('utf-8'))} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
