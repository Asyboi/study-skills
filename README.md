# study-skills

Claude skills for reviewing and learning material.

## Skills

### mcq-quiz

Turns notes, a chapter or a topic into an interactive multiple-choice practice quiz. Each quiz is published as a Claude artifact with:

- a sidebar of questions grouped by section, with a "Flagged for review" list
- instant feedback: the correct answer, your pick, and an explanation
- a results screen with a score per section and a retry option
- an "Ask Claude" side chat that knows which question you're on, and can take images
- light and dark mode

Claude writes the questions as JSON and `scripts/build_quiz.py` fills them into `assets/template.html`, so every quiz looks the same. To try it locally:

```bash
python3 mcq-quiz/scripts/build_quiz.py mcq-quiz/assets/example-quiz.json /tmp/example.html
```

## Installing

Copy a skill folder (such as `mcq-quiz/`) into `~/.claude/skills/`, or upload the packaged `.skill` file where you manage skills in Claude.
