# -*- coding: utf-8 -*-
"""独立复核：不复用生成脚本的函数，按任务书逐条校验。"""
import json, re, sys
from collections import Counter

OUT = r"E:\大肥鱼\CETS\data\words_extra.json"
SEED = r"E:\大肥鱼\CETS\scripts\_seeds.json"

raw = open(OUT, "rb").read()
print("BOM:", raw[:3] == b"\xef\xbb\xbf", "| bytes:", len(raw))
txt = raw.decode("utf-8")            # 强制 UTF-8 解码
data = json.loads(txt)               # 严格 JSON
print("top-level type:", type(data).__name__, "| len:", len(data))
print("has '//' or '/*':", ("//" in txt) or ("/*" in txt))

seeds = json.load(open(SEED, encoding="utf-8"))["words"]
seed_set = {x["w"].strip().lower() for x in seeds}
print("seed count:", len(seeds))

ws = [x["w"].strip().lower() for x in data]
print("dup w:", [w for w, c in Counter(ws).items() if c > 1])
print("overlap with seeds:", sorted(set(ws) & seed_set))

TOPICS = ["tech", "edu", "env", "health", "work", "culture", "media", "emo", "gov", "argue", "data", "verb"]
PK = {"n.", "v.", "adj.", "adv.", "prep.", "phr."}
bad = []
for i, x in enumerate(data):
    if list(x.keys()) != ["w", "p", "z", "e", "t", "l"]:
        bad.append((i, "keys", list(x.keys())))
        continue
    w, p, z, e, t, l = x["w"], x["p"], x["z"], x["e"], x["t"], x["l"]
    if not (isinstance(w, str) and w and w[0].islower() and w == w.strip()):
        bad.append((i, "w", w))
    if not (isinstance(p, str) and all(s in PK for s in p.split("/"))):
        bad.append((i, "p", p))
    if not (isinstance(z, str) and "（" in z and "）" in z and "等等" not in z and "见上" not in z):
        bad.append((i, "z", z))
    if not (isinstance(e, str) and e and e[-1] in ".?!" and not re.search(r"[\u4e00-\u9fff]|\[|\]", e)):
        bad.append((i, "e", e))
    if t not in TOPICS:
        bad.append((i, "t", t))
    if not (isinstance(l, int) and not isinstance(l, bool) and l in (1, 2)):
        bad.append((i, "l", l))
print("field errors:", bad)
print("phrase items (phr.):", sum(1 for x in data if "phr." in x["p"]))
print("l1:", sum(1 for x in data if x["l"] == 1), "l2:", sum(1 for x in data if x["l"] == 2))
c = Counter(x["t"] for x in data)
print("topic dist:", {k: c[k] for k in TOPICS}, "| min/max:", min(c.values()), max(c.values()))

# 独立抽查 20 条：逐条人工式包含检查（原文小写子串 / 词形还原后逐词命中）
def hit(e, w):
    s = e.lower()
    if w.lower() in s:
        return True
    parts = [p for p in re.split(r"[^a-z]+", w.lower()) if len(p) > 2]
    return all(any(sw.startswith(p[:4]) or p.startswith(sw[:4]) for sw in re.findall(r"[a-z]+", s) if len(sw) > 2) for p in parts)

step = 16
samp = data[::step]
print("sample size:", len(samp))
fail = []
for x in samp:
    ok = hit(x["e"], x["w"])
    print(("  OK  " if ok else "  FAIL") + f" {x['w']:<26} | {x['e']}")
    if not ok:
        fail.append(x["w"])
print("sample failures:", fail)

# 同主题同根词（词干前 5 字母）堆叠检查
for t in TOPICS:
    r = Counter(x["w"].lower()[:5] for x in data if x["t"] == t)
    over = {k: v for k, v in r.items() if v > 3}
    if over:
        print("root stack", t, over)
print("DONE")