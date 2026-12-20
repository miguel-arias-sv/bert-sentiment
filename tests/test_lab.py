"""The file behind the live graphs: complete, private, and equal to what Python computes."""
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest
from sklearn.feature_extraction.text import TfidfVectorizer

from sentlab import examples, story

ROOT = Path(__file__).resolve().parents[1]
LAB = json.loads((ROOT / "assets/data/lab.json").read_text(encoding="utf-8"))
NODE = shutil.which("node")


def node(code):
    r = subprocess.run([NODE, "-"], input=f'const math=require({json.dumps(str(ROOT / "assets/lab.js"))});{code}', capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


@pytest.mark.skipif(not NODE, reason="needs Node.js")
@pytest.mark.parametrize("lang", ["es", "en"])
def test_browser_model_equals_scikit_learn(lang):
    m = LAB["browser"][lang]
    words = sorted(m["words"])
    v = TfidfVectorizer(vocabulary=words, sublinear_tf=True, strip_accents="unicode")
    v.idf_ = np.array([m["words"][w][0] for w in words])
    t = [s["text"] for s in examples.sentences() if s["lang"] == lang] + ["", "zzz", "muy muy buena BUENA clase", "It isn't good, good, good!"]
    z = v.transform(t) @ [m["words"][w][1] for w in words] + m["bias"]
    p = node(f"console.log(JSON.stringify({json.dumps(t)}.map(x=>math.read({json.dumps(m)},x).p)))")
    assert p == pytest.approx([1 / (1 + 2.718281828459045 ** -x) for x in z], abs=1e-9)


def test_sentences_are_the_invented_ones():
    assert [s["text"] for s in LAB["sentences"]] == [s["text"] for s in examples.sentences()]
    assert [g["text"] for g in LAB["guess"]] == [g["text"] for g in story.GUESS]


def test_no_hidden_word_in_the_page():
    for lang in ("es", "en"):
        assert not story.HIDDEN_WORDS & set(LAB["browser"][lang]["words"])


def test_every_result_is_there():
    for m in ("words", "map", "bert"):
        for a in ("es", "en"):
            assert len(LAB["reading"][m][a]) == len(LAB["sentences"])
            for b in ("es", "en", "survey"):
                assert all(0 <= x <= 1 for x in LAB["race"]["f1"][m][a][b]) and len(LAB["race"]["f1"][m][a][b]) == len(LAB["race"]["sizes"])


def test_translations_are_close_on_the_map():
    near, n = LAB["near"], len(LAB["sentences"])
    assert all(near[i][i] == pytest.approx(1, abs=0.002) for i in range(n))


def test_topics():
    t = LAB["topics"]
    for v in t["views"].values():
        assert len(v["label"]) == len(t["xy"]) and max(v["label"]) < len(v["topics"])
        assert all(x["name"] and len(x["words"]) == 10 for x in v["topics"])
    assert all(t["say"].values()) and all(LAB["survey"]["say"].values())


def test_files_are_light():
    assert (ROOT / "assets/data/lab.json").stat().st_size < 400_000
