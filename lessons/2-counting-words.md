---
pagetitle: "Lesson 2 · Counting words"
---

# Lesson 2 · Counting words

::: {.lesson-meta}
Reading: Salton and Buckley (1988) · Live graph: write your own comment
:::

::: {.art}
![](../assets/art/lesson-2.svg){fig-alt="Miguel's cartoon next to words with bars: some pull towards positive and others towards negative"}
:::

**In one sentence.** Give every word a weight, add the weights, and you already have a good model.

## Try it: write a comment

Write in Spanish or in English. Each bar shows how much a word pulls: blue towards positive, red towards negative.

::: {.lab data-lab="write"}
![Macro F1 of the word counter as it learns from more comments](../figures/2-words.png)
:::

## What happened

This method has two parts.

**TF-IDF decides how much a word weighs in a comment.** A word counts more if it is repeated here (TF, term frequency) and less if it is
everywhere (IDF, inverse document frequency). "The" is in almost every review, so it tells you little.

**Logistic regression decides the direction.** It reads thousands of labelled comments and finds one number for each word. In Spanish the
words that pull the most towards positive are *buena*, *enseñanza* and *buenos*. Towards negative: *no*, *en* and *más*.

Wait, *en*? "In" is not a negative word. But people who answer "what should we improve?" often start with "en la atención", "en los
horarios". The model found the **question** hidden in the answer, like in Lesson 1.

## How good is it?

We keep comments that the model has never seen and compare. We use **macro F1**: one grade for the positives, one for the negatives,
and the average of the two. A perfect model gets 100%.

| Learned from 7,000 comments | Macro F1 |
|---|---|
| Spanish, Peru | 85.4% |
| English, Waterloo | 74.8% |

Not bad for a list of words. English is harder here, probably because many Waterloo reviews describe the course (the exams, the homework)
and never say if the student liked it.

## Three sentences that break it

The model in the page is a smaller version, with 598 Spanish words and 1,376 English words. Try these:

- *"The exam was not difficult at all."* Good news for a student, but it gets 14% positive. It sees "not" and "difficult", and can't put them
  together.
- *"La enseñanza."* Just "the teaching". It gets 99% positive, because people mention teaching when they praise.
- *"More computers in the library."* In English it gets 71% positive. In Spanish, *"Más computadoras en la biblioteca"* gets 7%. The
  Spanish model learned from a form where "more" means something is missing; the English one did not.

::: {.callout-tip title="Always start here"}
Counting words takes seconds, you can read every weight, and it tells you if a bigger model is worth it. If BERT
wins by one point, maybe you don't need BERT.
:::

## The code

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

comments = ["great class", "boring class", "great teacher", "boring and slow"]
labels = [1, 0, 1, 0]
model = make_pipeline(TfidfVectorizer(), LogisticRegression())
model.fit(comments, labels)
model.predict(["a great course"])[0]  # 1
```

## Check yourself

Move the words of your comment to another order. Does the score change? Why?

<details class="solution"><summary>Solution</summary>

No. The model in the page only counts words, so "good, not bad" and "bad, not good" are the same for it. The full version also
counts pairs of words, which helps a little. To understand order we need Lesson 4.

</details>

```{=html}
<script src="../assets/lab.js" defer></script>
```
