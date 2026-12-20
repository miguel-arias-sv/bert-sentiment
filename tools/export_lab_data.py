"""Join the saved results into assets/data/lab.json, the only file the live graphs read. No student comment goes in.

    python tools/export_lab_data.py browser   # the small word counter that runs in the page
    python tools/export_lab_data.py read      # the invented sentences, read by the three models
    python tools/export_lab_data.py join      # everything together
"""
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from sentlab import data, examples, models
from sentlab.story import GUESS, HIDDEN_WORDS, SURVEY_SAY, TOPIC_NAMES, TOPIC_SAY

ROOT = Path(__file__).resolve().parents[1]
OUT, SIZES = ROOT / "results", [200, 800, 3200, 7000]
SETS = {"es": data.peru, "en": data.waterloo}


def save(name, x):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(json.dumps(x, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def browser():
    r = {}
    for lang, f in SETS.items():
        a, b = data.split(f())
        s = data.balanced(a, 7000, 0)
        v = TfidfVectorizer(min_df=15, sublinear_tf=True, strip_accents="unicode", stop_words=sorted(HIDDEN_WORDS))
        m = LogisticRegression(max_iter=2000).fit(v.fit_transform(s.text), s.label)
        p = m.predict_proba(v.transform(b.text))[:, 1]
        r[lang] = {"bias": round(float(m.intercept_[0]), 4), "score": models.scores(b.label, p),
                   "words": {w: [round(float(v.idf_[i]), 3), round(float(m.coef_[0][i]), 3)] for w, i in sorted(v.vocabulary_.items())}}
        print(lang, len(r[lang]["words"]), r[lang]["score"])
    save("browser.json", r)


def read():
    S = examples.sentences()
    t = [s["text"] for s in S]
    e = models.embed(t)
    out = {"near": np.round(e @ e.T, 3).tolist(), "reading": {k: {} for k in ("words", "map", "bert")}}
    for lang, f in SETS.items():
        train = data.split(f())[0]
        s = data.balanced(train, 7000, 0)
        where = {k: i for i, k in enumerate(train.key)}  # compare.py saved these vectors, in the same order
        x = np.load(data.CACHE / "embeddings" / f"{lang}-train.npy")[[where[k] for k in s.key]]
        out["reading"]["words"][lang] = models.word_counts().fit(s.text, s.label).predict_proba(t)[:, 1]
        out["reading"]["map"][lang] = LogisticRegression(max_iter=2000).fit(x, s.label).predict_proba(e)[:, 1]
        out["reading"]["bert"][lang] = np.load(data.CACHE / "embeddings" / f"demo-bert-{lang}.npy")
    out["reading"] = {m: {k: np.round(v, 3).tolist() for k, v in d.items()} for m, d in out["reading"].items()}
    save("reading.json", out)


def rows():
    r = load("words.json")
    for f in sorted(OUT.glob("bert-*.json")):
        r += json.loads(f.read_text())
    return r


def join():
    R, T = rows(), [x for s in range(3) for x in load(f"topics-{s}.json")]
    test = ("es", "en", "survey")

    def mean(m, lang, t, n):
        v = [x["test"][t]["f1"] for x in R if (x["model"], x["train"], x["n"]) == (m, lang, n)]
        return round(float(np.mean(v)), 4)
    f1 = {m: {a: {b: [mean(m, a, b, n) for n in SIZES] for b in test} for a in SETS} for m in ("words", "map", "bert")}
    ci = {m: {a: next(x["test"]["survey"]["ci"] for x in R if (x["model"], x["train"], x["n"], x["seed"]) == (m, a, 7000, 0)) for a in SETS} for m in f1}
    agree = load("topics-agree.json")
    quality = []
    for k in (10, 20, 40):
        q = {"k": k}
        for m in ("lda", "bertopic"):
            v = [x for x in T if (x["model"], x["asked"]) == (m, k)]
            q[m] = {c: round(float(np.mean([x[c] for x in v])), 4) for c in ("coherence", "diversity", "outliers", "found")}
            q[m] |= {c: round(float(np.mean(v)), 4) for c, v in agree[f"{m}-{k}"].items()}
        quality.append(q)
    lab = {"guess": GUESS, "sentences": [{**s, "kind": s["kind"]} for s in examples.sentences()], **load("reading.json"), "browser": load("browser.json"),
           "race": {"sizes": SIZES, "f1": f1}, "survey": {"n": len(data.regina()), "f1": {m: {a: f1[m][a]["survey"][-1] for a in SETS} for m in f1}, "ci": ci, "say": SURVEY_SAY},
           "topics": {**views(), "quality": quality, "say": TOPIC_SAY}}
    p = ROOT / "assets" / "data" / "lab.json"
    p.write_text(json.dumps(lab, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    print(p.stat().st_size // 1024, "KB")


def views(show=3000):
    from explore_topics import sample
    d = sample()
    xy = np.load(data.CACHE / "embeddings" / "flat.npy")
    lo, hi = np.percentile(xy, [0.5, 99.5], axis=0)
    xy = np.clip((xy - lo) / (hi - lo), 0, 1)
    pick = np.random.default_rng(0).choice(len(d), show, replace=False)
    T, out = load("topics-0.json"), {}
    for k in (10, 20):
        r = next(x for x in T if (x["model"], x["asked"]) == ("bertopic", k))
        label = np.load(data.CACHE / "embeddings" / f"label-bertopic-{k}-0.npy")
        order = sorted(r["words"], key=lambda t: -r["size"][t])
        rank = {int(t): i for i, t in enumerate(order)} | {-1: -1}
        topics = []
        for t in order:
            h = d.topic[label == int(t)].value_counts(normalize=True)
            topics.append({"words": r["words"][t], "n": r["size"][t], "human": h.index[0], "share": round(float(h.iloc[0]), 3), "name": TOPIC_NAMES.get(str(k), {}).get(t, "")})
        out[str(k)] = {"topics": topics, "label": [rank[int(v)] for v in label[pick]]}
    return {"xy": np.round(xy[pick], 3).tolist(), "views": out}


if __name__ == "__main__":
    {"browser": browser, "read": read, "join": join}[sys.argv[1]]()
