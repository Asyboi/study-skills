#!/usr/bin/env python3
"""Build a multiple-choice quiz page from a quiz JSON file.

Usage:
    python build_quiz.py quiz.json [output.html]

The quiz JSON is validated first. Any problem is printed and the script exits
with status 1 without writing anything, so a broken quiz never gets published.
The output defaults to the input path with an .html extension.
"""
import html
import json
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "template.html"
LETTERS = "ABCDEFGH"


def to_index(value, n_choices):
    if isinstance(value, str) and len(value.strip()) == 1 and value.strip().upper() in LETTERS:
        value = LETTERS.index(value.strip().upper())
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"answer {value!r} is not a choice index (0-based) or letter")
    if not 0 <= value < n_choices:
        raise ValueError(f"answer {value!r} is out of range for {n_choices} choices")
    return value


def validate(quiz):
    errors = []
    if not isinstance(quiz, dict):
        return ["the top level must be an object with a title and sections"]
    if not str(quiz.get("title", "")).strip():
        errors.append("missing a non-empty 'title'")
    sections = quiz.get("sections")
    if sections is None and "questions" in quiz:
        sections = [{"title": quiz.get("title", "Questions"), "questions": quiz["questions"]}]
        quiz["sections"] = sections
        quiz.pop("questions")
    if not isinstance(sections, list) or not sections:
        errors.append("'sections' must be a non-empty list")
        return errors
    total = 0
    for si, sec in enumerate(sections, 1):
        where = f"section {si}"
        if not isinstance(sec, dict) or not str(sec.get("title", "")).strip():
            errors.append(f"{where}: needs a non-empty 'title'")
            continue
        qs = sec.get("questions")
        if not isinstance(qs, list) or not qs:
            errors.append(f"{where} ({sec['title']}): 'questions' must be a non-empty list")
            continue
        for qi, q in enumerate(qs, 1):
            total += 1
            w = f"{where} ({sec['title']}), question {qi}"
            if not isinstance(q, dict):
                errors.append(f"{w}: must be an object")
                continue
            if not str(q.get("prompt", "")).strip():
                errors.append(f"{w}: missing 'prompt'")
            choices = q.get("choices")
            if not isinstance(choices, list) or not 2 <= len(choices) <= 8:
                errors.append(f"{w}: 'choices' must be a list of 2 to 8 options")
                continue
            if any(not str(c).strip() for c in choices):
                errors.append(f"{w}: every choice needs text")
            if len({str(c).strip().lower() for c in choices}) != len(choices):
                errors.append(f"{w}: two choices have the same text")
            raw = q.get("answer")
            raw_list = raw if isinstance(raw, list) else [raw]
            try:
                idx = sorted({to_index(v, len(choices)) for v in raw_list})
                if not idx:
                    raise ValueError("no answer given")
                q["answer"] = idx if isinstance(raw, list) and len(idx) > 1 else idx[0]
            except ValueError as e:
                errors.append(f"{w}: {e}")
            if not str(q.get("explanation", "")).strip():
                errors.append(f"{w}: missing 'explanation' (shown after the student checks)")
    if total == 0:
        errors.append("the quiz has no questions")
    return errors


def warnings(quiz):
    """Problems worth fixing that don't stop the build."""
    out = []
    singles = [q["answer"] for s in quiz["sections"] for q in s["questions"] if isinstance(q["answer"], int)]
    if len(singles) >= 6:
        counts = {i: singles.count(i) for i in set(singles)}
        top, n = max(counts.items(), key=lambda kv: kv[1])
        if n / len(singles) > 0.4:
            out.append(f"{n} of {len(singles)} single-answer questions have answer {LETTERS[top]}; spread correct answers across positions")
    for s in quiz["sections"]:
        for i, q in enumerate(s["questions"], 1):
            if not str(q.get("topic", "")).strip():
                out.append(f"{s['title']}, question {i}: no 'topic' (the sidebar will show the prompt instead)")
    return out


def build(quiz):
    template = TEMPLATE.read_text(encoding="utf-8")
    title = str(quiz["title"]).strip()
    n = sum(len(s["questions"]) for s in quiz["sections"])
    section_names = ", ".join(str(s["title"]) for s in quiz["sections"][:4])
    search = (
        f"A {n}-question multiple-choice practice quiz: {title}. "
        f"Covers {section_names}. "
        "Pick an answer, check it to see the correct one with an explanation, flag questions for review, "
        "and ask Claude about any question in the side chat. Light and dark modes."
    )[:590]
    data = json.dumps(quiz, ensure_ascii=False, indent=1)
    # Keep the JSON inert inside <script>: no "</script>" or "<!--" can form.
    data = data.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    out = template.replace("__QUIZ_TITLE__", html.escape(title))
    out = out.replace("__QUIZ_SEARCH__", html.escape(search))
    out = out.replace("__QUIZ_DATA__", data)
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip())
        return 2
    src = Path(argv[1])
    dst = Path(argv[2]) if len(argv) > 2 else src.with_suffix(".html")
    try:
        quiz = json.loads(src.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"{src} is not valid JSON: {e}")
        return 1
    errors = validate(quiz)
    if errors:
        print(f"Found {len(errors)} problem(s) in {src}; nothing was written:")
        for e in errors:
            print(f"  - {e}")
        return 1
    for w in warnings(quiz):
        print(f"Warning: {w}")
    dst.write_text(build(quiz), encoding="utf-8")
    n = sum(len(s["questions"]) for s in quiz["sections"])
    print(f"Wrote {dst} ({n} questions in {len(quiz['sections'])} sections)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
