"""Parse the handbook HTML into structured seeds (words with theme tags, phrases, synonyms, scenes)."""
import json
import os
import re

BASE = r"E:\大肥鱼\CET4冲刺"
SRC = os.path.join(BASE, "cet4.html")
OUT = r"E:\大肥鱼\CETS\scripts\_seeds.json"

THEME_BY_SECTION = {
    "1.1": "tech", "1.2": "edu", "1.3": "env", "1.4": "health",
    "1.5": "work", "1.6": "culture", "1.7": "media", "1.8": "emo",
    "1.9": "gov", "1.10": "argue", "1.11": "data", "1.12": "verb",
}


def strip_tags(t: str) -> str:
    t = re.sub(r"<br\s*/?>", " ", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = t.replace("&amp;", "&").replace("&nbsp;", " ").replace("&lt;", "<").replace("&gt;", ">")
    t = re.sub(r"[ \t\u3000]+", " ", t)
    return t.strip()


def cells(row_html: str):
    return [strip_tags(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row_html, re.S)]


def parse_tables(chunk: str):
    out = []
    for m in re.finditer(r"<table>(.*?)</table>", chunk, re.S):
        body = m.group(1)
        head_m = re.search(r"<thead>(.*?)</thead>", body, re.S)
        headers = cells(head_m.group(1).split("</tr>")[0]) if head_m else []
        rows = []
        for r in re.findall(r"<tr>(.*?)</tr>", body, re.S):
            if "<th" in r:
                continue
            c = cells(r)
            if c:
                rows.append(c)
        out.append((headers, rows))
    return out


def main():
    html = open(SRC, encoding="utf-8").read()
    parts = re.split(r"(<h2[^>]*>.*?</h2>)", html, flags=re.S)
    words, phrases, syns, scenes, ups = [], [], [], [], []
    cur_theme = "verb"
    cur_section = ""
    for part in parts:
        if part.startswith("<h2"):
            title = strip_tags(part)
            m = re.match(r"(1\.\d+)", title)
            cur_section = m.group(1) if m else ""
            cur_theme = THEME_BY_SECTION.get(cur_section, cur_theme)
            continue
        for headers, rows in parse_tables(part):
            h = headers[:2]
            if h == ["单词", "词性"]:
                for r in rows:
                    if len(r) < 3:
                        continue
                    words.append({
                        "w": r[0].replace("★", "").strip(),
                        "p": r[1],
                        "z": r[2],
                        "t": cur_theme,
                        "l": 1 if "★" in r[0] else 2,
                    })
            elif h == ["词组", "释义"] or h == ["词组", "态度"]:
                for r in rows:
                    if len(r) < 2:
                        continue
                    phrases.append({"en": r[0], "zh": r[1], "note": r[2] if len(r) > 2 else ""})
            elif h == ["信号词", "功能"]:
                for r in rows:
                    if len(r) < 3:
                        continue
                    phrases.append({"en": r[0], "zh": r[1], "note": r[2]})
            elif h == ["原文常见说法", "选项常见说法"]:
                for r in rows:
                    if len(r) < 3:
                        continue
                    syns.append({"a": r[0], "b": r[1], "zh": r[2]})
            elif headers[:2] == ["基础词", "升级替换"]:
                for r in rows:
                    if len(r) < 3:
                        continue
                    ups.append({"a": r[0], "b": r[1], "ex": r[2]})
            elif headers[:1] == ["场景"]:
                for r in rows:
                    if len(r) < 2:
                        continue
                    scenes.append({
                        "name": re.sub(r"^[①-⑫]\s*", "", r[0]),
                        "words": [x.strip() for x in r[1].split(",") if x.strip()],
                    })

    seen, uniq = set(), []
    for w in words:
        k = w["w"].lower().split(" / ")[0]
        if k in seen:
            continue
        seen.add(k)
        uniq.append(w)

    data = {"words": uniq, "phrases": phrases, "syn": syns, "scenes": scenes, "upgrade": ups}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    from collections import Counter
    print({k: len(v) for k, v in data.items()})
    print("themes:", Counter(w["t"] for w in uniq))


if __name__ == "__main__":
    main()
