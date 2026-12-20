"""Lesson 7: is one BERTopic topic made of comments in capital letters, and does it go away in lower case?

    python tools/check_capitals.py
"""
import json

import numpy as np
from explore_topics import OUT, sample, vectors

from sentlab import data, models, topics


def shouting(text):
    letters = [c for c in text if c.isalpha()]
    return sum(c.isupper() for c in letters) / max(1, len(letters)) > 0.7


d = sample()
up = d.text.map(shouting).to_numpy()


def report(label):
    size = {int(t): int((label == t).sum()) for t in np.unique(label) if t >= 0}
    share = {t: round(float(up[label == t].mean()), 4) for t in size}
    top = max(share, key=share.get)
    return {"topic": top, "size": size[top], "capitals": share[top], "next": sorted(share.values())[-2], "caught": round(float((label[up] == top).mean()), 4)}


r = {"n": len(d), "in_capitals": int(up.sum())}
for k in (10, 20):
    r[f"as written, {k}"] = report(np.load(data.CACHE / "embeddings" / f"label-bertopic-{k}-0.npy"))
low = d.text.str.lower()
v = topics.vectorizer(topics.STOP_ES)
v.fit(d.text)
x = models.embed(low)
for k in (10, 20):
    words, label = topics.bertopic(low, x, k, topics.STOP_ES, 0, vocabulary=v.get_feature_names_out())
    r[f"lower case, {k}"] = report(label)
    print(k, "left out", round(float((label < 0).mean()), 3), {t: " ".join(w[:5]) for t, w in words.items()})
print(json.dumps(r, indent=1))
(OUT / "topics-capitals.json").write_text(json.dumps(r, indent=1))
