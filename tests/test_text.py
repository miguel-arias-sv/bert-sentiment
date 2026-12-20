"""Every number quoted in the lessons comes from the results, and every link and picture exists."""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LAB = json.loads((ROOT / "assets/data/lab.json").read_text(encoding="utf-8"))
CAPS = json.loads((ROOT / "results/topics-capitals.json").read_text(encoding="utf-8"))
F1 = LAB["race"]["f1"]
LESSONS = sorted((ROOT / "lessons").glob("*.md"))
PAGES = [*LESSONS, ROOT / "index.qmd", ROOT / "data.md", ROOT / "references.md", ROOT / "README.md"]
TEXT = {i: p.read_text(encoding="utf-8") for i, p in enumerate(LESSONS, 1)}
WIDGETS = {"guess", "write", "near", "race", "hard", "cross", "survey", "topics", "quality"}


def pc(x):
    return f"{100 * x:.1f}%"


def small(m, sentence):
    return f"{100 * next(LAB['reading'][m][s['lang']][i] for i, s in enumerate(LAB['sentences']) if s['text'] == sentence):.0f}%"


QUOTED = [
    *[(2, pc(F1["words"][a][a][-1])) for a in ("es", "en")], *[(2, str(f"{len(LAB['browser'][a]['words']):,}")) for a in ("es", "en")],
    *[(3, pc(F1[m][a][a][i])) for m in ("words", "map") for a in ("es", "en") for i in (0, -1)],
    *[(4, pc(F1[m][a][a][i])) for m in ("words", "map", "bert") for a in ("es", "en") for i in (0, -1)],
    *[(5, pc(F1[m][a][b][-1])) for m in ("words", "map", "bert") for a, b in (("es", "en"), ("en", "es"))],
    *[(6, pc(F1[m][a]["survey"][-1])) for m in ("words", "map", "bert") for a in ("es", "en")],
    *[(7, f"{q[m][c]:.2f}") for q in LAB["topics"]["quality"] for m in ("lda", "bertopic") for c in ("coherence", "diversity", "match", "stable")],
    (7, f"{CAPS['as written, 10']['capitals']:.0%}"), (7, str(CAPS["as written, 10"]["size"])),
]


@pytest.mark.parametrize("lesson,number", QUOTED)
def test_quoted_numbers(lesson, number):
    assert number in TEXT[lesson]


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_local_links_exist(page):
    text = page.read_text(encoding="utf-8")
    for link in re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r'(?:src|href)="([^"]+)"', text):
        if re.match(r"https?:|#|mailto:", link):
            continue
        target = (page.parent / link.split("#")[0]).resolve()
        target = target.with_suffix(".md") if target.suffix == ".html" else target
        assert target.exists(), f"{page.name} -> {link}"


def test_lessons_load_the_graphs():
    assert set(re.findall(r'data-lab="(\w+)"', "".join(TEXT.values()))) == WIDGETS and len(LESSONS) == 7
    assert all("../assets/lab.js" in t for t in TEXT.values())


def test_exploratory_label():
    assert "exploratory" in TEXT[7].lower()


def test_readme_findings():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    for m, learned, tested in (("bert", "es", "es"), ("words", "es", "es"), ("bert", "en", "en"), ("map", "en", "en"), ("bert", "es", "survey"), ("bert", "en", "survey")):
        assert pc(F1[m][learned][tested][-1]) in text
    assert small("bert", "I have no complaints about the teachers.") + " positive" in text
    assert "Spanish " + small("bert", "No tengo ninguna queja de los docentes.") in text
    assert all(min(F1[m][a][a][0] for m in F1) == F1["bert"][a][a][0] for a in ("es", "en"))
