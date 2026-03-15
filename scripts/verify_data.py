"""Verify all datasets in data/ are well-formed and meet minimum requirements."""

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

errors = []


def check(condition, msg):
    if not condition:
        errors.append(msg)
        print(f"  FAIL: {msg}")
    else:
        print(f"  OK:   {msg}")


def verify_api_json():
    print("\n=== API JSON Files ===")
    api_dir = DATA / "apiData"
    expected_files = [
        "core_1.0.0.json",
        "engine_1.0.0.json",
        "physics_1.0.0.json",
        "ui_1.0.0.json",
        "audio_1.0.0.json",
    ]
    for fname in expected_files:
        fpath = api_dir / fname
        check(fpath.exists(), f"{fname} exists")
        if not fpath.exists():
            continue
        with open(fpath, encoding="utf-8") as f:
            data = json.load(f)
        check("classes" in data, f"{fname} has 'classes' key")
        classes = data.get("classes", [])
        check(len(classes) >= 1, f"{fname} has at least 1 class (found {len(classes)})")
        for cls in classes:
            name = cls.get("name", "<unnamed>")
            check("name" in cls, f"{fname}/{name} has 'name'")
            check("modulePath" in cls, f"{fname}/{name} has 'modulePath'")
            has_desc = "classDescription" in cls or "description" in cls
            check(has_desc, f"{fname}/{name} has description")
            has_members = any(
                k in cls
                for k in ("properties", "functions", "configs", "events", "fields")
            )
            check(has_members, f"{fname}/{name} has at least one member list")


def verify_guides():
    print("\n=== Guide Markdown Files ===")
    guide_dir = DATA / "guideData"
    check(guide_dir.exists(), "guideData/ directory exists")
    if not guide_dir.exists():
        return

    md_files = list(guide_dir.rglob("*.md"))
    check(len(md_files) >= 14, f"at least 14 guide files (found {len(md_files)})")

    for md in md_files:
        content = md.read_text(encoding="utf-8")
        rel = md.relative_to(guide_dir)
        has_heading = any(line.startswith("#") for line in content.splitlines())
        check(has_heading, f"{rel} has at least one heading")
        check(len(content) >= 200, f"{rel} has sufficient length ({len(content)} chars)")


def verify_forum():
    print("\n=== Forum Data ===")
    forum_path = DATA / "forumData.json"
    check(forum_path.exists(), "forumData.json exists")
    if not forum_path.exists():
        return

    with open(forum_path, encoding="utf-8") as f:
        data = json.load(f)

    threads = data if isinstance(data, list) else data.get("threads", [])
    check(len(threads) >= 15, f"at least 15 threads (found {len(threads)})")

    for i, thread in enumerate(threads):
        check("title" in thread, f"thread[{i}] has 'title'")
        posts = thread.get("posts", [])
        check(len(posts) >= 2, f"thread[{i}] has at least 2 posts (found {len(posts)})")


def verify_test_questions():
    print("\n=== Test Questions ===")
    tq_path = DATA / "forumTestQuestions.json"
    check(tq_path.exists(), "forumTestQuestions.json exists")
    if not tq_path.exists():
        return

    with open(tq_path, encoding="utf-8") as f:
        data = json.load(f)

    questions = data if isinstance(data, list) else data.get("questions", [])
    check(len(questions) >= 5, f"at least 5 test questions (found {len(questions)})")


def verify_classifier_dataset():
    print("\n=== Classifier Dataset ===")
    ds_path = DATA / "classifierDataset.jsonl"
    check(ds_path.exists(), "classifierDataset.jsonl exists")
    if not ds_path.exists():
        return

    labels = {}
    count = 0
    with open(ds_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            check("text" in row, f"row {count} has 'text'")
            check("label" in row, f"row {count} has 'label'")
            label = row.get("label", "unknown")
            labels[label] = labels.get(label, 0) + 1
            count += 1

    check(count >= 60, f"at least 60 examples (found {count})")
    print(f"  Label distribution: {labels}")


def verify_clean_api():
    print("\n=== Cleaned API Outputs ===")
    clean_dir = DATA / "cleanApiData"
    if not clean_dir.exists() or not list(clean_dir.iterdir()):
        print("  SKIP: cleanApiData/ is empty (run ingestion.clean_api_docs first)")
        return

    for fpath in sorted(clean_dir.glob("*.json")):
        with open(fpath, encoding="utf-8") as f:
            data = json.load(f)
        classes = data.get("classes", [])
        for cls in classes:
            desc = cls.get("classDescription", cls.get("description", ""))
            has_html = "<p>" in desc or "<code>" in desc or "<strong>" in desc
            check(not has_html, f"clean {fpath.name}/{cls['name']} has no HTML tags")


def main():
    print("=" * 60)
    print("PyForge Data Verification")
    print("=" * 60)

    verify_api_json()
    verify_guides()
    verify_forum()
    verify_test_questions()
    verify_classifier_dataset()
    verify_clean_api()

    print("\n" + "=" * 60)
    if errors:
        print(f"FAILED: {len(errors)} check(s) failed")
        sys.exit(1)
    else:
        print("ALL CHECKS PASSED")
        sys.exit(0)


if __name__ == "__main__":
    main()
