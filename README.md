<p align="center"><img src="assets/art/hero.svg" width="820" alt="Miguel's cartoon between comments in Spanish and comments in English"></p>

# bert-sentiment

**What are students telling us?** Universities collect thousands of comments that nobody has time to read. Seven short lessons try three
ways of reading them, from counting words to BERT, in Spanish and English, and then explore topics with BERTopic.

🍁 **Built with open data from Canada and Latin America**: course comments from Peru, the University of Waterloo and the University of
Regina. No student comment is in this repository; the sentences in the lessons are invented.

## Start here

| I want to... | Go to | Needs |
|---|---|---|
| Read the lessons and use the live graphs | [the website](https://miguel-arias-sv.github.io/bert-sentiment/) | a browser |
| Train the models | [the notebook in Colab](https://colab.research.google.com/github/miguel-arias-sv/bert-sentiment/blob/main/notebooks/bert-sentiment.ipynb) | a Google account |
| Read a lesson as plain text | [lessons/](lessons/) | nothing |
| Know where the comments come from | [data.md](data.md) | nothing |
| See who is behind each idea | [references.md](references.md) | nothing |

## The lessons

| | Lesson | What you try |
|---|---|---|
| 1 | [What a label means](lessons/1-what-a-label-means.md) | guess the label of an answer |
| 2 | [Counting words](lessons/2-counting-words.md) | write a comment and see each word pull |
| 3 | [A map of meaning](lessons/3-a-map-of-meaning.md) | find the neighbours of a sentence |
| 4 | [BERT](lessons/4-bert.md) | more comments to learn from, and difficult sentences |
| 5 | [Crossing languages](lessons/5-crossing-languages.md) | learn in one language, test in the other |
| 6 | [A real survey](lessons/6-a-real-survey.md) | two models read a Canadian survey |
| 7 | [Topics with BERTopic](lessons/7-topics.md) (exploratory) | a map of topics, and four ways to doubt it |

## What I found

<p align="center"><img src="figures/4-race.png" width="820" alt="Macro F1 of three models with 200, 800, 3,200 and 7,000 comments, in Spanish and English"></p>

All the scores are macro F1, the average of three runs, after learning from 7,000 comments.

- **BERT helps a little, and not always.** In Spanish it wins by a point and a half (86.9%, against 85.4% for counting words). In English it
  ties with the map of meaning, which takes seconds to train (75.5% and 75.6%). With only 200 comments it is the worst of the three.
- **It can read a compliment as a complaint.** "I have no complaints about the teachers" gets 7% positive from BERT, and a similar sentence in
  Spanish 4%. The map of meaning gets both right. These are a few invented sentences: they show that it can happen, not how often.
- **The question can matter as much as the language.** The BERT that learned in Spanish, from Peru, reads a Canadian survey in English at
  least as well as the one that learned in English (77.5% and 75.4%). Both surveys asked what students like and what they would change.
- **Topics need a person who doubts.** One of the topics BERTopic found was not a theme at all: it was the comments written in CAPITAL LETTERS.

The labels say which question a student answered, not what they felt. And none of this should be used to evaluate one teacher or one student.

## What is inside

```
lessons/       7 lessons in Markdown
src/sentlab/   the data, the three models and the topics: one small package behind every number
results/       the scores of every run
assets/        the live graphs (plain JavaScript, no libraries), their data and the illustrations
notebooks/     the Colab notebook (built by tools/build_notebook.py)
tests/         check the code, the live graphs and every number quoted in the text
tools/         scripts to run the comparison and rebuild everything
```

The models ran beforehand, so the pages are light and open at once, also on a phone.

## Build it yourself

```bash
pip install -e ".[bert,dev]"
pytest                                 # code, saved results, numbers in the text
python tools/compare.py words          # word counts and the map of meaning (downloads the data)
python tools/compare.py bert es 0      # BERT: language (es, en) and seed (0, 1, 2)
python tools/explore_topics.py run 0   # topics, for seeds 0, 1 and 2; then "agree" and "map"
python tools/export_lab_data.py browser && python tools/export_lab_data.py read && python tools/export_lab_data.py join
python tools/make_figures.py
quarto render                          # the website, into _site/
```

## Credits and license

Data: Pineda-Briseño and Oblitas Cruz (Peru, CC BY 4.0), Susevski (Waterloo, CC0 as declared by the uploader) and Hepting (Regina,
CC BY-SA 4.0); see [data.md](data.md). The topic lesson follows Lee, Shin, Yoo, Choi and Kim (2025). All the [references](references.md).
Drafted with the help of Claude (Anthropic) and checked by the test suite. The cartoon is me, Miguel.

Text and figures: CC BY 4.0. Code: MIT. The cartoon of Miguel: all rights reserved. See [LICENSE](LICENSE). To cite: [CITATION.cff](CITATION.cff).
