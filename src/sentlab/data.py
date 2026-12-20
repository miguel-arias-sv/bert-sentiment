"""Download, check and clean the three open datasets. Raw comments stay on your computer, never in the repository."""
import hashlib
import io
import os
import re
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

CACHE = Path(os.environ.get("SENTLAB_DATA", Path.home() / ".cache" / "bert-sentiment"))
SOURCES = {
    "peru": ("peru/comments.csv",
             "https://raw.githubusercontent.com/apinedab/spanish-higher-education-absa-dataset/v1.0.0/"
             "spanish_higher_education_absa_dataset.csv",
             "9e2db0f9e17fa70f1e0171cde02579b0e6d61bdf06afacab619837e9d9b7cb92"),
    "waterloo": ("waterloo/course_data_clean.csv",
                 "https://www.kaggle.com/api/v1/datasets/download/anthonysusevski/course-reviews-university-of-waterloo",
                 None),
    "regina": ("regina/2022.tab",
               "https://borealisdata.ca/api/access/datafile/:persistentId?persistentId=doi:10.5683/SP3/P7W0NN",
               "0d5077144abef96b465bd9322ad27d1ab7cadc9a2503cb53b4d71c593d4ef577"),
}


def fetch(name):
    """Return the local path of a dataset, downloading it the first time."""
    file, url, sha = SOURCES[name]
    path = CACHE / file
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        if name == "regina":
            url = _regina_url()
        with urllib.request.urlopen(url, timeout=120) as r:
            blob = r.read()
        if blob[:2] == b"PK":
            blob = zipfile.ZipFile(io.BytesIO(blob)).read(path.name)
        path.write_bytes(blob)
    if sha and hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"{path} is not the version this project was built with")
    return path


def _regina_url():
    import json
    api = "https://borealisdata.ca/api/datasets/:persistentId/?persistentId=doi:10.5683/SP3/P7W0NN"
    with urllib.request.urlopen(api, timeout=60) as r:
        files = json.load(r)["data"]["latestVersion"]["files"]
    number = next(f["dataFile"]["id"] for f in files if f["dataFile"]["filename"] == "2022.tab")
    return f"https://borealisdata.ca/api/access/datafile/{number}"


def key(text):
    """The text without case, punctuation or extra spaces: finds copies of the same comment."""
    return re.sub(r"\W+", " ", str(text).lower()).strip()


def _tidy(d):
    """Drop empty texts, texts that appear with both labels, and repeated texts."""
    d = d.assign(key=d.text.map(key))
    d = d[d.key.str.contains(r"[^\W\d_]", regex=True)]
    d = d[d.groupby("key").label.transform("nunique") == 1]
    return d.drop_duplicates("key").reset_index(drop=True)


def peru():
    """Spanish comments with one label: 1 = positive, 0 = negative."""
    d = pd.read_csv(fetch("peru"), encoding="utf-8-sig")
    g = d.groupby("comment_id", sort=False)
    u = g.agg(text=("comentario", "first"), n=("Valor", "nunique"), v=("Valor", "first"), topic=("nombreAspecto", "first"))
    u = u[u.n == 1].reset_index()
    return _tidy(u.assign(label=(u.v == "Positivo").astype(int), group=u.comment_id)[["text", "label", "group", "topic"]])


def waterloo():
    """English course reviews: 1 = liked the course, 0 = did not. `group` is the course."""
    d = pd.read_csv(fetch("waterloo")).dropna(subset=["reviews", "course_rating"])
    return _tidy(pd.DataFrame({"text": d.reviews, "label": d.course_rating_int.astype(int), "group": d.course_code}))


def regina():
    """A real survey: answers to "what do you like best?" (1) and "what would you like to change?" (0)."""
    d = pd.read_csv(fetch("regina"), sep="\t")
    parts = [pd.DataFrame({"text": d[c], "label": y, "group": d.crs_nbr.astype(str)}) for c, y in (("OE1txt", 1), ("OE2txt", 0))]
    return _tidy(pd.concat(parts).dropna(subset=["text"]))


def split(d, n_test=3000, seed=0):
    """Train and test sets that never share a group (a course in Waterloo, a comment in Peru)."""
    groups = d.group.drop_duplicates().sample(frac=1, random_state=seed)
    size = d.groupby("group").size().reindex(groups).cumsum()
    test = set(size.index[size <= n_test])
    inside = d.group.isin(test)
    return d[~inside].reset_index(drop=True), d[inside].reset_index(drop=True)


def balanced(train, n, seed):
    """n training texts, half of each label."""
    half = [g.sample(n // 2, random_state=seed) for _, g in train.groupby("label")]
    return pd.concat(half).sample(frac=1, random_state=seed).reset_index(drop=True)
