---
name: anki-deck
description: Turn a folder of lecture slides or notes (PDF, PPTX, DOCX) into a ready-to-import Anki deck (.apkg), using parallel subagents that read every slide, including figures. Has a type setting. type=cloze makes fill-in-the-blank cards and type=basic makes question-and-answer cards. Has a depth setting. depth=full covers everything, with each card tagged by how likely it is to be tested. depth=exam predicts what the exam will actually test and makes cards only on that, skipping history, background and trivia. depth=cram keeps only the highest-yield cards. Every card is checked so it can be answered on its own. Use this whenever the user wants Anki cards, flashcards, cloze cards, a study deck, spaced-repetition material, or exam or midterm prep built from course materials, lectures, slides or notes, even if they don't say "Anki" or "cloze".
---

# Anki deck from lecture materials

This skill turns a folder of course materials into an Anki deck of cloze or basic cards,
packaged as a `.apkg` file with one subdeck per lecture. Subagents read the lectures in
parallel and write cards as JSON. The bundled scripts extract the text, render slide
images, validate the cards and package them. A second set of subagents, which never see
the lectures, checks that every card can be answered on its own.

## Arguments

`$anki-deck <folder> [type=cloze|basic] [depth=full|exam|cram] [scope=...] [exam="Midterm 2"] [out=<path>]`

The arguments may also arrive as plain language, e.g. "basic cards, exam mode, just
chapters 5–10". If no folder is given, ask for one.

| type | What the cards look like |
|---|---|
| `cloze` (default) | A sentence with the key term blanked out: "The rent gradient is `[...]`". One note can test several blanks, each as its own card. |
| `basic` | A question on the front and a short answer on the back. One note is one card. |

Treat "cloze mode" and "fill in the blank" as `cloze`, and "basic mode", "Q&A",
"question and answer" and "front and back" as `basic`. If the user gives no type, use
`cloze` without asking. A deck has one type; if the user wants both, build two decks.

| depth | What the deck contains |
|---|---|
| `full` (default) | Every substantive fact. Each card is tagged `yield::high`, `yield::medium` or `yield::low`, so the student can study high-yield cards first with an Anki filter such as `tag:yield::high`. |
| `exam` | Only what the exam is likely to test (high and medium yield). It is built from a blueprint of predicted exam questions, and skips backdrop such as history, background statistics, anecdotes and rankings. |
| `cram` | High-yield cards only, for the last day or two before the exam. |

Treat "exam mode", "to the test", "focused" and "high-yield" as `exam`, and "everything"
or "comprehensive" as `full`. If the user gives no depth, use `full` without asking, and
mention that `exam` exists.

Type and depth are independent: any type works with any depth.

## Workflow

Let SKILL_DIR be the directory containing this file. WORK is a fresh folder in your
session scratchpad (or the system temp dir), for example `anki-<course>`. Use `python`,
or `python3` where that is the command available. On Windows, if the dedicated
environment exists, use `& "$HOME/.codex/venvs/anki-deck/Scripts/python.exe"` in
PowerShell for all examples below. Pass the same interpreter to writers and use UTF-8.

### 1. Install dependencies (only what is missing)

```
python -m pip install pymupdf chevron frozendict cached-property
python -m pip install --no-deps genanki
python -m pip install python-pptx python-docx     # only if the folder has .pptx/.docx
```

Install genanki with `--no-deps` because its `pyyaml` dependency often fails to build on
new Python versions. `build_deck.py` stubs out yaml, which genanki doesn't actually need here.

### 2. Extract and take inventory

```
python SKILL_DIR/scripts/extract_text.py "<folder>" WORK/text
```

This prints each file's page count, character count, sparse pages (probably figures or
equations) and a role hint (syllabus, assessment, assignment or lecture). The hints are
guesses, so confirm them by reading.

### 3. Pin down the exam (read the syllabus yourself)

Read the syllabus or course outline, and skim anything that looks like an assignment,
quiz, past exam or review sheet. Work out:

