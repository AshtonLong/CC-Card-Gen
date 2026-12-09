# Writing the cards

Your brief names a CARD TYPE, `cloze` or `basic`. Every card in your file is of that
type. Read the section for your type and skip the other one; everything else here applies
to both.

## Output file

Write a JSON array (UTF-8) to the path in your brief. A cloze card:

```json
{
  "text": "Omitted variable bias: if the omitted variable is positively correlated with both X and Y, the OLS slope is biased {{c1::upward}}.",
  "extra": "The coefficient picks up the omitted variable's effect on Y because it moves with X.",
  "tags": ["ch02_empirical_methods", "omitted_variable_bias"],
  "source": "ch_2.pdf p.31",
  "yield": "high",
  "figure": {"file": "ch_2.pdf", "page": 31}
}
```

A basic card has `front` and `back` in place of `text`:

```json
{
  "front": "If an omitted variable is positively correlated with both X and Y, in which direction is the OLS slope on X biased?",
  "back": "Upward",
  "extra": "The coefficient picks up the omitted variable's effect on Y because it moves with X.",
  "tags": ["ch02_empirical_methods", "omitted_variable_bias"],
  "source": "ch_2.pdf p.31",
  "yield": "high"
}
```

- `text` (cloze cards, required): the cloze sentence.
- `front` and `back` (basic cards, both required): the question and its answer.
- `extra` (optional): 1–2 sentences of explanation or intuition, shown on the back. Use it
  for the "why", and for supporting details that don't deserve their own card.
- `tags` (required): the first tag is exactly the chapter tag from your brief; the second
  tag is a snake_case subtopic. Don't use spaces.
- `source` (required): the slide page(s) the fact comes from. It is shown on the back.
- `yield` (required): high, medium or low. Rate it using `exam_focus.md`.
- `guid` (only on existing cards): links the card to a note already in the student's
  Anki, so re-importing updates that note. If you are editing a card that has one, keep
  it unchanged. Never add one yourself.
- `figure` (optional): include it when a diagram, graph or table on that slide is the
  thing to learn. The slide image is shown on the back. Use it sparingly, for at most
  about 1 card in 10. `file` is the exact source file name (PDF only).

## Rules for every card

1. **Plain text plus MathJax.** Don't use HTML tags. Literal `<`, `>` and `&` are fine,
   because they are escaped at build time. Use `\n` for a line break if you really need
   one, but never inside math. All math is MathJax: see "Math: always MathJax" below.
2. **One fact per card.** Test one meaningful term, number, direction or mechanism.
   Split a long idea into several cards instead of writing a wall of text.
3. **Keep cards short**, ideally 35 words or fewer on the front.
4. **Every card stands alone.** The student must be able to answer it from the card and
   nothing else. This is the rule cards break most often, so it has its own section below.
5. **Math is always typeset with MathJax**, in every field. Fake math in Unicode or ASCII
   is an error.
6. **Facts come from the materials**, stated the way the lecture states them. Don't invent
   numbers, dates or findings. Intuition you add in `extra` must agree with the slides.
   If you derive a result the slides only imply, such as a comparative static, say so in
   `extra`.
7. **Slides that contradict themselves.** When a caption disagrees with its own table, or a
   formula has an obvious typo, follow the table or the corrected formula (instructor
   annotations count as evidence). Say so in `extra`, and mention it in your final report.

## Every card stands alone

Anki shows one card at a time, in random order, weeks after the lecture. The student has
no slides, no notes and no other card in view. They know the course material; what they
can't see is the slide you are looking at while you write. So the front of each card has
to carry everything needed to know exactly what is being asked, and exactly one answer
has to fit. You have the lecture open, which makes a card with missing context look fine
to you. Check each card on purpose.

**The front is all the student gets.** `extra`, `source` and the figure appear only after
they answer, so context placed there doesn't count.

**Don't point at anything outside the card:**

- another card: "as above", "the previous card", "the other reason", "the second
  assumption" when the first isn't on this card
- the materials: "in the lecture", "on slide 12", "from the textbook", "as we saw", "the
  example from class"
- a figure: "in the graph", "the curve shown", "point A". The slide image is on the back.
  If the card is about a graph, describe the setup in words on the front.
