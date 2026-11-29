"""Merge seeds + authored packs + agent-expanded words into data/content.json and data/content.js"""
import json
import os
import time

ROOT = r"E:\大肥鱼\CETS"
SEEDS = os.path.join(ROOT, "scripts", "_seeds.json")
SRC = os.path.join(ROOT, "data-src")
OUT_DIR = os.path.join(ROOT, "data")
EXTRA = os.path.join(OUT_DIR, "words_extra.json")


def load(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print("!! load failed", path, e)
        return default


def main():
    seeds = load(SEEDS, {})
    words = list(seeds.get("words", []))
    seen = {w["w"].lower().strip() for w in words}

    extra = load(EXTRA, [])
    if isinstance(extra, dict):
        extra = extra.get("words", [])
    added = 0
    for w in extra:
        if not isinstance(w, dict) or not w.get("w"):
            continue
        k = w["w"].lower().strip()
        if k in seen:
            continue
        seen.add(k)
        words.append({
            "w": w["w"].strip(),
            "p": w.get("p", ""),
            "z": w.get("z", ""),
            "e": w.get("e", ""),
            "t": w.get("t", "verb"),
            "l": int(w.get("l", 2)),
        })
        added += 1

    content = {
        "v": int(time.strftime("%Y%m%d")),
        "meta": {
            "title": "CET-4 冲刺",
            "exam": "2026-12-12T09:00:00+08:00",
            "builtAt": time.strftime("%Y-%m-%d %H:%M"),
        },
        "words": words,
        "phrases": seeds.get("phrases", []),
        "syn": seeds.get("syn", []),
        "upgrade": seeds.get("upgrade", []),
        "scenes": seeds.get("scenes", []),
        "topics": load(os.path.join(SRC, "topics.json"), []),
        "plan": load(os.path.join(SRC, "plan.json"), []),
        "tips": load(os.path.join(SRC, "tips.json"), []),
        "templates": load(os.path.join(SRC, "templates.json"), []),
        "lexicon": load(os.path.join(SRC, "lexicon.json"), []),
        "phrasesExtra": load(os.path.join(SRC, "phrases_extra.json"), []),
    }
    if content["phrasesExtra"]:
        have = {p["en"].lower() for p in content["phrases"]}
        for p in content["phrasesExtra"]:
            if p["en"].lower() not in have:
                content["phrases"].append(p)
        del content["phrasesExtra"]

    words.sort(key=lambda w: (w.get("l", 2), w.get("t", ""), w["w"].lower()))

    os.makedirs(OUT_DIR, exist_ok=True)
    js = "window.CET4_CONTENT = " + json.dumps(content, ensure_ascii=False, separators=(",", ":")) + ";\n"
    with open(os.path.join(OUT_DIR, "content.js"), "w", encoding="utf-8") as f:
        f.write(js)
    with open(os.path.join(OUT_DIR, "content.json"), "w", encoding="utf-8") as f:
        json.dump(content, f, ensure_ascii=False, separators=(",", ":"))

    print(json.dumps({
        "words": len(words), "extra_added": added,
        "phrases": len(content["phrases"]), "syn": len(content["syn"]),
        "scenes": len(content["scenes"]), "topics": len(content["topics"]),
        "plan": len(content["plan"]), "tips": len(content["tips"]),
        "templates": len(content["templates"]), "lexicon": len(content["lexicon"]),
        "json_kb": round(os.path.getsize(os.path.join(OUT_DIR, "content.json")) / 1024, 1),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()