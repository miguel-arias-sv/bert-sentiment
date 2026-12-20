"""The cleaning, the splits and the scores, on small invented data (nothing is downloaded here)."""
import numpy as np
import pandas as pd
import pytest

from sentlab import data, examples, models, topics


def toy(n=300):
    return pd.DataFrame({"text": [f"comment number {i}" for i in range(n)], "label": [i % 2 for i in range(n)], "group": [f"course {i // 5}" for i in range(n)]})


def test_key_joins_copies():
    assert data.key("  ¡Muy BUENA, la clase!! ") == data.key("muy buena la clase")


def test_tidy_drops_empty_contradictory_and_repeated():
    d = pd.DataFrame({"text": ["Good", "good!", "ok", "OK", "...", "123", "fine"], "label": [1, 1, 1, 0, 1, 0, 0], "group": "a"})
    assert data._tidy(d).text.tolist() == ["Good", "fine"]


def test_split_never_shares_a_group():
    a, b = data.split(toy(), n_test=60)
    assert len(b) == 60 and len(a) == 240 and not set(a.group) & set(b.group)


def test_balanced():
    s = data.balanced(toy(), 40, seed=1)
    assert len(s) == 40 and s.label.sum() == 20


def test_word_counts_learn():
    t = ["great class", "great teacher", "boring class", "boring teacher"] * 5
    m = models.word_counts().fit(t, [1, 1, 0, 0] * 5)
    assert m.predict_proba(["great course"])[0, 1] > 0.5 > m.predict_proba(["boring course"])[0, 1]


def test_scores_and_interval():
    y, p = [0, 0, 1, 1], [0.1, 0.6, 0.7, 0.9]
    s = models.scores(y, p)
    assert s["acc"] == 0.75 and s["auc"] == 1 and s["f1"] == pytest.approx((2 / 3 + 0.8) / 2, abs=1e-4)
    lo, hi = models.bootstrap(y * 50, p * 50)
    assert lo < s["f1"] < hi


def test_coherence_likes_words_that_go_together():
    texts = [["bus", "ticket", "stop"]] * 30 + [["exam", "grade", "quiz"]] * 30
    together = topics.coherence([["bus", "ticket", "stop"], ["exam", "grade", "quiz"]], texts)
    mixed = topics.coherence([["bus", "grade", "stop"], ["exam", "ticket", "quiz"]], texts)
    assert together == pytest.approx(1, abs=0.01) and mixed < 0.6


def test_diversity():
    assert topics.diversity([["a", "b"], ["c", "d"]]) == 1 and topics.diversity([["a", "b"], ["a", "b"]]) == 0.5


def test_examples_come_in_pairs():
    s = examples.sentences()
    assert len(s) == 2 * len(examples.PAIRS) and {x["lang"] for x in s} == {"en", "es"}
    assert np.unique([x["text"] for x in s]).size == len(s)
