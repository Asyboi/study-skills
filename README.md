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
python3 skills/mcq-quiz/scripts/build_quiz.py skills/mcq-quiz/assets/example-quiz.json /tmp/example.html
```

### flashcards

Turns notes, a chapter or a topic into a flashcard deck, published as a Claude artifact with:

- one card at a time: flip it, then grade yourself Missed it, Almost or Knew it
- missed cards coming back later in the session
- a sidebar of cards by section with status dots, and a "Flagged for review" list
- a results screen with a score per section and a "review missed cards" button
- an "Ask Claude" side chat that gives hints without spoiling the answer
- light and dark mode

It works like mcq-quiz: Claude writes cards as JSON and `scripts/build_deck.py` fills them into `assets/template.html`.

```bash
python3 skills/flashcards/scripts/build_deck.py skills/flashcards/assets/example-deck.json /tmp/deck.html
```

## Installing

This repo is a Claude Code plugin with its own marketplace. Install it once:

```bash
claude plugin marketplace add Asyboi/study-skills
claude plugin install study-skills@study-skills
```

Skills then show up as `study-skills:<skill>`, for example `study-skills:mcq-quiz`. To get new skills or changes later:

```bash
claude plugin marketplace update study-skills
claude plugin update study-skills@study-skills
```

### In Chat (claude.ai and the Claude apps)

Chat doesn't install Claude Code plugins, so each skill is uploaded on its own. Download its `.skill` file from [`dist/`](dist/) and add it where you manage skills in Claude's settings:

- [`dist/mcq-quiz.skill`](dist/mcq-quiz.skill)
- [`dist/flashcards.skill`](dist/flashcards.skill)

Uploaded skills don't update themselves, so download and upload a skill again after it changes.

## Adding a skill

1. Add a folder under `skills/` with a `SKILL.md` (and any `scripts/`, `assets/` or `references/`).
2. Bump `version` in `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`, so installed copies see an update.
3. Add it to the Skills list above.
4. Run `python3 scripts/package_skills.py` to rebuild the `.skill` files in `dist/` for Chat, and commit them with the change.
