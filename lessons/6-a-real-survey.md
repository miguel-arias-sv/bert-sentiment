---
pagetitle: "Lesson 6 · A real survey"
---

# Lesson 6 · A real survey

::: {.lesson-meta}
Data: Hepting (2023), University of Regina · Live graph: a Canadian survey read by models trained elsewhere
:::

::: {.art}
![](../assets/art/lesson-6.svg){fig-alt="Miguel's cartoon next to a survey form with ratings from one to five"}
:::

**In one sentence.** To read a new survey, a model trained with the same *question* can be as good as one trained in the same *language*.

## Try it: who reads it better?

A professor at the University of Regina, in Canada, shared the feedback forms of their own courses: 385 answers in English, half about what students
like and half about what they would change. Neither model has seen them.

::: {.lab data-lab="survey"}
![Macro F1 of six models on the Regina survey](../figures/6-survey.png)
:::

## What happened

| Macro F1 on the Regina survey | Learned from Peru, in Spanish | Learned from Waterloo, in English |
|---|---|---|
| Counting words | 48.1% | 70.2% |
| Map of meaning | 74.4% | 69.9% |
| BERT | 77.5% | 75.4% |

You would bet on Waterloo: it is also Canadian and also in English. For the word counter, that is right, because it needs the same
words. But for the other two, the model that learned **in Spanish, from Peru** does at least as well.

Our explanation goes back to Lesson 1. Peru and Regina seem to share the *question*: what do you like, and what would you change? Waterloo has the
language, but its label means something else. A student who writes "more examples in class" is answering *what would you change?*, and
that is exactly what the Peruvian comments teach.

This is an idea, not a proof. With 385 answers the intervals are wide, and all of them come from the courses of one instructor.

## Before you use this at your university

- **Read first, count later.** Label 100 of your own comments by hand. It is the only way to know the score *for you*.
- **Never judge one person with it.** At this level, at least one of every five answers is misread. That can be fine to find themes in 5,000 comments. It is
  not fine to evaluate a teacher.
- **Protect who wrote.** In a small class, a sentence can be enough to know the author.
- **A person decides.** The model can sort the pile. Somebody still has to read.

::: {.callout-tip title="The question to ask"}
*Was this model trained with answers to a question like mine?* It may matter as much as the language.
:::

## Check yourself

Your survey asks: "How was your experience this term?" Would you trust the model trained in Peru?

<details class="solution"><summary>Solution</summary>

Not without a test. It learned to separate praise from requests, because people answered two different questions. Yours is one open question, where a
student can tell a story with no request and no praise. Label a hundred answers and measure.

</details>

```{=html}
<script src="../assets/lab.js" defer></script>
```