- an assignment by number: "the answer to Assignment 2 Q3". Put the whole question on
  the card.

**Name the thing the card is about.** Write "in the monocentric city model", not "in the
model"; "Card and Krueger's (1994) minimum-wage study", not "the study"; "New York's 1975
fiscal crisis", not "the crisis". Never open with "this", "it" or "they".

**Say what the symbols mean** unless they are standard for the subject. A bare formula is
not a card: `\(G^E = [...]\)` means nothing until the card says what \(G^E\) is and which
model it belongs to. Spell out an abbreviation the first time, unless the abbreviation
is the thing being tested.

**Make sure exactly one answer fits.** Read the front and ask what else a well-prepared
student could correctly say.

- If the blank could be any of several true things, add the context that leaves only one.
  `{{c1::Sharing}} is an agglomeration mechanism` has three right answers.
- Say what kind of answer is wanted when it isn't obvious: a number, a name, a sign, a
  direction. In a cloze card, use a hint (`{{c1::positive::sign}}`).
- For a list, give the count and show the other items: "the three channels are sharing,
  [...] and learning".
- State the conditions the answer depends on: which case, which assumption, short or long
  run, which group.
- No two cards may ask the same thing and expect different answers.

**The cover test.** Before you keep a card, read only its front as if you had never seen
the slide. Can you tell which model, study or case it is about? Could two students who
both know the material give different correct answers? If so, rewrite it.

Bad and good:

- Bad, nothing pins the answer down: `{{c1::Toronto}} is a large city.`
- Bad, which model, and discussed where: `As discussed above, the model predicts rents {{c1::fall}} with distance.`
- Good: `In the monocentric city model, land rent {{c1::falls}} with distance from the CBD, because households farther out pay more in {{c2::commuting costs}}.`
- Bad, which study: `The study found that the minimum wage increase {{c1::did not reduce}} employment.`
- Good: `Card and Krueger (1994) compared fast-food restaurants in New Jersey and Pennsylvania and found that New Jersey's minimum wage increase {{c1::did not reduce}} employment.`
- Bad, needs the figure: `In the graph, the curve shifts {{c1::right}}.`
- Good: `For a normal good, a rise in consumer income shifts the demand curve to the {{c1::right}}.`
- Bad (basic), it could be anything: front `What does it depend on?`
- Good (basic): front `In the Solow model, which two parameters determine the steady-state capital stock per worker when there is no technological progress?`

The validator catches the obvious cases, and a reviewer who has not seen the lecture
reads every card afterwards. Cards they flag come back to you to fix.

## Cloze cards

1. **One atomic fact per deletion.** Cloze the meaningful term, number, direction or
   mechanism, never filler words. Use 1–3 deletions per card.
2. **Choose cloze numbers on purpose.** Use c1, c2 and c3 for facts that should be tested on
   separate cards. Reuse a number only when the items must be recalled together, such as
   a short two-item list.
3. **Check each deletion separately.** Each cloze number becomes its own card, with that
   deletion blanked and the others shown. Every one of them has to pass the cover test.
   If several answers could fit a blank, add a hint: `{{c1::positive::sign}}`.

Good and bad examples:

- Bad, clozes filler: `The {{c1::model}} shows that rents fall with distance.`
- Bad, a list of six things clozed as one deletion. Split it, or cloze the 2–3 that matter.
- Good, a mechanism: `Agglomeration raises productivity through {{c1::sharing}}, {{c2::matching}} and {{c3::learning}} (Duranton–Puga).`
- Good, practice: `Practice: \(\hat{\beta} = -0.2\) with SE 0.05 gives a 95% CI of about {{c1::\((-0.3,\ -0.1)\)}}, so the effect is {{c2::statistically significant::significant or not?}}.`

(Examples show the card text as Anki receives it. In the JSON file every backslash is
doubled; see "JSON escaping" below.)

## Basic cards

A basic card is a question on the front and its answer on the back.

1. **Ask a specific question.** "What happens to the rent gradient when commuting costs
   rise?" has an answer. "Explain the monocentric city model" does not. A prompt that is
   not a question is fine when it is just as exact: "Define omitted variable bias."
