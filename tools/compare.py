"""Train the three models in each language with more and more comments. Saves scores only, never comments.

    python tools/compare.py words          # about a minute
    python tools/compare.py bert es 0      # one language, one seed
"""
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression

from sentlab import data, examples, models

OUT = Path(__file__).resolve().parents[1] / "results"
SIZES = [200, 800, 3200, 7000]
SETS = {"es": data.peru, "en": data.waterloo}


def load():
    parts = {k: data.split(f()) for k, f in SETS.items()}
    tests = {k: v[1] for k, v in parts.items()} | {"survey": data.regina()}
    return {k: v[0] for k, v in parts.items()}, tests


def row(model, lang, n, seed, tests, guess, **more):
    r = {"model": model, "train": lang, "n": n, "seed": seed, **more, "test": {}}
    for k, t in tests.items():
        p = guess[k]
        r["test"][k] = models.scores(t.label, p) | ({"ci": models.bootstrap(t.label, p)} if n == SIZES[-1] else {})
    print(model, lang, n, seed, {k: v["f1"] for k, v in r["test"].items()}, more, flush=True)
    return r


def words():
    trains, tests = load()
    rows = []
    cache = data.CACHE / "embeddings"
    cache.mkdir(exist_ok=True)
    space = {k: models.embed(t.text) for k, t in tests.items()}
    for lang, train in trains.items():
        f = cache / f"{lang}-train.npy"
        if not f.exists():
            np.save(f, models.embed(train.text))
        x = np.load(f)
        where = {k: i for i, k in enumerate(train.key)}
        for n in SIZES:
            for seed in range(3):
                s = data.balanced(train, n, seed)
                m = models.word_counts().fit(s.text, s.label)
                rows.append(row("words", lang, n, seed, tests, {k: m.predict_proba(t.text)[:, 1] for k, t in tests.items()}))
                m = LogisticRegression(max_iter=2000).fit(x[[where[k] for k in s.key]], s.label)
                rows.append(row("map", lang, n, seed, tests, {k: m.predict_proba(v)[:, 1] for k, v in space.items()}))
    return rows


def bert(lang, seed):
    trains, tests = load()
    rows = []
    (data.CACHE / "embeddings").mkdir(exist_ok=True)
    for n in SIZES:
        s = data.balanced(trains[lang], n, seed)
        m = models.Bert(seed).fit(s.text, s.label, epochs=4 if n <= 800 else 2)
        rows.append(row("bert", lang, n, seed, tests, {k: m.predict(t.text) for k, t in tests.items()}, seconds=round(m.seconds)))
        if n == SIZES[-1]:  # this one also reads the invented sentences
            name = f"demo-bert-{lang}" + (f"-{seed}" if seed else "")
            np.save(data.CACHE / "embeddings" / f"{name}.npy", m.predict([x["text"] for x in examples.sentences()]))
    return rows


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    a = sys.argv[1:]
    rows = words() if a[0] == "words" else bert(a[1], int(a[2]))
    (OUT / ("-".join(a) + ".json")).write_text(json.dumps(rows, indent=1))
