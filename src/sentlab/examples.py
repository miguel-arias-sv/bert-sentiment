"""Sentences invented for this project, in English and Spanish. They are not from any student.

kind: what makes the sentence easy or hard. label: 1 positive, 0 negative, None when people would not agree.
"""
PAIRS = [
    ("plain", 1, "The professor explains very well and the classes are interesting.", "El profesor explica muy bien y las clases son interesantes."),
    ("plain", 1, "I really enjoyed this course, I learned a lot.", "Me gustó mucho este curso, aprendí bastante."),
    ("plain", 0, "The classes are boring and the professor is always late.", "Las clases son aburridas y el profesor siempre llega tarde."),
    ("plain", 0, "Terrible organization, nobody answers the emails.", "Pésima organización, nadie contesta los correos."),
    ("negation", 1, "I have no complaints about the teachers.", "No tengo ninguna queja de los docentes."),
    ("negation", 1, "The exam was not difficult at all.", "El examen no fue nada difícil."),
    ("negation", 0, "The course was not useful.", "El curso no fue útil."),
    ("negation", 0, "I would not recommend this class to anyone.", "No le recomendaría esta clase a nadie."),
    ("suggestion", 0, "More computers in the library.", "Más computadoras en la biblioteca."),
    ("suggestion", 0, "The schedule should be published earlier.", "El horario debería publicarse antes."),
    ("suggestion", 0, "It needs more practice and less theory.", "Hace falta más práctica y menos teoría."),
    ("no feeling", None, "The library and the laboratories.", "La biblioteca y los laboratorios."),
    ("no feeling", None, "The teaching.", "La enseñanza."),
    ("mixed", None, "Great professor, but the exams are unfair.", "Excelente profesor, pero los exámenes son injustos."),
    ("mixed", None, "Hard course, but worth it.", "Un curso difícil, pero vale la pena."),
    ("sarcasm", 0, "Wonderful, another three-hour class to read slides aloud.", "Qué maravilla, otra clase de tres horas para leer diapositivas."),
    ("sarcasm", 0, "Congratulations, you made statistics even more confusing.", "Felicidades, lograron que la estadística fuera más confusa."),
    ("local words", 1, "This class is awesome, the prof is super chill.", "Bien chiva la clase, el profe es bien buena onda."),
    ("local words", 0, "What a drag, this course is a total snoozefest.", "Qué paja más grande esta clase, solo da sueño."),
]


def sentences():
    """One dictionary per sentence, English and Spanish together."""
    return [{"pair": i, "kind": k, "label": y, "lang": lang, "text": t}
            for i, (k, y, en, es) in enumerate(PAIRS) for lang, t in (("en", en), ("es", es))]
