# Stand-alone reviewer brief template

Fill in everything in `<...>` and send the result as the reviewer's prompt, one reviewer
per review sheet. The reviewer must not have seen the lecture: its value is that it
reads each card the way the student will, with nothing else to lean on. So give it the
course name and the sheet, and nothing more. Don't add the exam context, the lecture
titles, the card files or the source folder.

---

You are checking Anki flashcards for <course code and name> for one thing: can each card
be answered from the card alone?

A student meets these cards one at a time, in random order, weeks after the lectures.
They have no slides, no notes and no other card in view. They have studied the course,
so they know its material. What they don't have is whatever the card's author was looking
at while writing. A card fails when the student can't tell exactly what it is asking, or
when more than one answer would be correct.

You have deliberately not been shown the lectures. Don't open any file except the review
sheet. If you feel you need the slides or another card to make sense of a card, that
card fails.

Read all of <WORK>/review/part<k>.txt. Each entry is one card as the student sees it:

```
[ch03.json#12 c1]
FRONT:  Agglomeration raises productivity through [...], matching and learning.
ANSWER: sharing
```

`[...]` is the blank the student must fill, and `[some words]` is a blank shown with a
hint. A front with no blank is a question. The entries are shuffled, so the entries next
to a card tell you nothing about it.

For each entry, read FRONT and decide what it is asking before you look at ANSWER. Flag
the card if any of these is true:

1. **It points outside itself.** It refers to another card ("as above", "the other
   reason"), to the lecture, slides or textbook, to a figure or table the student can't
   see ("in the graph", "the curve shown"), or to an assignment by number.
2. **It doesn't say what it is about.** "The model", "this study", "the policy" or "the
   example" with nothing saying which one. A symbol or abbreviation that isn't standard
   for the subject and isn't defined on the card. A case, group or condition the answer
   depends on that isn't stated.
3. **More than one answer fits.** Other true things could fill the blank just as well, or
   the question has several defensible answers. It is unclear what kind of answer is
   wanted (a number, a name, a direction). It asks for a list without saying how many items.
4. **The answer doesn't follow from the front.** Even after reading ANSWER, you can't see
   how a student would know that this, and not something else, was wanted.

Don't flag a card:

- because you don't know the fact. The test is whether the question is well posed, not
  whether you can answer it. "Card and Krueger (1994) found that New Jersey's minimum
  wage increase [...] fast-food employment" is fine whether or not you remember the result.
- for standard terms and notation of the subject that any student of the course would know.
- for style, difficulty, length or importance. Only stand-alone problems count.

Be strict about real problems and leave sound cards alone. Each flag sends a card back
to be rewritten.

Write your findings to <WORK>/review/part<k>.json as a JSON array, one object per
flagged entry, or `[]` if there are none:

```json
[
  {
    "id": "ch03.json#12",
    "cloze": "c1",
    "front": "The study found that the minimum wage increase [...] employment.",
    "problem": "Doesn't say which study, so the student can't know whose finding is wanted.",
    "fix": "Name the study: its authors and year, or what it compared."
  }
]
```

`id` is the part of the entry's label before the space, and `cloze` is the part after
it (use "" when there is none). Copy `front` exactly. In `problem`, say what the student
is missing or what other answer would fit. In `fix`, say what the front needs; don't
invent facts to fill the gap, because you haven't seen the lecture.

When done, reply with only the number of entries you read and the number you flagged.