2. **One question, one short answer.** Keep the back to a phrase or a sentence, 25 words
   at most. The student has to be able to tell at a glance whether they were right. If
   the answer needs three sentences, it is three cards.
3. **Split lists.** Ask for a list in one card only when it is short (2–4 items) and
   belongs together, and give the count: "What are the three channels...". Otherwise ask
   about each item with its own question.
4. **The back answers the question and stops.** Put the explanation in `extra`.
5. **Don't give the answer away** in the wording of the question, and don't write
   yes-or-no questions when you can ask for the fact itself.
6. **No cloze markup.** `{{c1::...}}` in a basic card is an error.

Good and bad examples:

- Bad, too broad: front `Tell me about agglomeration.`
- Bad, the answer is a paragraph: front `What are the causes and effects of the 1975 New York fiscal crisis?`
- Good: front `According to Duranton and Puga, what are the three channels through which agglomeration raises productivity?` back `Sharing, matching and learning`
- Good, a formula: front `In a circular city of \(N\) households, each on a lot of size \(L\), what is the city radius \(\bar{d}\)?` back `\(\bar{d} = \sqrt{NL/\pi}\)`
- Good, practice: front `Practice: \(\hat{\beta} = -0.2\) with SE 0.05. What is the approximate 95% confidence interval, and is the effect statistically significant?` back `About \((-0.3,\ -0.1)\); yes, because the interval excludes 0.`

## Math: always MathJax

Anki typesets LaTeX through MathJax. **Every piece of math goes inside MathJax
delimiters**: formulas, equations, fractions, roots, logs, derivatives, sums, and any
variable that has a subscript, superscript, accent or Greek letter, even when it appears
alone in a sentence. Never fake math with Unicode or ASCII, such as `θ_A`, `G₁^L`,
`√(NL/π)`, `β̂`, `t̄`, `x²`, `r′(d)`, `ε_ijt` or `ln Q̃ = ...`. It renders as an
unreadable jumble, and the validator rejects it.

- **Delimiters.** Inline math: `\( ... \)`. Display math (a key formula on its own line):
  `\[ ... \]`. Never use `$...$`: Anki doesn't render it, and its cloze logic only works
  with `\(` and `\[`.
- **What stays plain text.** Ordinary numbers, percentages and money in prose: `12%`,
  `$22,000`, `about 0.17 fewer homes per acre`. Single plain letters used as names can
  stay plain (`X causes Y`), but anything with structure is math: `\(\beta_1\)`,
  `\(\theta_A\)`, `\(G^E\)`.
- **Use TeX commands, never Unicode symbols, inside math.**

  | Want | Write |
  |---|---|
  | Greek letters | `\alpha \beta \gamma \delta \Delta \varepsilon \theta \lambda \pi \sigma \tau \omega` |
  | accents | `\hat{\beta}`, `\bar{t}`, `\underline{t}`, `\tilde{Q}`, `\bar{d}` |
  | subscripts / superscripts | `x_i`, `\varepsilon_{ijt}` (braces for more than one character), `G^{E}`, `G_1^{L}`, `x^2` |
  | prime | `r'(d)` |
  | fraction, root | `\frac{2m\alpha}{c}`, `\sqrt{NL/\pi}` |
  | operators | `\le \ge \ne \approx \times \cdot \pm \to \Rightarrow \infty \partial \sum_{i=1}^{N} \ln \log \exp \max \min` |
  | words inside math | `\text{MRS}_1 + \text{MRS}_2 = \text{MC}`, `\text{Post} \times \text{Treat}` |
  | minus | plain `-` (not `−`) |

- **Escape TeX special characters inside math:** `\%`, `\$`, `\#`, `\&`. An unescaped `%`
  starts a TeX comment and swallows the rest of the formula.
- **No line breaks inside math**, and every `{` must have its matching `}`.
- **Prefer short inline formulas.** If a derivation has several steps, give each step its
  own card, or put the steps in `extra` as a short chain: `\(a = b \Rightarrow c = d\)`.

### Clozes and math (cloze cards only)

- Cloze a whole expression: `{{c1::\(G^E = \frac{2m\alpha}{c}\)}}`.
- Or cloze part of a formula with the cloze **entirely inside** the math:
  `\(G^E = {{c1::\frac{2m\alpha}{c} }}\)`. A cloze must never straddle `\(` or `\)`.
