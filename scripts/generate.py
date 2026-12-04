"""Writes one draft article plus an illustration for the next topic in topics.json."""
import base64
import datetime
import json
import os
import sys
import urllib.error
import urllib.request

from common import CONTENT, ROOT, load

API = "https://generativelanguage.googleapis.com/v1beta/interactions"
TEXT_MODEL = os.environ.get("TEXT_MODEL") or "gemini-3.8-flash"
IMAGE_MODEL = os.environ.get("IMAGE_MODEL") or "gemini-3.1-flash-image"


def call(payload):
    request = urllib.request.Request(API, data=json.dumps(payload).encode(), headers={
        "x-goog-api-key": os.environ["GEMINI_API_KEY"],
        "Content-Type": "application/json",
        "Api-Revision": "2026-05-20",
    })
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        sys.exit(f"API error {error.code} for {payload['model']}: {error.read().decode()[:1000]}")


def blocks(result, kind):
    return [c for step in result.get("steps", []) if step.get("type") == "model_output"
            for c in step.get("content", []) if c.get("type") == kind]


def main():
    topic = next((t for t in load("topics.json") if not (CONTENT / f"{t['slug']}.md").exists()), None)
    if not topic:
        print("All topics are written. Add more to topics.json.")
        return
    prompt = f"""Write a helpful article for US readers titled "{topic['title']}".
Rules: 700-1000 words, plain friendly English, Markdown with ## headings, no title heading, no links, no HTML.
Start with how to identify the material. Give the gentlest method first, then what to avoid, then when to see a professional.
Include safety warnings where relevant (lead, chemicals, mold, electricity). Never suggest mixing cleaning chemicals.
Do not invent personal experiences, experts, studies or statistics.
The first line must be: DESCRIPTION: <one sentence under 150 characters>"""
    text = "".join(b.get("text", "") for b in blocks(call({"model": TEXT_MODEL, "input": prompt}), "text")).strip()
    first, _, body = text.partition("\n")
    if not first.startswith("DESCRIPTION:") or len(body.split()) < 400:
        sys.exit("The draft was incomplete. Run the workflow again.")

    picture = blocks(call({
        "model": IMAGE_MODEL,
        "input": [{"type": "text", "text": f"Warm, natural still-life illustration for an article titled '{topic['title']}'. "
                   "A vintage household item on a wooden table, soft window light. No people, no text, no logos, not a before-and-after."}],
        "response_format": {"type": "image", "mime_type": "image/jpeg", "aspect_ratio": "16:9", "image_size": "1K"},
    }), "image")
    if not picture:
        sys.exit("No image was returned. Run the workflow again.")
    image = f"{topic['slug']}.jpg"
    (ROOT / "static" / "images").mkdir(parents=True, exist_ok=True)
    (ROOT / "static" / "images" / image).write_bytes(base64.b64decode(picture[-1]["data"]))

    description = first.removeprefix("DESCRIPTION:").strip()
    (CONTENT / f"{topic['slug']}.md").write_text(
        f"---\ntitle: {topic['title']}\ncategory: {topic['category']}\ndate: {datetime.date.today()}\n"
        f"description: {description}\nimage: {image}\n---\n{body.strip()}\n", encoding="utf-8")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            out.write(f"slug={topic['slug']}\ntitle={topic['title']}\n")
    print("Draft created:", topic["title"])


if __name__ == "__main__":
    main()
