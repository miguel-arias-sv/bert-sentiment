---
pagetitle: "Lesson 4 · BERT"
---

# Lesson 4 · BERT

::: {.lesson-meta}
Reading: Devlin and others (2019); Sanh and others (2019); Ribeiro and others (2020) · Live graphs: the race, and difficult sentences
:::

::: {.art}
![](../assets/art/lesson-4.svg){fig-alt="Miguel's cartoon next to a sentence where arcs connect each word with the others"}
:::

**In one sentence.** BERT reads every word together with the words around it, so "not difficult" can mean something different from
"difficult".

## Try it: the race

Give the three models more comments to learn from, and see who is first.

::: {.lab data-lab="race"}
![Macro F1 of three models with 200, 800, 3,200 and 7,000 comments, in Spanish and English](../figures/4-race.png)
:::

## What happened

BERT learned language before seeing our comments. It read Wikipedia in 104 languages, with some words hidden, and had to guess the hidden
words. We take that model and continue the training with our labels. This second part is called **fine-tuning**.

We use DistilBERT, a smaller version that learned by imitating the big one, and we keep its dictionary frozen, so it can be trained on a
normal laptop.

| Macro F1 | Spanish, 200 comments | Spanish, 7,000 | English, 200 | English, 7,000 |
|---|---|---|---|---|
| Counting words | 78.2% | 85.4% | 62.0% | 74.8% |
| Map of meaning | 78.3% | 83.7% | 73.1% | 75.6% |
| BERT | 75.5% | 86.9% | 57.7% | 75.5% |

Each score is the average of three runs, with different comments to learn from each time.

With 200 comments BERT is the **worst** of the three. It has 43 million numbers to adjust, and 200 examples are too few. With 7,000 it is the
best in Spanish, by one point and a half. In English it only **ties** with the map of meaning. Counting words needed seconds. BERT needed between
8 and 14 minutes for each training.

Is a point and a half worth it? It depends. For 100 comments a year, no. For a million, maybe.

A small confession: after the first run we wrote that BERT won in both languages. The other two runs changed the story in English. This is why
we repeat.

## Where does it fail?

One average hides a lot. So we wrote small groups of sentences, each with one difficulty: negation, suggestions, sarcasm, local words.
Ribeiro and others call this kind of test a **checklist**.

::: {.lab data-lab="hard"}
*This graph is live: open the lesson on the website to choose a difficulty and see how each model reads the sentences.*
:::

## A surprise with negation

We expected BERT to win here. Look at these two, from the first run:

| Share of positive | Counting words | Map of meaning | BERT |
|---|---|---|---|
| "I have no complaints about the teachers." | 33% | 76% | 7% |
| "El examen no fue nada difícil." | 35% | 77% | 4% |

Both are good news, and BERT calls them negative, with a lot of confidence. It was not bad luck: the same happened in every other run we checked
(two more in English, one more in Spanish). Reading the words together is not the same as *learning what we
want*. In the Peruvian training, 86% of the comments with the word *no* are negative, so BERT may have taken the short way: "no" means negative. The
map of meaning gets them right.

Be careful with this too: we have only four sentences with negation in each language. They show that BERT **can** fail this way, not how often.

::: {.callout-tip title="The question to ask"}
*Which mistakes would hurt, and did I test exactly those?* Write ten sentences of that type before you trust the average.
:::

## The code

```python
from sentlab import data, models

train, test = data.split(data.peru())        # downloads the comments
sample = data.balanced(train, 800, seed=0)
bert = models.Bert(seed=0).fit(sample.text, sample.label, epochs=4)
models.scores(test.label, bert.predict(test.text))
```

## Check yourself

Your office has 300 labelled comments and one language. Which of the three models would you try first?

<details class="solution"><summary>Solution</summary>

The map of meaning. With 200 comments it was the best in English and tied with counting words in Spanish, and it runs in seconds on any
computer. Count words as well: it is free, and you can read its weights. Leave BERT for the day you have thousands of labels.

</details>

```{=html}
<script src="../assets/lab.js" defer></script>
```
