---
pagetitle: "Lesson 7 · Topics with BERTopic (exploratory)"
---

# Lesson 7 · Topics with BERTopic

::: {.lesson-meta}
Exploratory · Reading: Lee, Shin, Yoo, Choi and Kim (2025); Grootendorst (2022) · Live graphs: the map of topics, and four ways to doubt it
:::

::: {.art}
![](../assets/art/lesson-7.svg){fig-alt="Miguel's cartoon next to groups of dots, each group with a possible name"}
:::

**In one sentence.** Let the computer group comments that nobody labelled, and treat the groups as ideas to check, not as answers.

::: {.callout-warning title="This lesson is exploratory"}
In the other lessons we could count mistakes, because each comment had a label. Here there is no right answer. Change one setting and you
get other topics. Use this to find questions, not to prove something.
:::

## Try it: a map of topics

Each dot is a real comment from Peru, without its text. Choose a topic or touch the map.

::: {.lab data-lab="topics"}
![Map of 3,000 comments coloured by topic, each topic with a possible name](../figures/7-topics.png)
:::

## What happened

BERTopic, by Maarten Grootendorst, works in four steps:

1. **Embeddings.** Each comment becomes a point on the map of Lesson 3.
2. **UMAP** makes the map smaller, keeping neighbours together.
3. **HDBSCAN** looks for crowds. Comments far from every crowd stay without a topic: here, between 28% and 30% of them.
4. **c-TF-IDF** finds the typical words of each crowd, with the idea of Lesson 2.

Then **a person gives the names**. The names on the map are ours, after reading the words and some comments.

## The topic that was not a topic

Choose "Comments in CAPITAL LETTERS". Its words are *profesores, biblioteca, alumnos, calidad*: a bit of everything. The list didn't make
sense to us, so we read some comments, and the answer was easy to see. **97% of the 418 comments were written in capital letters.**
The model put them together for how they look, not for what they say.

We put everything in lower case and tried again. That group disappeared, and a new one came out: students who call and nobody answers the
phone.

There was a second trap before that one. BERTopic expects English, and unless you tell it otherwise it deletes the letters with accents.
*Baños* (toilets) became *baos*. No error message, only strange words. In Spanish, write `BERTopic(language="multilingual")`.

::: {.callout-tip title="The question to ask"}
*Did somebody read the comments of each topic?* The list of words is a summary. Both traps were invisible in the scores and easy to see in
the text.
:::

## Is it better than the old method?

LDA, from 2003, is the classic way to find topics: it only counts words. Lee, Shin, Yoo, Choi and Kim (2025) compared it with BERTopic on
research about students' gaze, using coherence and diversity, and BERTopic won both. We follow their idea with 12,000 comments, and add two
more questions. Each number is the average of three runs.

::: {.lab data-lab="quality"}
![Coherence, diversity, match with people and stability of LDA and BERTopic](../figures/7-quality.png)
:::

| | LDA: 10 / 20 / 40 topics | BERTopic: 10 / 20 / 40 topics |
|---|---|---|
| **Coherence**: do the words of a topic belong together? | 0.52 / 0.50 / 0.41 | 0.51 / 0.55 / 0.52 |
| **Diversity**: are the topics different from each other? | 0.75 / 0.74 / 0.78 | 0.68 / 0.62 / 0.50 |
| **Match with people**: do the groups look like the ones people made? | 0.13 / 0.12 / 0.11 | 0.15 / 0.18 / 0.20 |
| **Stability**: does a new run find the same groups? | 0.26 / 0.14 / 0.17 | 0.71 / 0.64 / 0.93 |

Here the winner is not so clear. BERTopic is much **more stable**, and its words stay together when you ask for many topics. But LDA has
**more diversity**, the opposite of what Lee and others found. They studied summaries of research papers; we have short comments about one
university, where the same words come back all the time. The same tool can behave differently on different texts.

And look at the match with people. 0 is what you get by chance and 1 is a perfect match. Both are near 0. The people who classified these
comments used boxes such as *Docentes* or *Infraestructura del campus*; BERTopic prefers concrete things, like the toilets or the Wi-Fi.
Neither is wrong. They are different ways of cutting the same cake.

## The code

```python
from bertopic import BERTopic

model = BERTopic(language="multilingual")
topics, _ = model.fit_transform(comments)   # a list with a few thousand texts
model.get_topic_info()                      # then read the comments of each topic
```

## Check yourself

Your report says: "BERTopic discovered that the university has 20 problems." What is wrong with this sentence?

<details class="solution"><summary>Solution</summary>

Three things. We asked for about 20, so 20 is our choice. A topic is not a problem: one of ours is made of people praising their teachers, and
another of people who write in capitals. And BERTopic finds groups; a person decided what they mean. Better: "We explored the comments with
BERTopic. Several groups are about facilities, such as the toilets and the Wi-Fi, and we read them to understand why."

</details>

```{=html}
<script src="../assets/lab.js" defer></script>
```
