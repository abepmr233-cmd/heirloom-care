import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def read_article(path):
    _, head, body = path.read_text(encoding="utf-8").split("---\n", 2)
    meta = {}
    for line in head.strip().splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    meta["slug"] = path.stem
    meta["body"] = body
    return meta
