"""Write notebooks/bert-sentiment.ipynb. It has no saved outputs, so no student comment can end up in the repository.

    python tools/build_notebook.py
"""
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

MD, CODE = new_markdown_cell, new_code_cell
REPO = "https://github.com/miguel-arias-sv/bert-sentiment"

CELLS = [
    MD(f"""# What are students telling us?

From counting words to BERT, in Spanish and English. This notebook goes with the lessons at
[miguel-arias-sv.github.io/bert-sentiment](https://miguel-arias-sv.github.io/bert-sentiment/).

It downloads three open datasets from their authors: Peru (Pineda-Briseño and Oblitas Cruz, CC BY 4.0), University of Waterloo
(Susevski, CC0 as declared by the uploader) and University of Regina (Hepting, CC BY-SA 4.0).

**In Colab, choose *Runtime > Change runtime type > T4 GPU*.** Without it, BERT is slow."""),
    CODE(f"""%%capture
import importlib.util
if importlib.util.find_spec("sentlab") is None:
    %pip install "sentlab[bert] @ git+{REPO}" """),
    CODE("""import pandas as pd
from sentlab import data, examples, models

train, test = {}, {}
for name, read in {"es": data.peru, "en": data.waterloo}.items():
    train[name], test[name] = data.split(read())
test["survey"] = data.regina()
pd.DataFrame({k: {"comments": len(d), "positive": round(d.label.mean(), 2)} for k, d in {**test}.items()}).T"""),
    MD("""## 1. Count the words

Change `language` and `n`, and run the cell again."""),
    CODE("""language, n = "es", 3200   # "es" or "en"; up to 7,000

sample = data.balanced(train[language], n, seed=0)
words = models.word_counts().fit(sample.text, sample.label)
pd.DataFrame({k: models.scores(d.label, words.predict_proba(d.text)[:, 1]) for k, d in test.items()}).T"""),
    MD("The words that pull the most in each direction:"),
    CODE("""import numpy as np

names, weight = words[0].get_feature_names_out(), words[1].coef_[0]
order = np.argsort(weight)
pd.DataFrame({"towards negative": names[order[:12]], "towards positive": names[order[::-1][:12]]})"""),
    MD("## 2. Use a map of meaning"),
    CODE("""from sklearn.linear_model import LogisticRegression

small = {k: d.sample(min(len(d), 800), random_state=0) for k, d in test.items()}
border = LogisticRegression(max_iter=2000).fit(models.embed(sample.text), sample.label)
pd.DataFrame({k: models.scores(d.label, border.predict_proba(models.embed(d.text))[:, 1]) for k, d in small.items()}).T"""),
    MD("""## 3. Train BERT

With a GPU this takes a minute or two. Without one, use `n = 200` above."""),
    CODE("""bert = models.Bert(seed=0).fit(sample.text, sample.label, epochs=2)
pd.DataFrame({k: models.scores(d.label, bert.predict(d.text)) for k, d in small.items()}).T"""),
    MD("""## 4. Read difficult sentences

These are invented. Add yours at the end of the list."""),
    CODE("""mine = ["The exam was not difficult at all.", "El examen no fue nada difícil."]

texts = [s["text"] for s in examples.sentences()] + mine
pd.DataFrame({"sentence": texts, "words": words.predict_proba(texts)[:, 1].round(2), "map": border.predict_proba(models.embed(texts))[:, 1].round(2),
              "BERT": bert.predict(texts).round(2)})"""),
    MD("""## 5. Explore topics (exploratory)

BERTopic groups comments with similar meaning. **You** give the groups a name. Change `seed` and see which groups survive."""),
    CODE("""from sentlab import topics

seed = 0
some = train["es"]
some = some[some.text.str.split().str.len() >= 6].sample(4000, random_state=0)
found, label = topics.bertopic(some.text, models.embed(some.text), k=10, stop=topics.STOP_ES, seed=seed, min_size=30)
pd.DataFrame({t: {"comments": int((label == t).sum()), "words": ", ".join(w[:8])} for t, w in found.items()}).T"""),
    MD("""## What to remember

- The labels say which question a student answered, not what they felt.
- A good score in one dataset says little about another one.
- Never use this to judge one student or one teacher. It is for reading thousands of comments, with a person reading after it."""),
]

if __name__ == "__main__":
    nb = new_notebook(cells=CELLS, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "accelerator": "GPU"})
    for i, c in enumerate(nb.cells):
        c["id"] = f"cell-{i}"
    nbformat.validate(nb)
    p = Path(__file__).resolve().parents[1] / "notebooks" / "bert-sentiment.ipynb"
    p.write_text(nbformat.writes(nb) + "\n", encoding="utf-8", newline="\n")
    print(p.name, len(CELLS), "cells")
