"""Clean raw API JSON docs by stripping HTML and normalizing whitespace.

Reads from data/apiData/ and writes cleaned versions to data/cleanApiData/.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "apiData"
CLEAN_DIR = ROOT / "data" / "cleanApiData"


def strip_html(text: str) -> str:
    """Remove HTML tags and decode common entities."""
    if not text:
        return ""
    # Remove tags
    text = re.sub(r"<[^>]+>", " ", text)
    # Decode common entities
    text = text.replace("&amp;", "&")
    text = text.replace("&lt;", "<")
    text = text.replace("&gt;", ">")
    text = text.replace("&quot;", '"')
    text = text.replace("&#39;", "'")
    text = text.replace("&nbsp;", " ")
    # Collapse whitespace
    text = re.sub(r"\s+", " ", text).strip()
    return text


def clean_class(cls: dict) -> dict:
    """Clean a single class entry in-place and return it."""
    for key in ("classDescription", "description"):
        if key in cls:
            cls[key] = strip_html(cls[key])

    for member_key in ("properties", "functions", "configs", "events", "fields"):
        members = cls.get(member_key, [])
        for member in members:
            if "description" in member:
                member["description"] = strip_html(member["description"])
            for param in member.get("params", []):
                if "description" in param:
                    param["description"] = strip_html(param["description"])
            ret = member.get("returns")
            if isinstance(ret, dict) and "description" in ret:
                ret["description"] = strip_html(ret["description"])

    return cls


def clean_file(src: Path, dst: Path) -> int:
    """Clean one API JSON file. Returns the number of classes cleaned."""
    with open(src, encoding="utf-8") as f:
        data = json.load(f)

    classes = data.get("classes", [])
    for cls in classes:
        clean_class(cls)

    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    return len(classes)


def main():
    """Clean all raw API JSON files."""
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    total = 0

    for src in sorted(RAW_DIR.glob("*.json")):
        dst = CLEAN_DIR / src.name
        count = clean_file(src, dst)
        total += count
        print(f"  Cleaned {src.name}: {count} classes")

    print(f"\nDone. {total} classes cleaned across {len(list(RAW_DIR.glob('*.json')))} files.")
    print(f"Output directory: {CLEAN_DIR}")


if __name__ == "__main__":
    main()
