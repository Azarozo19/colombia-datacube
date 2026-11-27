#!/usr/bin/env python3
"""Dependency-free checks for the deployable static site."""

from __future__ import annotations

from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
INDEX = DIST / "index.html"


class SiteParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.internal_links: list[str] = []
        self.local_assets: list[str] = []
        self.form_actions: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if element_id := values.get("id"):
            self.ids.append(element_id)

        if tag == "a" and (href := values.get("href")) and href.startswith("#"):
            self.internal_links.append(href[1:])

        if tag in {"img", "script"}:
            attribute = "src"
        elif tag == "link":
            attribute = "href"
        else:
            attribute = ""
        if attribute and (reference := values.get(attribute)):
            parsed = urlparse(reference)
            if not parsed.scheme and not reference.startswith(("#", "data:")):
                self.local_assets.append(parsed.path)

        if tag == "form" and (action := values.get("action")):
            self.form_actions.append(action)


def main() -> None:
    if not INDEX.is_file() or INDEX.stat().st_size == 0:
        raise SystemExit("dist/index.html is missing or empty")

    html = INDEX.read_text(encoding="utf-8")
    parser = SiteParser()
    parser.feed(html)
    parser.close()

    duplicates = sorted(name for name, count in Counter(parser.ids).items() if count > 1)
    if duplicates:
        raise SystemExit(f"Duplicate HTML ids: {', '.join(duplicates)}")

    missing_anchors = sorted(set(parser.internal_links) - set(parser.ids))
    if missing_anchors:
        raise SystemExit(f"Internal links without targets: {', '.join(missing_anchors)}")

    missing_assets = sorted(
        reference for reference in set(parser.local_assets) if not (DIST / reference).is_file()
    )
    if missing_assets:
        raise SystemExit(f"Missing local assets: {', '.join(missing_assets)}")

    insecure_forms = [action for action in parser.form_actions if not action.startswith("https://")]
    if insecure_forms:
        raise SystemExit(f"Form actions must use HTTPS: {', '.join(insecure_forms)}")

    required_terms = {"BOA", "QAI", "VZN", "HOT", "DST", "STAC", "HTTPS"}
    missing_terms = sorted(term for term in required_terms if term not in html)
    if missing_terms:
        raise SystemExit(f"Required product/access terms are missing: {', '.join(missing_terms)}")

    forbidden_values = {"100.70.196.11", "nfs.privado"}
    exposed_values = sorted(value for value in forbidden_values if value in html)
    if exposed_values:
        raise SystemExit(f"Private infrastructure leaked into public HTML: {', '.join(exposed_values)}")

    print(
        "Site validation passed: "
        f"{len(parser.ids)} ids, {len(set(parser.internal_links))} internal links, "
        f"{len(set(parser.local_assets))} local assets."
    )


if __name__ == "__main__":
    main()
