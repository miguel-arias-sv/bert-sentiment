"""Exploratory topics, after Lee, Shin, Yoo, Choi and Kim (2025): LDA against BERTopic, judged by coherence and diversity."""
import re

import numpy as np

STOP_ES = set("""a al algo algunas algunos ante antes como con contra cual cuando de del desde donde durante e el ella ellas ellos en entre
era es esa ese eso esta estan estar estas este esto estos fue ha hace hacer han hasta hay la las le les lo los mas me mi mis mucha mucho
muchos muy nada ni no nos nosotros o os otra otro otros para pero poco por porque pues que quien se sea ser si sin sobre son su sus
tambien tan te tener ti tiene tienen todo todos todas toda tu un una uno unos unas y ya yo cada asi solo bien dar debe deben deberia
deberian puede pueden q x d""".split())


def plain(text):
    """Lower case, no accents: "Enseñanza" and "ensenanza" become the same word."""
    t = str(text).lower().translate(str.maketrans("áéíóúüñ", "aeiouun"))
    return re.sub(r"[^a-z\s]", " ", t)


def vectorizer(stop, min_df=10, vocabulary=None):
    from sklearn.feature_extraction.text import CountVectorizer
    return CountVectorizer(preprocessor=plain, stop_words=sorted(stop), min_df=min_df, vocabulary=vocabulary, token_pattern=r"\b[a-z]{3,}\b")


def diversity(topics, top=25):
    """Share of different words among the top words of all topics: 1 means no word is repeated."""
    words = [w for t in topics for w in t[:top]]
    return len(set(words)) / len(words)


def coherence(topics, texts, top=10):
    """C_v coherence (Röder, Both and Hinneburg, 2015): do the words of a topic appear in the same comments?

    The window of C_v has 110 words, longer than almost every comment here, so each comment counts as one window.
    """
    from sklearn.preprocessing import MultiLabelBinarizer
    from sklearn.metrics.pairwise import cosine_similarity
    topics = [t[:top] for t in topics]
    vocab = sorted({w for t in topics for w in t})
    seen = MultiLabelBinarizer(classes=vocab, sparse_output=True).fit_transform([set(t).intersection(vocab) for t in texts]).astype(float)
    n, eps = len(texts), 1e-12
    joint = (seen.T @ seen).toarray() / n
    alone = joint.diagonal()
    npmi = np.log((joint + eps) / np.outer(alone, alone).clip(eps)) / -np.log(joint + eps)
    where, out = {w: i for i, w in enumerate(vocab)}, []
    for t in topics:
        v = npmi[np.ix_([where[w] for w in t], [where[w] for w in t])]
        out.append(cosine_similarity(v, v.sum(0, keepdims=True)).mean())
    return float(np.mean(out))


def lda(counts, names, k, seed=0, top=25):
    from sklearn.decomposition import LatentDirichletAllocation
    m = LatentDirichletAllocation(k, random_state=seed, learning_method="online", batch_size=1024, max_iter=15, n_jobs=1)
    share = m.fit_transform(counts)
    return [[names[i] for i in np.argsort(-c)[:top]] for c in m.components_], share.argmax(1)


def bertopic(texts, vectors, k, stop, seed=0, top=25, min_size=60, vocabulary=None):
    """Place comments on a map (UMAP), find the crowds (HDBSCAN), name each crowd by its typical words (c-TF-IDF).

    Unless told that the text is not English, BERTopic deletes the letters with accents: "baños" turns into "baos".
    """
    from bertopic import BERTopic
    from hdbscan import HDBSCAN
    from umap import UMAP
    m = BERTopic(language="multilingual", umap_model=UMAP(n_neighbors=15, n_components=5, min_dist=0, metric="cosine", random_state=seed),
                 hdbscan_model=HDBSCAN(min_cluster_size=min_size, min_samples=10, prediction_data=False),
                 vectorizer_model=vectorizer(stop, 1, vocabulary), nr_topics=k + 1 if k else None, top_n_words=top, calculate_probabilities=False)
    label, _ = m.fit_transform(list(texts), vectors)
    label = np.array(label)
    return {t: [w for w, _ in m.get_topic(t) if w] for t in sorted(set(label) - {-1})}, label
