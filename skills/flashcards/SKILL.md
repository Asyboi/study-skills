---
name: flashcards
description: Build an interactive flashcard deck page (HTML artifact) for studying, in a fixed, polished design. It has a sidebar of cards grouped by section with status dots, flip-and-grade cards (Missed it / Almost / Knew it) where missed cards come back later in the session, flag-for-review, a results screen, light/dark mode, and a built-in "Ask Claude" side chat that gives hints without spoiling the answer. Use this whenever the user wants flashcards or active-recall practice, such as "make flashcards for chapter 6", "turn my notes into flashcards", "I need to memorize these terms", "help me drill vocab/definitions/formulas", or "quiz me with cards", even if they don't say "HTML" or "artifact". Also use it to redo, extend or fix a deck made this way. For multiple-choice questions, use the mcq-quiz skill instead.
---

# Flashcards

This skill turns study material into a flashcard deck page. The design and behaviour are already built in `assets/template.html`. Your job is to write good cards as JSON, build the page with the script, and deliver it. Don't hand-write the HTML or restyle the page: the user designed this look deliberately, and every deck should look and work the same.

What the finished page does, so you can describe it accurately:
- A left sidebar lists the cards grouped by section. Each card has a status dot (green Knew it, gray Almost, red Missed it, empty ring for not studied yet), and each section shows how many cards are known. Below that is a "Flagged for review" list. The sidebar collapses to a slim rail.
- The middle shows one card at a time. The front has the question and "Show answer". The back repeats the question in small gray text, then shows the answer and an optional explanation. The student grades themselves: Missed it, Almost or Knew it. Missed cards come back 3 cards later and Almost cards 6 cards later, up to 3 repeats per card.
- The results screen counts each card's first grade in the session, so it reflects what the student actually knew. Automatic repeats don't change that grade, but moving to a card on purpose (the arrow keys or the sidebar) shows its current grade and lets the student change it. It shows "N of M known", a three-part bar, a bar per section, and buttons to review missed cards, review flagged cards, or start over.
- Keyboard: Space flips, 1/2/3 grade, F flags, left/right arrows go to the previous or next card. Clicking a card in the sidebar jumps to it, and the arrows carry on from there. Opening a card from the Flagged list keeps the arrows and grading to flagged cards, stopping at the last one, until a card is opened from a section.
- On the right is an "Ask Claude" chat that knows the current card, whether it is flipped, and every grade. While the answer is hidden it gives hints instead of the answer, unless the student asks for the answer outright. Students can attach images.
- Light and dark mode follow the viewer's setting, and a toggle switches them.
- Both panels start open on wide windows (sidebar at 900px and up, chat at 1200px and up). On narrower windows they start collapsed and open as overlays.
- Math in `$...$` renders with KaTeX. Progress is saved in the browser, so a reload picks up where the student left off.

## Workflow

### 1. Work out what to cover

Use the material the user gave you: pasted notes, uploaded files, a topic or chapter, or a source they point to. If they only named a topic, cover the standard content of that topic at the level they're studying.

- **Number of cards:** use what they asked for. Otherwise make about 15 to 30, or more for a large amount of material. Cover everything that's worth memorizing rather than stopping at a round number.
- **Sections:** group cards into sections by sub-topic, usually 2 to 6. Sections drive the sidebar and the results breakdown, so name them the way a syllabus would. A small deck on one narrow topic can have a single section.
- Ask a clarifying question only if you really can't tell what to cover. A reasonable deck now beats a round of questions.

### 2. Write the cards

A good card makes the student retrieve one idea from memory. Spend your effort here, because it's what makes the deck useful.

- **One idea per card.** If the answer is a list of five unrelated facts, split it into cards. Students grade themselves, and a card that is half right can't be graded honestly.
- **Specific fronts.** "What does oligomycin block, and what happens to ATP output?" works. "Oligomycin?" doesn't, because the student can't tell what answer is wanted. Phrase the front as a question or a clear prompt, such as "Define…" or "What is the formula for…".
- **Short backs.** The `back` is the answer the student checks themselves against: a sentence or a short phrase, not a paragraph. Put the reasoning, a mnemonic, or the common mix-up in `explanation`.
- **Test understanding as well as recall.** Mix definitions with "why" and "what happens if" cards, and with cards that compare two easily confused ideas.
- **Short topic labels.** Give every card a `topic` of 2 to 4 words, which becomes its label in the sidebar. Don't let the label give away the answer: "Final electron acceptor" is fine, but "Oxygen accepts electrons" spoils the card.

Formatting inside any text field (front, back, explanation):
- Write math in LaTeX: `$...$` inline and `$$...$$` for display. In JSON, backslashes must be doubled, so write `"$\\frac{1}{2}$"`.
- Write a literal dollar sign as `\\$` in JSON, so it isn't read as math.
- Use `**bold**`, `*italic*`, `` `code` `` and fenced code blocks (written with `\n` newlines). Keep code on the front short so it fits the card. Don't use HTML, because it's escaped and shows up as text.

### 3. Write the deck JSON

Save it to a working file such as `deck.json`. Format:

```json
{
  "title": "Cellular Respiration",
  "sections": [
    {
      "title": "Electron transport",
      "cards": [
        {
          "topic": "Oligomycin",
          "front": "What does oligomycin block, and what happens to ATP output?",
          "back": "It blocks ATP synthase, so ATP production by oxidative phosphorylation stops.",
          "explanation": "Optional: why, a memory hook, or the usual mix-up."
        }
      ]
    }
  ]
}
```

- `front` and `back` are required. `topic` and `explanation` are optional but strongly recommended.
- `title` is what the user calls the material, such as "BIOL 201 Exam 2 Terms".
- `assets/example-deck.json` is a complete example.

### 4. Build the page

```bash
python3 <skill-dir>/scripts/build_deck.py deck.json deck.html
```

The script checks the JSON (missing fronts or backs, duplicate fronts). It writes nothing if there is a problem, so fix what it reports and run it again. It also prints warnings, such as missing topics or a back that is too long to check at a glance. Fix those too unless there's a reason not to.

### 5. Deliver it

**If you have the claude-artifacts tools** (`publish_files` or `publish_version`, plus `declare_capabilities`), publish the deck so the Ask Claude chat works:

1. If you haven't this session, read the artifacts `guide` (topic `pages`) as that server requires. The page already meets its rules.
2. Publish `deck.html` as a new artifact. Use `publish_files` with `as: "index.html"` if you can write files, otherwise `publish_version` with the file's content. Pass the deck title as `title` and `icon: "cards"`.
3. Then call `declare_capabilities` on the new slug, with the version the publish returned and `capabilities: {"sample": {"images": true}}`. The order matters: publish first, then declare. Without the declaration the chat stays hidden and the page works as a plain deck.
4. Give the user the link in one or two sentences: what the deck covers, how many cards, and that the first chat message asks them to allow the deck to use Claude.

To change a deck you already published, edit the JSON, rebuild, and republish to the same slug with `base_version` set to the live version. The declaration carries over.

**If you don't have those tools**, deliver `deck.html` as the HTML artifact or file the environment supports. Everything works except the chat, which hides itself where the page can't reach Claude. Tell the user that, and that publishing from an environment with Claude artifacts enables the chat.

## Changing the design

The design lives entirely in `assets/template.html`: CSS variables for both themes at the top, then the markup, then the script. It shares its shell (sidebar, chat, theme and Markdown code) with the mcq-quiz skill's template, so if the user changes something they share, such as the chat or the palette, make the change in both. Then rebuild `assets/example-deck.json` and check it in a browser. Don't patch the look of a single generated deck by hand.
