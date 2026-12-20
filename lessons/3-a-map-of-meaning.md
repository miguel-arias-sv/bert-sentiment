---
pagetitle: "Lesson 3 · A map of meaning"
---

# Lesson 3 · A map of meaning

::: {.lesson-meta}
Reading: Reimers and Gurevych (2019, 2020) · Live graph: the closest sentences
:::

::: {.art}
![](../assets/art/lesson-3.svg){fig-alt="Miguel's cartoon next to a map where words with the same meaning in two languages are neighbours"}
:::

**In one sentence.** Turn each sentence into a point, so that sentences with similar meaning are close, in any language.

## Try it: who is my neighbour?

Choose a sentence. The graph shows the five closest ones and their similarity: 1 means the same place.

::: {.lab data-lab="near"}
![Macro F1 of the word counter and of the map of meaning](../figures/3-map.png)
:::

## What happened

For the word counter of Lesson 2, *boring* and *aburrido* have nothing in common. On this map they are neighbours. Of our 38 invented
sentences, 36 have **their own translation as the closest one**. The other two are the slang ones, "this class is awesome, the prof is
super chill" and "bien chiva la clase, el profe es bien buena onda". Slang is hard, also for machines.

Each point is an **embedding**: a list of 384 numbers. Nobody chose what each number means. A network learned them by reading many pairs
of sentences, and a later version learned to put a translation in the same place as the original. We didn't train it: it came ready,
from Reimers and Gurevych.

Be careful with one thing: close means *about the same thing*, not always *with the same opinion*. "The course was useful" and "the
course was not useful" say the opposite, and their similarity is still 0.51. With "library" it is only 0.28.

## From a map to a prediction

Put the labelled comments on the map and let logistic regression draw a border between positive and negative.

| Macro F1 | 200 comments | 7,000 comments |
|---|---|---|
| Spanish: counting words | 78.2% | 85.4% |
| Spanish: map of meaning | 78.3% | 83.7% |
| English: counting words | 62.0% | 74.8% |
| English: map of meaning | 73.1% | 75.6% |

With **few comments**, the map helps a lot in English: 11 points more. It already knows the language, so it needs fewer examples.
With **many comments**, counting words catches up, and in Spanish it even wins. The map keeps the general meaning and loses small clues,
such as the *en* of Lesson 2.

::: {.callout-tip title="When to use each one"}
A few hundred labelled comments: try the map. Many thousands, in one language: counting words may be enough. Two
languages: wait for Lesson 5.
:::

## Check yourself

Why can a model with a ready-made map learn from 200 comments, if the word counter can't?

<details class="solution"><summary>Solution</summary>

The word counter has to see a word to know it. If *tedious* is not in the 200 comments, it means nothing. On the map, *tedious* is already
next to *boring*, so learning about one teaches something about the other.

</details>

```{=html}
<script src="../assets/lab.js" defer></script>
```
