---
name: mcq-quiz
description: Build an interactive multiple-choice quiz page (HTML artifact) for studying, in a fixed, polished design with a question sidebar grouped by section, flag-for-review, instant feedback with explanations, light/dark mode, and a built-in "Ask Claude" side chat. Use this whenever the user wants multiple-choice questions to practice with, such as "make me a quiz on chapter 4", "quiz me on these notes", "give me practice MCQs for my exam", "turn this lecture into multiple choice questions", or "test me on X as an artifact", even if they don't say "HTML" or "artifact". Also use it when they want to redo, extend or fix a quiz made this way. For flashcards or memorizing terms, use the flashcards skill instead.
---

# Multiple-choice quiz

This skill turns study material into a multiple-choice practice quiz page. The page's design and behaviour are already built in `assets/template.html`. Your job is to write good questions as JSON, build the page with the script, and deliver it. Don't hand-write the HTML or restyle the page: the user designed this look deliberately, and every quiz should look and work the same.

What the finished page does, so you can describe it accurately:
- A left sidebar lists the questions grouped by section, with a right/wrong mark per question, a score per section, and a "Flagged for review" list. It collapses to a slim rail.
- The quiz is in the middle. The student picks an answer, presses Check, and sees the correct answer, their wrong pick, and the explanation. They can skip, flag questions, and see a results screen with a score per section and a "retry missed questions" button. Keyboard: A to H or 1 to 8 to pick, Enter to check or continue.
- On the right is an "Ask Claude" chat that knows which question the student is on, what they picked, the correct answer and the explanation. Students can attach images, such as a photo of their working. It collapses to a floating button.
- Light and dark mode follow the viewer's setting, and a toggle switches them.
- Both panels start open on wide windows (sidebar at 900px and up, chat at 1200px and up). On narrower windows they start collapsed and open as overlays.
- Math in `$...$` renders with KaTeX. Progress is saved in the browser, so a reload picks up where the student left off.

## Workflow

### 1. Work out what to quiz

Use the material the user gave you: pasted notes, uploaded files, a topic or chapter, or a source they point to. If they only named a topic, quiz on the standard content of that topic at the level they're studying.

- **Number of questions:** use what they asked for. Otherwise aim for about 10 to 15, or more if the material is large.
- **Sections:** group questions into sections by sub-topic, usually 2 to 5. Sections drive the sidebar and the results breakdown, so name them the way a syllabus would, like "Determinants" or "Cell respiration". A short quiz on one narrow topic can have a single section.
- Ask a clarifying question only if you really can't tell what to cover. A reasonable quiz now beats a round of questions.

### 2. Write the questions

Good practice questions test understanding rather than recall of exact wording. Spend your effort here, because it's what makes the quiz useful.

- **Tempting wrong answers.** Base each distractor on a real misconception or a likely slip: a sign error, a swapped definition, a true statement that doesn't answer this question, a step people commonly skip. Avoid distractors that are obviously silly.
- **One answer that is clearly correct.** An expert should agree with your key without hedging. Re-check calculations before you commit.
- **Fair choices.** Keep choices similar in length and grammar, so the longest or most specific one isn't a giveaway. Avoid "all of the above" and "none of the above".
- **Balanced answer positions.** Spread correct answers across A to D instead of clustering them on B. The build script warns if one letter dominates.
- **Mix of difficulty.** Include straightforward checks, application problems and a few that need two steps of reasoning. Use the optional `context` field for a scenario, passage, data or code the question refers to.
- **Multiple answers.** Use these sparingly. Say how many in the prompt, as in "Which **two** statements…". The page shows "Choose 2 answers:" and square letter boxes.
- **Teaching explanations.** Explain why the right answer is right and, briefly, why the most tempting wrong answer is wrong. The explanation appears after Check, so write it to teach, in two to four sentences.
- **Short topic labels.** Give every question a `topic` of 2 to 4 words. It's the label in the sidebar and on the results screen.

Formatting inside any text field (context, prompt, choices, explanation):
- Write math in LaTeX: `$...$` inline and `$$...$$` for display. In JSON, backslashes must be doubled, so write `"$\\frac{1}{2}$"`.
- Write a literal dollar sign as `\\$` in JSON, so it isn't read as math.
- Use `**bold**`, `*italic*`, `` `code` `` and fenced code blocks (written with `\n` newlines). Code that every choice refers to belongs in `context`. A choice can be a code block too, for "which version is correct?" questions, but keep those to a few lines each. Don't use HTML, because it's escaped and shows up as text.

### 3. Write the quiz JSON

Save it to a working file such as `quiz.json`. Format:

```json
{
  "title": "Linear Algebra Review",
  "sections": [
    {
      "title": "Determinants",
      "questions": [
        {
          "topic": "Singular matrices",
          "context": "Optional scenario or passage shown above the question.",
          "prompt": "Which of the following must be true about $A$?",
          "choices": ["First option", "Second option", "Third option", "Fourth option"],
          "answer": 1,
          "explanation": "Why B is right, and why the tempting wrong answer isn't."
        }
      ]
    }
  ]
}
```

- `answer` is the 0-based index of the correct choice (or a letter like `"B"`). For multiple correct answers, use a list such as `[0, 2]`.
- Each question has 2 to 8 choices. Four is the norm.
- `title` is what the user calls the material, such as "BIOL 201 Midterm 2 Review".
- `assets/example-quiz.json` is a complete example covering math, context, and a multiple-answer question.

### 4. Build the page

```bash
python3 <skill-dir>/scripts/build_quiz.py quiz.json quiz.html
```

The script checks the JSON (missing fields, answers out of range, duplicate choices, missing explanations). It writes nothing if there is a problem, so fix what it reports and run it again. It also prints warnings, such as answers clustering on one letter. Fix those too unless there's a reason not to.

### 5. Deliver it

**If you have the claude-artifacts tools** (`publish_files` or `publish_version`, plus `declare_capabilities`), publish the quiz so the Ask Claude chat works:

1. If you haven't this session, read the artifacts `guide` (topic `pages`) as that server requires. The page already meets its rules.
2. Publish `quiz.html` as a new artifact. Use `publish_files` with `as: "index.html"` if you can write files, otherwise `publish_version` with the file's content. Pass the quiz title as `title` and `icon: "quiz"`.
3. Then call `declare_capabilities` on the new slug, with the version the publish returned and `capabilities: {"sample": {"images": true}}`. The order matters: publish first, then declare. Without the declaration the chat stays hidden and the page works as a plain quiz.
4. Give the user the link in one or two sentences: what the quiz covers, how many questions, and that the first chat message asks them to allow the quiz to use Claude.

To change a quiz you already published, edit the JSON, rebuild, and republish to the same slug with `base_version` set to the live version. The declaration carries over.

**If you don't have those tools**, deliver `quiz.html` as the HTML artifact or file the environment supports. Everything works except the chat, which hides itself where the page can't reach Claude. Tell the user that, and that publishing from an environment with Claude artifacts enables the chat.

## Changing the design

The design lives entirely in `assets/template.html`: CSS variables for both themes at the top, then the markup, then the script. If the user asks to change how quizzes look or behave, edit the template so every future quiz gets the change. Then rebuild `assets/example-quiz.json` and check it in a browser. Don't patch the look of a single generated quiz by hand.
