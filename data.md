---
pagetitle: "The data: open comments from Peru and Canada"
---

# The data: open comments from Peru and Canada

Three open datasets, all about education, all written by real students.

| | Peru | University of Waterloo | University of Regina |
|---|---|---|---|
| What it is | Satisfaction surveys of a private university | Course reviews from [UW Flow](https://uwflow.com) | A feedback form used in four computer science courses |
| Language | Spanish | English | English |
| Shared by | [Pineda-Briseño and Oblitas Cruz (2026)](https://doi.org/10.5281/zenodo.23906132) | [Susevski (2022)](https://www.kaggle.com/datasets/anthonysusevski/course-reviews-university-of-waterloo) | [Hepting (2023)](https://doi.org/10.5683/SP3/P7W0NN) |
| Licence | CC BY 4.0 | CC0, as declared by the person who uploaded it | CC BY-SA 4.0 |
| In the file | 41,874 different comments | 14,838 reviews | 263 forms |
| After cleaning | 39,770 | 14,363 | 385 answers |
| Positive means | filed as *Positivo* | the student liked the course | an answer to "What do you like best about this course?" |
| Negative means | filed as *Negativo* | the student did not like the course | an answer to "What would you like to change about this course?" |

## What we changed

- **One label per comment.** In Peru, 904 comments are filed as positive and negative at the same time, because they talk about two
  things. We left them out.
- **No copies.** We kept one copy of each repeated text, and dropped texts that appear with both labels.
- **Nothing shared between training and test.** In Waterloo, all the reviews of a course go to the same side. The test has 3,000
  comments from Peru and 2,916 from Waterloo.

## Privacy

**No student comment is in this repository or on this website.** The scripts download each dataset from its authors to your own
computer. The sentences you read in the lessons were invented for this project. The authors of the Peruvian data replaced the names
they found with marks such as `[PERSON]`; a text written freely can still say more than its author wanted, so please never try to
find out who wrote something.

## Limits

- **The labels are not feelings.** They say which question a student was answering, or whether they ticked "liked". Lesson 1 is about this.
- **Waterloo is not a survey.** People who write reviews choose to do it, and that is a different group from a whole class.
- **Language and place change together.** Peru and Waterloo differ in country, language, type of text and meaning of the label. When a
  model fails from one to the other, we can't say which of the four is to blame.
- **The survey from Regina is small** and comes from the courses of one instructor, who shared the evaluations of their own teaching.