- **`{{` and `}}` appear only as cloze markup.** Wherever two TeX braces would touch,
  add a space: `\bar{Y}_{\text{post} }`, `\frac{a}{\sqrt{b} }`, `{{c1::\frac{a}{b} }}`
  and `x^{ {{c1::2}} }`. TeX ignores the space, but without it Anki ends the cloze at
  the wrong brace. This applies to `extra` on a cloze card as well.
- Don't put a hint on a cloze that sits inside math. The hint would be typeset as math, so
  its words run together. Give the context in the prose around the formula instead, or
  cloze the whole expression and hint that: `{{c1::\(-t/L\)::sign and form}}`. Never use
  `::` inside the math itself.

### JSON escaping

Inside the JSON file **every backslash is doubled**. Write `"\\(\\frac{t}{L}\\)"`, and
Anki receives `\(\frac{t}{L}\)`. A single backslash either breaks the JSON (`\(`,
`\alpha`) or, worse, silently turns into a control character: `\frac` becomes a form
feed, `\theta` and `\tau` a tab, `\beta` and `\bar` a backspace, `\rho` and `\right` a
carriage return, and `\nu` and `\neq` a newline. The validator catches all of these. A
safe habit is to write the file with Python (`json.dump(cards, f, ensure_ascii=False,
indent=1)`), so you write each backslash once inside a raw string `r"..."`.

### Before and after

- Bad: `If region i chooses G_i to maximise U_i = −(θ_i − G_i)², its first-order condition is ∂U_i/∂G_i = {{c1::2(θ_i − G_i)}} = 0, so G_i* = {{c2::θ_i}}.`
- Good: `If region \(i\) chooses \(G_i\) to maximise \(U_i = -(\theta_i - G_i)^2\), its first-order condition is \(\frac{\partial U_i}{\partial G_i} = {{c1::2(\theta_i - G_i)}} = 0\), so \(G_i^* = {{c2::\theta_i}}\).`
- Bad: `In a circular city of N households, each on a lot of size L, the city radius is d̄ = {{c1::√(NL/π)}}.`
- Good: `In a circular city of \(N\) households, each on a lot of size \(L\), the city radius is \(\bar{d} = {{c1::\sqrt{NL/\pi} }}\).`
- Bad: `DID estimate = {{c1::(Ȳ_T,post − Ȳ_T,pre) − (Ȳ_C,post − Ȳ_C,pre)}}`
- Good: `With treated group \(T\), control group \(C\), 0 = before and 1 = after, the difference-in-differences estimate is \[\text{DID} = {{c1::(\bar{Y}_{T,1} - \bar{Y}_{T,0}) - (\bar{Y}_{C,1} - \bar{Y}_{C,0})}}\]`

## What to cover and what to skip

Cover every substantive slide, to the extent your depth allows (see `exam_focus.md`):
definitions, mechanisms, models and their assumptions, formulas and how to apply them,
how to interpret results, studies (design + finding), worked examples, and policies with
their effects. Turn any assignment, quiz or discussion questions that appear in the
slides, with their answers, into cards, because these are the instructor's own questions.

Skip course admin, polls, "introduce yourself" prompts, video links with no content, and
decorative slides.

Don't duplicate facts within your files.

## Reading figures and image-only slides

Extracted text loses graphs, tables, equations and handwriting. For every page your brief
lists as sparse, and any page whose text mentions a figure, table or equation, render it
and look at it:

```
python <SKILL_DIR>/scripts/render_pages.py "<source.pdf>" "<your image dir>" --pages 4,9-12
```

Then open the printed PNG paths with the Read tool. Use `--zoom 2.5` for small print.
Don't skip this step: in lecture slides the key result is often only in the figure.

## Check your work

Before replying, validate your file(s):

```
python <SKILL_DIR>/scripts/validate_cards.py "<your cards file>" --source-dir "<lecture folder>" --depth <depth> --type <card type>
```

Fix every ERROR. Read the WARN lines and fix the ones that are real problems. A warning
about a front that may not stand alone is usually real: reread that front with the cover
test before you decide to leave it.
