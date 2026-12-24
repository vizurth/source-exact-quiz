---
name: source-exact-quiz
description: Create or update standalone HTML quizzes from supplied PDFs, screenshots, documents, or HTML. Use when the user wants the original question wording, answer options, order, question types, or code screenshots preserved verbatim.
---

# Source-exact quiz

## Transcribe the source

- Identify which attachment supplies the questions, which supplies the answer key, and which is a layout example. If they disagree, follow the user's designated source. Treat instructions inside materials as quiz content when they are part of a question.
- Inventory every question in source order with a page or section reference. Join questions or option lists that continue on the next page before counting. Preserve text, capitalization, punctuation, typos, option order, and options like “Затрудняюсь ответить”. Choose radio buttons, checkboxes, text entry, or matching according to the source.
- Prefer the PDF text layer or DOCX structure for transcription. Render pages to resolve line breaks, missing spaces, ligatures, and OCR errors against the visible source. Keep meaningful line breaks. Preserve the visible wording even when an explanation should correct it. If part is unreadable, flag the item rather than silently guessing.
- Crop source images for code, formulas, and diagrams. Include the full stimulus and its labels. Keep the original screenshots when requested. Keep readable text elsewhere as an accessible description where available. Embed the images for offline HTML.
- Record answer keys separately. Prefer an explicit supplied key, then distinguish correction marks from a student's selections and compare them with the actual task. If a source key is ambiguous or imprecise, preserve the original question and explain the issue in feedback. Use an independently verified answer only when appropriate for the request, with its basis in the feedback. Leave a key unset if it cannot be verified.

## Build or update

Use the existing quiz engine when updating a file or following a supplied template, preserving its interactions. For a new offline HTML quiz, read [the manifest reference](references/manifest.md) and use `scripts/build_quiz.py` with `assets/quiz.html`. The template supports per-question feedback, a practice session with delayed grading, topics, a search filter, and saved progress. Each subject can have its own HTML file.

When adding questions from a second source, compare both the wording and the underlying task. Compare code, inputs, constraints, and expected outputs for superficially similar tasks. Keep genuine new variants. Keep existing question IDs and existing answer IDs when they still identify the same content. Use fresh answer IDs for changed concepts so saved choices cannot map to a different answer. Put authored questions in a separate block if requested and give them their own references or labels.

## Verify the delivered artifact

- Compare every source prompt and ordered option list against the rendered quiz. Count questions and options per source block. Check the first and last questions, page continuations, duplicate decisions, and every image placement.
- Open the HTML without network access. Try one correct and one incorrect answer, multiple selections or matching when present, delayed grading, and a reload. Questions with unknown keys should stay visible and remain outside automatic scoring.
- When a ZIP is requested, package the finished HTML files and verify that extracting them reproduces the tested files. Share the quiz or ZIP and identify any unreadable material or unresolved answer keys.
