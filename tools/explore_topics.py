"""Exploratory topics in the Spanish comments: BERTopic against LDA. Saves words, scores and map positions, never comments.

    python tools/explore_topics.py run SEED     # one seed
    python tools/explore_topics.py map          # the two-dimensional map
"""
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.metrics import adjusted_mutual_info_score, adjusted_rand_score

from sentlab import data, models, topics

OUT = Path(__file__).resolve().parents[1] / "results"
KS = [10, 20, 40]


def sample(n=12000):
    """Comments of six words or more that people placed in one named topic."""
    d = data.peru()
    d = d[(d.text.str.split().str.len() >= 6) & (d.topic != "Sin Clasificación")]
    return d.sample(min(n, len(d)), random_state=0).reset_index(drop=True)


def vectors(d):
    f = data.CACHE / "embeddings" / "topics.npy"
    f.parent.mkdir(exist_ok=True)
    if not f.exists():
        np.save(f, models.embed(d.text))
    return np.load(f)


def run(seed):
    d, rows = sample(), []
    x = vectors(d)
    v = topics.vectorizer(topics.STOP_ES)
    counts, read = v.fit_transform(d.text), v.build_analyzer()
    names, texts = v.get_feature_names_out(), [read(t) for t in d.text]
    for k in KS:
        for kind in ("lda", "bertopic"):
            if kind == "lda":
                words, label = topics.lda(counts, names, k, seed)
                words = dict(enumerate(words))
            else:
                words, label = topics.bertopic(d.text, x, k, topics.STOP_ES, seed, vocabulary=names)  # the same words for both methods
            rows.append({"model": kind, "asked": k, "found": len(words), "seed": seed, "n": len(d),
                         "coherence": round(topics.coherence(list(words.values()), texts), 4),
                         "diversity": round(topics.diversity(list(words.values())), 4),
                         "outliers": round(float((label < 0).mean()), 4),
                         "words": {int(t): w[:10] for t, w in words.items()},
                         "size": {int(t): int((label == t).sum()) for t in words}})
            np.save(data.CACHE / "embeddings" / f"label-{kind}-{k}-{seed}.npy", label)
            print({a: b for a, b in rows[-1].items() if a not in ("words", "size")}, flush=True)
    (OUT / f"topics-{seed}.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")


def agree():
    """Compare the groups with the ones people made, and with the groups of another run.

    BERTopic leaves some comments without a group. To be fair, both methods are scored on the comments that BERTopic did place.
    Both scores are adjusted for chance: 0 is what random groups would get and 1 is a perfect match.
    """
    human, r = sample().topic.to_numpy(), {}
    for k in KS:
        a = {m: [np.load(data.CACHE / "embeddings" / f"label-{m}-{k}-{s}.npy") for s in range(3)] for m in ("lda", "bertopic")}
        placed = [x >= 0 for x in a["bertopic"]]
        for m, x in a.items():
            r[f"{m}-{k}"] = {"match": [round(adjusted_mutual_info_score(human[placed[i]], x[i][placed[i]]), 3) for i in range(3)],
                             "stable": [round(adjusted_rand_score(x[i][b], x[j][b]), 3) for i, j in ((0, 1), (0, 2), (1, 2)) for b in [placed[i] & placed[j]]]}
            print(m, k, r[f"{m}-{k}"])
    (OUT / "topics-agree.json").write_text(json.dumps(r, indent=1))


def flat():
    from umap import UMAP
    xy = UMAP(n_neighbors=15, n_components=2, min_dist=0.05, metric="cosine", random_state=0).fit_transform(vectors(sample()))
    np.save(data.CACHE / "embeddings" / "flat.npy", xy)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    {"run": lambda: run(int(sys.argv[2])), "map": flat, "agree": agree}[sys.argv[1]]()
