"""Words written by hand for the live graphs."""

# Invented answers for Lesson 1. The label comes from the question, as it seems to in the Peruvian data and in the Regina survey.
LIKE, CHANGE = "What do you like best?", "What would you like to change?"
GUESS = [
    {"text": "The way the professor explains.", "label": 1, "asked": LIKE, "why": "Easy? The same words could answer the other question."},
    {"text": "The library.", "label": 0, "asked": CHANGE, "why": "There is no feeling in the sentence. All the information was in the question."},
    {"text": "More practical classes, please.", "label": 0, "asked": CHANGE, "why": "“More” is a clue: people ask for more when something is missing."},
    {"text": "The teachers.", "label": 1, "asked": LIKE, "why": "Another student may write exactly the same under the other question."},
    {"text": "Nothing, everything is fine.", "label": 0, "asked": CHANGE, "why": "A happy student with a negative label. This is a mistake made by the form, not by the student."},
    {"text": "The group projects and the discussions.", "label": 1, "asked": LIKE, "why": "A list of things, with no opinion word. A model has to learn which things people usually praise."},
]

# Words left out of the model that runs in the page: the university and its campuses, and swear words.
# The whole vocabulary was read to look for names of people; only words in 15 comments or more get in, and no name was found.
HIDDEN_WORDS = set("upn upc san isidro norte lima uw waterloo ass fuck shit sucked sucks".split())
SURVEY_SAY = {
    "es": "It learned in another language and in another country, but from answers to the same two questions. Counting words is lost here: it needs the same words.",
    "en": "Same language, same country, but another kind of label: “I liked this course”. Compare it with the model from Peru.",
}
# Names for the topics of seed 0, given after reading the words and some comments. BERTopic finds the groups; a person names them.
TOPIC_NAMES = {
    "10": dict(zip(map(str, range(10)), ["Teachers and teaching", "Library, labs and online classes", "Schedules and paperwork", "Lifts, green areas and space",
                                         "Cafeteria and toilets", "Wi-Fi", "Comments in CAPITAL LETTERS", "Sports", "Fees", "Safety around the campus"])),
    "20": dict(zip(map(str, range(20)), ["Teachers and teaching", "Library", "University life, a bit of everything", "Schedules", "Degrees and practice", "Wi-Fi", "Service and paperwork",
                                         "Comments in CAPITAL LETTERS", "Buildings and green areas", "Cafeteria", "A small campus, and other complaints", "Online classes", "Toilets and cleaning",
                                         "Sports", "Lifts and air conditioning", "Labs and computers", "Fees going up", "Architecture", "Safety around the campus", "Payments"])),
}
TOPIC_SAY = {
    "coherence": "With 10 topics the two methods are close. When you ask for more topics, the words of LDA get mixed and BERTopic holds better.",
    "diversity": "LDA repeats fewer words. BERTopic cuts the same theme into small pieces, so words like “mejorar” (improve) come back again and again.",
    "match": "BERTopic is closer to people, but both are near 0, and 1 is a perfect match. Neither of them sorts the comments as a person would.",
    "stable": "BERTopic finds very similar groups each time. With LDA, a new run gives you quite different ones.",
}