- **Which exam is next.** Compare today's date with the schedule. If there is no final,
  "my exam" means the next midterm.
- **Its format:** multiple choice, short answer, calculations or essay; which aids are
  allowed; and what it draws on (e.g. "assignments and lecture notes").
- **Its scope:** which lectures it covers.
- **Exam-signal documents:** assignments, quizzes, past or practice exams, review sheets.
  These are the strongest evidence of what gets tested, so every subagent gets their paths.

If the scope is still unclear after reading, ask the user one question with concrete
options (e.g. "Ch 5–10 / Ch 6–10 / all of Ch 1–10"). A deck on the wrong chapters wastes
study time, so don't guess scope silently. Leave the syllabus and admin files out of the
deck itself.

Write a 2–5 sentence EXAM CONTEXT summary. It goes into every subagent brief.

### 4. Plan the batches

Group the in-scope lectures into batches of about 30–50k extracted characters (1–2
lectures each). Split a lecture longer than about 60k characters by page range. Use 8
subagents at most. Give each lecture a key and a first tag, such as `ch03` and
`ch03_agglomeration`, plus a subdeck title such as `03 Agglomeration & Productivity`.

### 5. Spawn the card writers in parallel

Use the `spawn_agent` tool with `fork_turns="none"` to start one independent writer per batch.
Run writers in parallel, in waves if needed to fit the available slots. Wait for all
writers before validation. Both writing and blind review require subagents.
If delegation is blocked, pause and report the blocker. Never substitute self-review. Build each prompt from
`references/subagent_brief.md`, including the card type. Each agent reads
`references/card_writing.md` and `references/exam_focus.md`, and writes
`WORK/cards/<key>.json`. For exam and cram, each also writes `WORK/blueprints/<key>.md`.
Keep each agent's ID or name, because step 7 sends flagged cards back to it.

Subagents are worth it because each lecture needs a careful full read plus figure pages
viewed as images. Running them in parallel keeps the job fast and keeps hundreds of slide
images out of your own context.

### 6. Validate and check quality

```
python SKILL_DIR/scripts/validate_cards.py WORK/cards --source-dir "<folder>" --depth <depth> --type <type>
```

Fix errors yourself; they are usually one-line JSON edits, so don't respawn an agent for
them. For near-duplicate pairs across files, delete the weaker copy. An error saying two
cards ask the same question with different answers usually spans two lectures: add to
each front what tells them apart. Then read about 4 random cards per file and ask:

- Does each card test one meaningful fact?
- At exam or cram depth, would this card plausibly earn marks?
- Is every formula and symbol typeset in MathJax (`\( ... \)`), with no Unicode or ASCII
  pseudo-math such as `θ_A`, `√(NL/π)` or `β̂`? The validator catches most of these as
  errors, but also read the math in the sampled cards for TeX that won't render.

If a whole file misses the bar (wrong depth, padded with trivia), send that agent a
correction with `followup_task`, quoting the specific cards, rather than rewriting it yourself.

Finish this step, including every deletion, before step 7. The review identifies cards
by their position in the file, so the files must not shift once the sheets are written.

### 7. Stand-alone review (every card answerable on its own)

A card must be answerable from the card alone: no other card, no slide, no figure the
student can't see, and only one answer that fits. The card writers can't judge this well,
because they wrote each card with the lecture open, and the validator only catches the
obvious wording. So every card is read by a reviewer that has not seen the lecture.

```
python SKILL_DIR/scripts/review_sheet.py WORK/cards --out WORK/review
```

This writes `WORK/review/part1.txt`, `part2.txt` and so on: each card's front and answer
exactly as the student sees them, shuffled across lectures, about 300 to a part.

1. **Review.** Use the `spawn_agent` tool with `fork_turns="none"` to start a fresh reviewer per part with no inherited
   conversation. Run them in parallel, in waves if needed. Wait for every review
   before editing any cards. Build each prompt from `references/review_brief.md`. Give the
   reviewers nothing but the course name and their sheet: anything more about the
   lectures defeats the test. Each writes `WORK/review/part<k>.json`.
