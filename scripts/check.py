#!/usr/bin/env python3
"""Repository gate for mdcu-er-trauma-2569.

Verifies the required files, the one-page guide's internal references, the
print PDF, the OG card, the web manifest, every JSON file and the absence of
committed secrets. Run locally with `python scripts/check.py`.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    "index.html",
    "ER-Trauma-2569.pdf",
    "assets/og-card.png",
    "assets/site.webmanifest",
    "assets/favicon.svg",
    "docs/preview.png",
    "docs/releases/v1.0.0.md",
    "README.md",
    "CHANGELOG.md",
    "LICENSE",
    ".nojekyll",
]

SKIP_DIRS = {".git", "node_modules"}
TEXT_SUFFIXES = {
    ".html", ".css", ".js", ".json", ".md", ".py", ".yml", ".yaml", ".txt", ".svg", ".webmanifest",
}
SECRET_PATTERNS = [
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"), "GitHub token"),
    (re.compile(r"sk-[A-Za-z0-9]{32,}"), "API key"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key"),
    (re.compile("-----BEGIN " + r"(?:RSA |EC |OPENSSH )?" + "PRIVATE KEY" + "-----"), "private key"),
]
PLACEHOLDER = re.compile(r"(?i)(your[-_ ]|<[^>]+>|\.\.\.|example|placeholder)")

errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def tracked_files() -> list[Path]:
    return [
        path
        for path in sorted(ROOT.rglob("*"))
        if path.is_file() and not any(part in SKIP_DIRS for part in path.parts)
    ]


def check_required_files() -> None:
    for rel in REQUIRED_FILES:
        if not (ROOT / rel).is_file():
            fail(f"missing required file: {rel}")


def check_index_html() -> None:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    if len(html) < 50_000:
        fail(f"index.html is only {len(html)} chars — expected the full one-page guide")
    if "ER &amp; Trauma 2569" not in html:
        fail("index.html does not carry the 'ER & Trauma 2569' headline")
    for ref in re.findall(r'(?:href|src)="([^"]+)"', html):
        if ref.startswith(("http://", "https://", "mailto:", "data:", "#")):
            continue
        target = ref.split("#")[0].split("?")[0]
        if target and not (ROOT / target).exists():
            fail(f"index.html references a missing file: {target}")


def check_pdf() -> None:
    pdf = (ROOT / "ER-Trauma-2569.pdf").read_bytes()
    if not pdf.startswith(b"%PDF"):
        fail("ER-Trauma-2569.pdf is not a PDF")
    if len(pdf) < 10_000:
        fail(f"ER-Trauma-2569.pdf looks empty ({len(pdf)} bytes)")


def check_og_card() -> None:
    card = (ROOT / "assets/og-card.png").read_bytes()
    if card[:8] != b"\x89PNG\r\n\x1a\n":
        fail("assets/og-card.png is not a PNG")
    if len(card) > 1024 * 1024:
        fail(f"assets/og-card.png is {len(card)} bytes — over 1 MB")


def check_manifest() -> None:
    manifest = json.loads((ROOT / "assets/site.webmanifest").read_text(encoding="utf-8"))
    for icon in manifest.get("icons", []):
        src = icon.get("src", "")
        if not (ROOT / "assets" / src).is_file():
            fail(f"site.webmanifest icon missing: assets/{src}")
    start_url = manifest.get("start_url", "")
    if not start_url:
        fail("site.webmanifest has no start_url")
    else:
        target = (ROOT / "assets" / start_url.split("#")[0].split("?")[0]).resolve()
        if not target.is_file():
            fail(f"site.webmanifest start_url does not resolve to a file: {start_url}")


def check_release_notes() -> None:
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    for version in re.findall(r"^##\s+\[?(\d+\.\d+\.\d+)\]?", changelog, re.MULTILINE):
        notes = ROOT / "docs" / "releases" / f"v{version}.md"
        if not notes.is_file():
            fail(f"CHANGELOG lists {version} but docs/releases/v{version}.md is missing")


def check_json_files() -> None:
    for path in tracked_files():
        if path.suffix.lower() == ".json" or path.name == "site.webmanifest":
            try:
                json.loads(path.read_text(encoding="utf-8-sig"))
            except Exception as exc:  # noqa: BLE001 - report the parse error as-is
                fail(f"{path.relative_to(ROOT)} does not parse as JSON: {exc}")


def check_secrets() -> None:
    for path in tracked_files():
        if path.suffix.lower() not in TEXT_SUFFIXES or path.name == "check.py":
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            if PLACEHOLDER.search(line):
                continue
            for pattern, label in SECRET_PATTERNS:
                if pattern.search(line):
                    fail(f"possible {label} in {path.relative_to(ROOT)}:{lineno}")


def main() -> int:
    check_required_files()
    check_index_html()
    check_pdf()
    check_og_card()
    check_manifest()
    check_release_notes()
    check_json_files()
    check_secrets()

    if errors:
        print("Gate failed:", file=sys.stderr)
        for message in errors:
            print(f"  - {message}", file=sys.stderr)
        return 1
    print("Gate passed: required files, index.html references, PDF, OG card, manifest, JSON, secret scan.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
