---
pagetitle: "Lesson 1 · What a label means"
---

# Lesson 1 · What a label means

::: {.lesson-meta}
Reading: Pineda-Briseño and others (2026); Gururangan and others (2018) · Live graph: guess the label
:::

::: {.art}
![](../assets/art/lesson-1.svg){fig-alt="Miguel's cartoon next to a survey form with two questions: what did you like, and what would you change"}
:::

**In one sentence.** Before asking a computer if a comment is positive or negative, ask who decided that, and how.

## Try it: guess the label

Read the answer and choose. Then see which question the student was answering. (We invented these answers, but real ones look a lot
like them.)

::: {.lab data-lab="guess"}
![Two questions on a survey form, each with an answer](../assets/art/lesson-1.svg)
:::

## What happened

Many answers have **no feeling in them**. "The library" is not happy and not sad. It becomes positive or negative because of the
question that came before it.

Surveys often work like this. One box asks what is good, another asks what to improve, and later somebody writes "positive" and
"negative" in a table. The form from the University of Regina has exactly those two questions. The labels from Peru look the same
to us, although the authors say that teachers of the university did the labelling:

- **965 comments begin with "más" (more), and 88% of them are negative.** Asking for more is a polite way to say that
  something is missing.
- **121 texts appear under both labels**, with the same words.
- **904 comments** are filed as positive *and* negative, because they talk about two things.

So our models will not learn feelings. They will learn **what students write when they praise and when they ask for changes**. That is
useful, as long as we call it by its name.

::: {.callout-tip title="The question to ask"}
*Who wrote the label, and what did they see when they wrote it?* If they saw more than the model sees, the model can't
reach 100%, and it is not the model's fault.
:::

## Why we keep the question

A label that comes from the form is cheap and honest: the student chose the box. But the form also makes mistakes. A happy student who
writes "nothing, everything is fine" under *what would you change?* gets a negative label. Researchers call this kind of trace an
**annotation artifact**: a pattern that comes from how the data was made, not from what people mean.

## Check yourself

A hotel asks "What can we do better?" and trains a model with the answers, all labelled as negative. Then it uses the model on
social media. What can go wrong?

<details class="solution"><summary>Solution</summary>

The model learned how people *suggest*, not how people complain. A furious comment on social media doesn't look like a polite
suggestion in a form, so the model can miss it. Test it first with labelled comments from social media.

</details>

```{=html}
<script src="../assets/lab.js" defer></script>
```
