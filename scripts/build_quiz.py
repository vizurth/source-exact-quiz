"""Build a standalone quiz from a transcribed source manifest."""

import argparse
import base64
import json
from pathlib import Path
import re
import sys


TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "quiz.html"
DATA_SLOT = "/* QUIZ_DATA */ null"
ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]*\Z")
IMAGE_TYPES = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".gif": "gif", ".webp": "webp"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def is_id(value):
    return isinstance(value, str) and ID.fullmatch(value) is not None


def read_image(image, folder):
    require(isinstance(image, dict) and nonempty(image.get("path")) and nonempty(image.get("alt")),
            "image requires a relative path and alt text")
    path = (folder / image["path"]).resolve()
    mime = IMAGE_TYPES.get(path.suffix.lower())
    require(not Path(image["path"]).is_absolute() and path.is_relative_to(folder),
            "image must be inside the manifest directory")
    require(mime, "image must be PNG, JPEG, GIF or WebP")
    content = base64.b64encode(path.read_bytes()).decode("ascii")
    return {"url": f"data:image/{mime};base64,{content}", "alt": image["alt"]}


def normalize_question(raw, topics, blocks, folder):
    require(isinstance(raw, dict), "expected a question object")
    id_ = raw.get("id")
    question_type = raw.get("type")
    topic = raw.get("topic")
    block = raw.get("block", next(iter(blocks)))
    require(type(id_) is int and id_ > 0, "id must be a positive integer")
    require(type(topic) is int and 0 <= topic < len(topics), "topic must index a declared topic")
    require(isinstance(block, str) and block in blocks, "block must be declared")
    require(nonempty(raw.get("prompt")), "prompt must be nonempty")
    require(question_type in ("single", "multi", "text", "match"), "unknown question type")
    q = {"id": id_, "type": question_type, "topic": topic, "block": block, "prompt": raw["prompt"]}
    for field in ("source", "explanation"):
        if field in raw:
            require(isinstance(raw[field], str), f"{field} must be text")
            q[field] = raw[field]
    if "image" in raw:
        q["image"] = read_image(raw["image"], folder)

    if question_type == "text":
        answers = raw.get("answers")
        require(answers is None or isinstance(answers, list) and bool(answers)
                and all(nonempty(value) for value in answers), "answers must be a nonempty list of strings")
        q.update(answers=answers or [], graded=answers is not None)
        return q

    options = raw.get("options")
    require(isinstance(options, list) and len(options) >= 2, "at least two options are required")
    require(all(isinstance(option, dict) and is_id(option.get("id")) and nonempty(option.get("text"))
                for option in options), "options need an id and nonempty text")
    option_ids = {option["id"] for option in options}
    require(len(option_ids) == len(options), "option IDs must be unique within a question")
    q["opts"] = [{"letter": option["id"], "text": option["text"]} for option in options]

    if question_type == "match":
        rows = raw.get("rows")
        require(isinstance(rows, list) and bool(rows)
                and all(isinstance(row, dict) and nonempty(row.get("label")) for row in rows),
                "matching questions need rows with labels")
        answers = [row.get("answer") for row in rows]
        graded = any(answer is not None for answer in answers)
        require(not graded or all(is_id(answer) and answer in option_ids for answer in answers),
                "give every matching row a valid answer ID or omit the entire key")
        q.update(rows=[{"label": row["label"], "answer": row.get("answer")} for row in rows],
                 graded=graded)
        return q

    correct = raw.get("correct")
    require(correct is None or isinstance(correct, list) and bool(correct)
            and all(is_id(answer) and answer in option_ids for answer in correct),
            "correct must list option IDs")
    if correct is not None:
        require(len(correct) == len(set(correct)), "correct may not contain duplicates")
        require(question_type != "single" or len(correct) == 1, "single requires one correct option")
    q["graded"] = correct is not None
    for option in q["opts"]:
        option["correct"] = option["letter"] in (correct or [])
    return q


def read_manifest(path):
    raw = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(raw, dict), "expected a manifest object")
    require(nonempty(raw.get("title")), "title must be nonempty")
    require(is_id(raw.get("storageId")), "storageId must be an ASCII identifier")
    topics = raw.get("topics")
    require(isinstance(topics, list) and bool(topics) and all(nonempty(topic) for topic in topics),
            "topics must be nonempty text labels")
    blocks = raw.get("blocks", {"exam": "Все вопросы"})
    require(isinstance(blocks, dict) and bool(blocks)
            and all(is_id(key) and nonempty(value) for key, value in blocks.items()),
            "blocks must map IDs to nonempty labels")
    source_questions = raw.get("questions")
    require(isinstance(source_questions, list) and bool(source_questions), "questions must be a nonempty list")
    questions = []
    for index, question in enumerate(source_questions, 1):
        try:
            questions.append(normalize_question(question, topics, blocks, path.resolve().parent))
        except (ValueError, OSError) as error:
            raise ValueError(f"question {index}: {error}") from error
    require(len({q["id"] for q in questions}) == len(questions), "question IDs must be unique")
    require({q["block"] for q in questions} == set(blocks), "each block must contain questions")
    return {"title": raw["title"], "storageId": raw["storageId"], "topics": topics,
            "blocks": blocks, "questions": questions}


def render(manifest):
    template = TEMPLATE.read_text(encoding="utf-8")
    require(template.count(DATA_SLOT) == 1, "template is missing its data slot")
    data = json.dumps(manifest, ensure_ascii=False).replace("<", "\\u003c")
    return template.replace(DATA_SLOT, data, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--check", action="store_true", help="compare the embedded data with the manifest")
    args = parser.parse_args()
    try:
        manifest = read_manifest(args.manifest)
        if args.check:
            text = args.output.read_text(encoding="utf-8")
            prefix = "\nconst BANK = "
            require(prefix in text, "output does not contain an embedded quiz")
            actual, _ = json.JSONDecoder().raw_decode(text.split(prefix, 1)[1])
            # Object equality does not encode the order of block tabs.
            require(actual == manifest and list(actual["blocks"]) == list(manifest["blocks"]),
                    "embedded quiz data differs from the manifest")
        else:
            require(args.output.resolve() != args.manifest.resolve(), "output must differ from the manifest")
            args.output.write_text(render(manifest), encoding="utf-8")
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    print(f"{args.output}: {len(manifest['questions'])} questions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
