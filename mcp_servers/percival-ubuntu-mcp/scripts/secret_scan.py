#!/usr/bin/env python3
"""Fail-fast secret scanner for CI security gates."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence


TEXT_SUFFIXES = {
    ".py",
    ".md",
    ".txt",
    ".toml",
    ".yaml",
    ".yml",
    ".json",
    ".ini",
    ".cfg",
    ".sh",
    ".env",
}

SKIP_DIRS = {
    ".git",
    ".venv",
    ".pytest_cache",
    "__pycache__",
    ".idea",
    "dist",
    "build",
}

KEY_VALUE_SECRET_RE = re.compile(
    r"""(?ix)
    \b(
      api[_-]?key |
      token |
      secret |
      password |
      passwd |
      client[_-]?secret
    )\b
    \s*[:=]\s*
    ["']?([^\s"',]{8,})["']?
    """
)

KNOWN_HIGH_RISK_PATTERNS: Sequence[tuple[str, re.Pattern[str]]] = (
    ("openai_like_key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("github_pat", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z\-_]{20,}\b")),
    ("venice_key", re.compile(r"\bVENICE_INFERENCE_KEY_[A-Za-z0-9_\-]{8,}\b")),
)

PLACEHOLDER_TOKENS = {
    "example",
    "placeholder",
    "dummy",
    "changeme",
    "redacted",
    "test",
    "testing",
    "your",
    "none",
    "null",
}


@dataclass
class Finding:
    rule: str
    path: str
    line: int
    excerpt: str


def _is_text_file(path: Path) -> bool:
    return path.suffix.lower() in TEXT_SUFFIXES


def _is_placeholder(value: str) -> bool:
    lower = value.lower()
    if lower in {"", "***redacted***", "xxxxxxxx", "00000000"}:
        return True
    if any(token in lower for token in PLACEHOLDER_TOKENS):
        return True
    if lower.startswith(("<", "${", "{{")):
        return True
    return False


def _scan_lines(path: Path, lines: Iterable[str]) -> list[Finding]:
    findings: list[Finding] = []
    for idx, line in enumerate(lines, start=1):
        line_text = line.rstrip("\n")
        if not line_text.strip():
            continue

        for rule, pattern in KNOWN_HIGH_RISK_PATTERNS:
            match = pattern.search(line_text)
            if match:
                findings.append(
                    Finding(
                        rule=rule,
                        path=str(path),
                        line=idx,
                        excerpt=line_text[:220],
                    )
                )

        for match in KEY_VALUE_SECRET_RE.finditer(line_text):
            key_name = match.group(1)
            value = match.group(2)
            if _is_placeholder(value):
                continue
            findings.append(
                Finding(
                    rule=f"key_value:{key_name.lower()}",
                    path=str(path),
                    line=idx,
                    excerpt=line_text[:220],
                )
            )
    return findings


def _iter_candidate_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(root).parts
        if any(part in SKIP_DIRS for part in rel_parts):
            continue
        if not _is_text_file(path):
            continue
        yield path


def scan_repo(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for path in _iter_candidate_files(root):
        try:
            contents = path.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
        except OSError:
            continue
        findings.extend(_scan_lines(path.relative_to(root), contents))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan repository for accidentally committed secrets.")
    parser.add_argument(
        "--path",
        default=".",
        help="Repository root to scan (default: current directory).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON output.",
    )
    args = parser.parse_args()

    root = Path(args.path).resolve()
    findings = scan_repo(root)

    if args.json:
        payload = [finding.__dict__ for finding in findings]
        print(json.dumps(payload, indent=2, ensure_ascii=True, sort_keys=True))
    else:
        if findings:
            print("Secret scan findings:")
            for finding in findings:
                print(f"- {finding.rule}: {finding.path}:{finding.line}: {finding.excerpt}")
        else:
            print("Secret scan passed: no high-risk findings.")

    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
