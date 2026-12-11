#!/usr/bin/env python3
"""Build a flashcard deck page from a deck JSON file.

Usage:
    python build_deck.py deck.json [output.html]

The deck JSON is validated first. Any problem is printed and the script exits
with status 1 without writing anything, so a broken deck never gets published.
The output defaults to the input path with an .html extension.
"""
import html
import json
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "template.html"


def text(v):
    return str(v).strip() if isinstance(v, (str, int, float)) and not isinstance(v, bool) else ""


def validate(deck):
    errors = []
    if not isinstance(deck, dict):
        return ["the top level must be an object with a title and sections"]
    if not text(deck.get("title")):
        errors.append("missing a non-empty 'title'")
    sections = deck.get("sections")
    if sections is None and "cards" in deck:
        sections = [{"title": deck.get("title", "Cards"), "cards": deck["cards"]}]
        deck["sections"] = sections
        deck.pop("cards")
    if not isinstance(sections, list) or not sections:
        errors.append("'sections' must be a non-empty list")
        return errors
    fronts = {}
    total = 0
    for si, sec in enumerate(sections, 1):
        where = f"section {si}"
        if not isinstance(sec, dict) or not text(sec.get("title")):
            errors.append(f"{where}: needs a non-empty 'title'")
            continue
        cards = sec.get("cards")
        if not isinstance(cards, list) or not cards:
            errors.append(f"{where} ({sec['title']}): 'cards' must be a non-empty list")
            continue
        for ci, c in enumerate(cards, 1):
            total += 1
            w = f"{where} ({sec['title']}), card {ci}"
            if not isinstance(c, dict):
                errors.append(f"{w}: must be an object")
                continue
            if not text(c.get("front")):
                errors.append(f"{w}: missing 'front' (the question side)")
            if not text(c.get("back")):
                errors.append(f"{w}: missing 'back' (the answer side)")
            key = text(c.get("front")).lower()
            if key:
                if key in fronts:
                    errors.append(f"{w}: same front as {fronts[key]}")
                fronts[key] = w
    if total == 0:
        errors.append("the deck has no cards")
    return errors


def warnings(deck):
    """Problems worth fixing that don't stop the build."""
    out = []
    for s in deck["sections"]:
        for i, c in enumerate(s["cards"], 1):
            w = f"{s['title']}, card {i}"
            if not text(c.get("topic")):
                out.append(f"{w}: no 'topic' (the sidebar will show the front instead)")
            if len(text(c.get("front"))) > 220:
                out.append(f"{w}: the front is long ({len(text(c.get('front')))} characters); a card should ask one thing")
            if len(text(c.get("back"))) > 240:
                out.append(f"{w}: the back is long; put the short answer in 'back' and the rest in 'explanation'")
    return out


def build(deck):
    template = TEMPLATE.read_text(encoding="utf-8")
    title = text(deck["title"])
    n = sum(len(s["cards"]) for s in deck["sections"])
    section_names = ", ".join(text(s["title"]) for s in deck["sections"][:4])
    search = (
        f"A {n}-card flashcard deck for studying: {title}. "
        f"Covers {section_names}. "
        "Flip each card, grade how well you knew it, and missed cards come back later in the session. "
        "Flag cards for review and ask Claude about any card in the side chat. Light and dark modes."
    )[:590]
    data = json.dumps(deck, ensure_ascii=False, indent=1)
    # Keep the JSON inert inside <script>: no "</script>" or "<!--" can form.
    data = data.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    out = template.replace("__DECK_TITLE__", html.escape(title))
    out = out.replace("__DECK_SEARCH__", html.escape(search))
    out = out.replace("__DECK_DATA__", data)
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip())
        return 2
    src = Path(argv[1])
    dst = Path(argv[2]) if len(argv) > 2 else src.with_suffix(".html")
    try:
        deck = json.loads(src.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"{src} is not valid JSON: {e}")
        return 1
    errors = validate(deck)
    if errors:
        print(f"Found {len(errors)} problem(s) in {src}; nothing was written:")
        for e in errors:
            print(f"  - {e}")
        return 1
    for w in warnings(deck):
        print(f"Warning: {w}")
    dst.write_text(build(deck), encoding="utf-8")
    n = sum(len(s["cards"]) for s in deck["sections"])
    print(f"Wrote {dst} ({n} cards in {len(deck['sections'])} sections)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
