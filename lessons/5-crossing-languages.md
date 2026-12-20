---
pagetitle: "Lesson 5 · Crossing languages"
---

# Lesson 5 · Crossing languages

::: {.lesson-meta}
Reading: Pires and others (2019); Conneau and others (2020) · Live graph: learn in one language, test in the other
:::

::: {.art}
![](../assets/art/lesson-5.svg){fig-alt="Miguel's cartoon on a bridge between comments in Spanish and comments in English"}
:::

**In one sentence.** A model can carry something from one language to another, but less than you may expect, and the language is only
part of the problem.

## Try it: learn here, test there

A stronger blue means better. The diagonal is easy: same language to learn and to test. Look at the other two.

::: {.lab data-lab="cross"}
![Macro F1 of three models, learned and tested in Spanish and English](../figures/5-cross.png)
:::

## What happened

| Macro F1 with 7,000 comments | Learned Spanish, tested English | Learned English, tested Spanish |
|---|---|---|
| Counting words | 49.4% | 42.2% |
| Map of meaning | 58.3% | 64.8% |
| BERT | 50.0% | 59.9% |

**Counting words** doesn't travel. *Aburrido* is not in an English list. Its score is like tossing a coin, or worse.

**The map of meaning** travels best, because it was trained to put a translation next to the original.

**BERT** knows both languages, but nobody told it that *boring* and *aburrido* must be together. When we fine-tune it in Spanish, it gets better
at Spanish comments and has no reason to keep both languages aligned. In its own language it was first or tied; here it is well behind the map.

## Is it really the language?

Not only. Remember Lesson 1. In Peru, "positive" means *I was answering what I like*. In Waterloo it means *I clicked that I liked the course*.
When we cross, we change four things at once: the language, the country, the type of text and the meaning of the label.

So 58% doesn't say "the map understands 58% of English". It says that all those changes together cost a lot. Lesson 6 has a way to separate them a
little.

::: {.callout-tip title="The question to ask"}
*What else changed, besides the thing I am looking at?* If four things changed, the score can't tell you which one did it.
:::

## Check yourself

How could you find out how much of the fall is due to the language alone?

<details class="solution"><summary>Solution</summary>

Change only the language. Translate the Spanish test into English, with a person checking it, and read it with the model trained in Spanish. Same
students, same labels, same questions. What is lost there is language (plus whatever the translation broke).

</details>

```{=html}
<script src="../assets/lab.js" defer></script>
```
