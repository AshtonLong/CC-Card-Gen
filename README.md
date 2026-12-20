# CC Card Gen

**CC Card Gen** works with Claude Code and OpenAI Codex. Turn a folder of lecture slides or notes into a
ready-to-import [Anki](https://apps.ankiweb.net/) deck of **cloze or basic cards**, with an
**exam-focused mode** that predicts what your exam will actually test.

Point it at a folder of PDFs (or PPTX/DOCX) and it will:

1. extract every lecture and work out which pages are figures, tables or equations;
2. read your syllabus to find the exam format, the scope and the assessment materials;
3. split the lectures across **parallel subagents**, which read every slide
   (viewing figure pages as images) and write the cards;
4. validate the cards (card syntax, MathJax math formatting, duplicates, figure
   references, yield levels);
5. have a second set of subagents, which never see the lectures, check that every card
   can be answered on its own;
6. package everything into one `.apkg` with a subdeck per lecture and slide images on
   the back of the cards that need them.

```
/anki-deck "C:\Users\me\Desktop\BIOL2100" depth=exam
/anki-deck "C:\Users\me\Desktop\BIOL2100" type=basic depth=cram
```

## Card type setting

| type | What you get |
|---|---|
| `cloze` (default) | A sentence with the key term blanked out. One note can test several blanks, each as its own card. |
| `basic` | A question on the front and a short answer on the back. One note is one card. |

Type and depth are independent, so any type works with any depth. A deck has one type;
for both, build two decks. Basic decks get "Q&A" in their name, so the two can sit side
by side in Anki.

## Depth setting

| depth | What you get |
|---|---|
| `full` (default) | Every substantive fact. Each card is tagged `yield::high`, `yield::medium` or `yield::low`, so you can study high-yield cards first. |
| `exam` | Only what the exam is likely to test. The skill writes a blueprint of predicted exam questions and their full-mark answers, then makes cards covering those answers. It skips history, background statistics, anecdotes and other backdrop. |
| `cram` | High-yield cards only, for the night before the exam. |

Exam mode ranks its evidence for what will be tested, strongest first:

1. instructor statements and the syllabus
2. past exams, quizzes and assignments
3. worked examples and practice slides
4. summary slides
5. emphasis (how much time a topic gets)
6. what exams in the discipline normally ask

It also shapes cards to the exam format: "explain why" cards for short answer, fine
distinctions for multiple choice, formula and worked-example cards for problem sets. In
exam and cram mode, the predicted questions are also saved as a Markdown study sheet next
to the deck.

"History" is relative to the course. A historical case study in an economics course
gets cards on its economic lesson, not its timeline; in a history course the dates are
the content, and they stay.

## Cards that stand alone

Anki shows one card at a time, in random order, weeks after the lecture, so a card is
only useful if it can be answered from the card alone. A card like "The study found that
employment `[...]`" can't: which study? The skill checks for this three times.

1. **The writing rules.** Each card names the model, study or case it is about, defines
   its symbols, and leaves exactly one answer that fits. It never points at another
   card, a slide, the lecture or a figure the student can't see.
2. **The validator.** It rejects cards that refer to another card ("as discussed
   above"), a slide number, the lecture or the textbook, and any two cards that ask the
   same question but expect different answers. It warns about fronts that lean on a
   figure, cite an assignment by number, open with "this" or "it", say "the model"
   without naming it, or leave almost no context around the blank.
3. **A blind review.** `review_sheet.py` lays out every card as the student sees it,
   shuffled across lectures. Reviewer subagents that have not seen the lectures read
   them and flag any card that needs outside context or has more than one fitting
   answer. Flagged cards go back to the subagent that wrote them, which still has the
   lecture in context, to be rewritten.

## Requirements

- Claude Code or OpenAI Codex with subagents enabled for parallel writing and blind review
- Python 3.9+ with `pymupdf` and `genanki` (the skill installs these on first run, or
  use the install scripts below)
- Anki desktop, to import the `.apkg`
- Optional: `python-pptx` / `python-docx` for PowerPoint or Word lecture files

## Install

### Option A: Claude Code plugin

In Claude Code:

```
/plugin marketplace add AshtonLong/CC-Card-Gen
/plugin install cc-card-gen@cc-card-gen
```

Plugin skills are namespaced, so invoke it as `/cc-card-gen:anki-deck`. Claude will also
pick it up automatically when you ask for flashcards or an Anki deck from your lectures.

### Option B: install script (personal skill)

```bash
git clone https://github.com/AshtonLong/CC-Card-Gen.git
cd CC-Card-Gen
# macOS, Linux or Git Bash
./install.sh --provider anthropic
./install.sh --provider codex

# Windows PowerShell
powershell -ExecutionPolicy Bypass -File install.ps1 -Provider anthropic
powershell -ExecutionPolicy Bypass -File install.ps1 -Provider codex
```

Run the command for your provider or run both. Omitting the provider keeps the
Claude Code default. Use `--skip-deps` or `-SkipDeps` if dependencies are installed.

| Provider | Standalone folder | Default installation | Invocation |
|---|---|---|---|
| Claude Code | [anthropic](anthropic/skills/anki-deck) | `~/.claude/skills/anki-deck` | `/anki-deck` |
| Codex | [codex](codex/skills/anki-deck) | `~/.codex/skills/anki-deck` | `$anki-deck` |

Codex uses `CODEX_HOME` when set. Both versions require separate writers and
fresh reviewers. If delegation is unavailable, the workflow pauses. Actual
parallelism depends on the available slots. Card wording may differ by model.

### Option C: manual

Copy the entire `anki-deck` folder from the provider directory above into the
corresponding skills directory. Install dependencies in the Python environment
you will use for the skill.

```bash
python -m pip install pymupdf chevron frozendict cached-property
python -m pip install --no-deps genanki   # see Troubleshooting for why --no-deps
```

## Usage

Use `$anki-deck` in Codex and `/anki-deck` in Claude Code. Both take the same arguments.

```
/anki-deck <folder> [type=cloze|basic] [depth=full|exam|cram] [scope=...] [exam="Midterm 2"] [out=<path>]
```

Plain language works too:

- `make me an anki deck from ~/school/chem1040, exam mode`
- `basic cards for my final from ./lectures, cram mode`
- `/anki-deck ./lectures depth=cram scope=ch5-10`
- `flashcards for my midterm from the slides in D:\Psych\Lectures, only weeks 6-12`

If the syllabus doesn't make the exam's scope clear, the skill asks you once with concrete
options. The deck is written to the lecture folder unless you pass `out=`.

### What you get

- `<Course>_<depth>.apkg` with one subdeck per lecture. Double-click it to import, or use
  File → Import in Anki.
- **The cards**: cloze cards use the "Lecture Cloze (anki-deck skill)" note type and
  basic cards the "Lecture Basic (anki-deck skill)" note type, with these fields:
  - **Text** (cloze): the cloze sentence. Formulas and symbols are typeset with MathJax
    (`\( ... \)`), which Anki renders natively, and clozes can sit inside a formula.
  - **Front** and **Back** (basic): the question and its answer, with the same MathJax
    typesetting.
  - **Back Extra**: a short explanation or intuition
  - **Figure**: the slide image, when a graph or table is the thing to learn
  - **Source**: the file and page the card came from
- **Tags**: a chapter tag, a subtopic tag and `yield::<level>`. To study the most
  testable cards first, make a filtered deck with `tag:yield::high`.
- **Predicted questions (exam/cram)**: `<course>_predicted_questions.md` lists the
  predicted exam questions, with full-mark answer outlines.
- **Rebuilding**: note IDs are stable, so re-importing a rebuilt deck updates the
  existing notes and keeps your review history. Before rewriting the text of cards you
  have already imported, run `build_deck.py <manifest> --pin-guids` so the edited cards
  keep their IDs.

A full-depth deck for a 10-lecture course is often 600–800 notes (1,000+ cards). Anki
introduces 20 new cards a day by default, so raise that limit if your exam is soon.

### Cost

In Claude Code, each card-writing subagent typically uses 150–250k tokens. A 10-lecture course runs
6–8 subagents in parallel, about 1–1.5M tokens and 10–15 minutes in total. Exam mode
saves study time, not generation cost: it reads everything, then writes fewer cards.
The stand-alone review adds one small subagent per 300 or so cards. These only read
the cards, not the lectures, so they cost far less than the card writers.

## Keeping both versions in sync

To sync automatically on commit in a fresh clone, run
`git config --local core.hooksPath .githooks`. If you already use Git hooks, keep
them and call `.githooks/pre-commit` from your existing pre-commit hook instead.
Stage shared edits first. The hook refuses to mix in unstaged skill changes.

For manual updates, edit shared files in `anthropic/skills/anki-deck/` and run `python sync.py` from
the repository root. Commit both directories. The script copies the scripts,
briefs and workflow, translating only provider tool names and invocation syntax.
Codex UI metadata lives in `codex/skills/anki-deck/agents/openai.yaml`.
Run `python sync.py --check` to verify parity without writing. CI checks every
push and pull request. If a tool binding changes, update the mapping in `sync.py`.

## How it works

```
<provider>/skills/anki-deck/
├── SKILL.md                   # the orchestration workflow both providers follow
├── references/
│   ├── subagent_brief.md      # prompt template for each card-writing subagent
│   ├── review_brief.md        # prompt template for each stand-alone reviewer
│   ├── card_writing.md        # card JSON format, stand-alone rule, cloze and basic rules, MathJax math, figures
│   └── exam_focus.md          # yield rubric, evidence ladder, predicted-question blueprint
└── scripts/
    ├── extract_text.py        # PDF/PPTX/DOCX/TXT -> text with page markers + inventory
    ├── render_pages.py        # PDF pages -> PNG for viewing figures and equations
    ├── validate_cards.py      # checks card syntax, math, tags, yield, figures, duplicates, stand-alone wording
    ├── review_sheet.py        # cards -> shuffled front/answer sheets for the blind review
    └── build_deck.py          # manifest -> .apkg (genanki), with figure images
```

The main session acts as the orchestrator. It reads the syllabus, plans
batches of 1–2 lectures each, and spawns one subagent per batch. Each subagent reads
`card_writing.md` and `exam_focus.md`, writes its cards as JSON and validates them. The
orchestrator then cross-checks for duplicates, spot-checks quality, runs the blind
stand-alone review, sends flagged cards back to their writers, and builds the deck.

### Using the scripts on their own

```bash
S=anthropic/skills/anki-deck/scripts  # or codex/skills/anki-deck/scripts
python $S/extract_text.py ./lectures ./work/text
python $S/render_pages.py ./lectures/week3.pdf ./work/img --sparse
python $S/validate_cards.py ./work/cards --source-dir ./lectures --depth exam --type cloze
python $S/review_sheet.py ./work/cards --out ./work/review
python $S/build_deck.py ./work/manifest.json
```

The card JSON format is one array per lecture. A cloze card has `text`:

```json
[
  {
    "text": "If the omitted variable is positively correlated with both X and Y, the OLS slope is biased {{c1::upward}}.",
    "extra": "The coefficient picks up the omitted variable's effect on Y.",
    "tags": ["ch02_regression", "omitted_variable_bias"],
    "source": "week2.pdf p.31",
    "yield": "high",
    "figure": {"file": "week2.pdf", "page": 31}
  }
]
```

A basic card has `front` and `back` instead, and the same other fields:

```json
[
  {
    "front": "If an omitted variable is positively correlated with both X and Y, in which direction is the OLS slope on X biased?",
    "back": "Upward",
    "extra": "The coefficient picks up the omitted variable's effect on Y.",
    "tags": ["ch02_regression", "omitted_variable_bias"],
    "source": "week2.pdf p.31",
    "yield": "high"
  }
]
```

`build_deck.py` reads each card's type from its fields. The manifest is one JSON object:

```json
{
  "deck_name": "BIOL 2100 Cell Biology (Midterm 2 - exam focus)",
  "out": "./lectures/BIOL2100_Midterm2_exam.apkg",
  "source_dir": "./lectures",
  "include_yield": ["high", "medium"],
  "subdecks": [
    {"title": "01 Membranes", "cards": "./work/cards/ch01.json"},
    {"title": "02 Signalling", "cards": "./work/cards/ch02.json"}
  ]
}
```

## Troubleshooting

- **`pip install genanki` fails building `pyyaml`.** Install genanki with `--no-deps`
  plus `chevron frozendict cached-property`. genanki only needs yaml for string templates,
  which this project doesn't use, and `build_deck.py` stubs it out.
- **Claude can't open PDF pages with its Read tool.** That reader needs poppler. The
  skill uses `render_pages.py` (PyMuPDF) instead, so nothing else needs installing.
- **Scanned PDFs with no text layer.** Every page shows up as sparse, and the subagents
  read the rendered page images instead. This works, but it is slower and uses more tokens.
- **PowerPoint figures.** `.pptx` text and speaker notes are extracted, but slides can't
  be rendered as images. Export to PDF first if the figures matter.

## Privacy and copyright

Lecture materials are usually copyrighted by your instructor or institution. Use the
generated decks for your own study, and don't commit lecture files or decks to public
repositories. The `.gitignore` excludes `*.pdf`, `*.pptx`, `*.docx` and `*.apkg` for that
reason.

## License

[MIT](LICENSE)