2. **Fix.** Read the findings. For each cards file with flagged cards, send its writer a
   `followup_task`. The writer still has the lecture in context, so it can add the missing
   context correctly:

   > A reviewer who has not seen the lecture read your cards one at a time, as the
   > student will. Read WORK/review/part*.json and take the entries whose `id` starts
   > with `<key>.json`. The number after `#` is the card's 0-based position in your file.
   > For each one, rewrite the card so it can be answered from its front alone, following
   > "Every card stands alone" in card_writing.md. Edit cards in place and don't reorder
   > the file; if a card can't be saved, delete it, working from the highest position
   > down. If you are sure a flag is wrong, leave the card and tell me why. Then run the
   > validator again and reply with what you changed.

   If only a handful of cards are flagged, or a writer can't be reached, fix them
   yourself: the card's `source` gives the page to read in `WORK/text`.
3. **Validate again** with the command from step 6, and fix any new errors.

One round is enough. Don't re-review the rewritten cards unless more than about a fifth
of the deck was flagged, which means the writers missed the rule; in that case run this
step once more.

### 8. Build

Write `WORK/manifest.json` and run `python SKILL_DIR/scripts/build_deck.py WORK/manifest.json`:

```json
{
  "deck_name": "BIOL 2100 Cell Biology (Midterm 2 - exam focus)",
  "out": "<folder>/BIOL2100_Midterm2_exam.apkg",
  "source_dir": "<folder>",
  "include_yield": ["high", "medium"],
  "subdecks": [{"title": "01 Intro to Cities", "cards": "WORK/cards/ch01.json"}]
}
```

- **Deck name.** Use the course name for `full`. Add "(<exam> - exam focus)" or "(<exam> -
  cram)" for the other depths. For `type=basic`, also add "Q&A", as in "BIOL 2100 Cell
  Biology (Q&A)" or "(Midterm 2 - exam focus, Q&A)", and end the file name with `_basic`.
  Distinct names let the student keep several decks side by side.
- **Output location.** Save the `.apkg` in the lecture folder unless the user said otherwise.
- **`include_yield`.** Set `["high","medium"]` for exam and `["high"]` for cram, as a backstop
  for stray low-yield cards. Omit it for full.
- **What the build does.** It reads each card's type from its fields, so the manifest
  needs no type setting. It renders figure slides into the cards and gives notes stable
  IDs, so re-importing a rebuilt deck updates the existing notes instead of duplicating
  them. It also re-opens the package and prints note and card counts.
- **Editing cards after the student has imported them.** Note IDs come from the card
  text (the front, for a basic card). If you are about to rewrite card text, for example
  to fix formatting, first run
  `python SKILL_DIR/scripts/build_deck.py WORK/manifest.json --pin-guids`. It stores each
  card's current ID in a `guid` field, so the edited deck updates the student's existing
  notes and keeps their review history. Without it the import creates duplicates.
- **Blueprints (exam/cram).** Also join the blueprints into
  `<folder>/<course>_predicted_questions.md`. The predicted questions and their full-mark
  answers are a useful study sheet in their own right.

### 9. Report

Tell the user:

- the `.apkg` path, and how to import it (double-click it, or File → Import)
- a table of subdecks with note counts, plus the total card count (in a cloze deck each
  deletion becomes its own card; in a basic deck each note is one card)
- the type and depth used, and what kinds of material the depth left out
- the stand-alone review: how many cards were flagged and rewritten, and any flags the
  writers rejected
- for exam or cram depth, the top 3–5 predicted questions and the path to the
  predicted-questions file
- slide errors or contradictions the agents found, and which version the cards follow
- topics the user might expect but that aren't in the materials, and so have no cards
- if there are more than about 300 cards: Anki's default limit is 20 new cards a day, so
  they should raise it or use Custom Study if the exam is soon
