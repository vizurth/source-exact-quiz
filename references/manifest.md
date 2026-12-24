# Quiz manifest

Supply UTF-8 JSON with a title, a storage ID unique to this quiz, topics, and ordered questions. Each question needs an ID that stays stable across edits and a topic index starting at zero.

```json
{
  "title": "Учебный тест",
  "storageId": "sample-quiz",
  "topics": ["Множества"],
  "questions": [
    {
      "id": 1,
      "topic": 0,
      "source": "Учебный пример, стр. 3",
      "prompt": "Какое множество пустое?",
      "type": "single",
      "options": [
        {"id": "a", "text": "{0}"},
        {"id": "b", "text": "∅"},
        {"id": "c", "text": "Затрудняюсь ответить"}
      ],
      "correct": ["b"],
      "explanation": "У ∅ нет элементов."
    }
  ]
}
```

- `single` and `multi` take ordered `options` and optional `correct` lists of option IDs. Use IDs that keep their meaning if the display order changes.
- `text` takes an optional `answers` list of accepted strings. Grading ignores case, excess whitespace, final punctuation, and the difference between е and ё.
- `match` takes ordered `options` and `rows`. Each row has a `label` and, when the whole key is known, an `answer` option ID. Leave every row answer unset when the key is incomplete.
- Omit the answer data or set it to `null` when the key is unknown. Such questions are available in the trainer with a note and excluded from scored sessions. `explanation` is optional and shown after grading.
- Add `image` with `path` and `alt` for a PNG, JPEG, GIF, or WebP stimulus. The path is relative to the manifest folder. The image is embedded as supplied.
- For separate blocks, set `blocks` to an object like `{"exam": "Экзамен", "practice": "Дополнительные"}`. Each question may set `block` to one of those IDs. Questions without a block appear in the first declared block.

Review the manifest against the original source before building. An optional `source` locator is shown in the answer review.

```bash
python3 scripts/build_quiz.py quiz.json quiz.html
python3 scripts/build_quiz.py quiz.json quiz.html --check
```

The check compares the normalized manifest with the data embedded in the file, including question and option order, keys, and image bytes. It does not replace visual comparison with the source or a browser test.
