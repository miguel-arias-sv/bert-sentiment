"""Three ways to read a comment: count its words, place its meaning on a map, or fine-tune BERT."""
import time

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.pipeline import make_pipeline

BERT = "distilbert-base-multilingual-cased"
EMBEDDER = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def word_counts():
    """TF-IDF on words and word pairs, then logistic regression."""
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, strip_accents="unicode"),
                         LogisticRegression(max_iter=2000))


def scores(y, p):
    """Accuracy, macro F1 (both labels count the same) and area under the ROC curve."""
    y, p = np.asarray(y), np.asarray(p)
    hat = (p >= 0.5).astype(int)
    return {"acc": round(accuracy_score(y, hat), 4), "f1": round(f1_score(y, hat, average="macro"), 4),
            "auc": round(roc_auc_score(y, p), 4)}


def bootstrap(y, p, times=1000, seed=0):
    """95% interval for macro F1: score many resampled copies of the test set."""
    y, hat = np.asarray(y), (np.asarray(p) >= 0.5).astype(int)
    rng = np.random.default_rng(seed)
    f = []
    for _ in range(times):
        i = rng.integers(0, len(y), len(y))
        f.append(f1_score(y[i], hat[i], average="macro"))
    return [round(float(v), 4) for v in np.percentile(f, [2.5, 97.5])]


def embed(texts, name=EMBEDDER):
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(name, device="cpu").encode(list(texts), batch_size=64, normalize_embeddings=True,
                                                          show_progress_bar=False)


class Bert:
    """DistilBERT with a two-label output, trained on our comments."""

    def __init__(self, seed=0, max_len=64):
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        torch.manual_seed(seed)
        self.torch, self.max_len, self.seed = torch, max_len, seed
        self.tok = AutoTokenizer.from_pretrained(BERT)
        self.model = AutoModelForSequenceClassification.from_pretrained(BERT, num_labels=2)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"  # a free GPU in Colab, a normal computer otherwise
        self.model.to(self.device)
        # The dictionary (92 of 135 million numbers) stays as it came, to train faster on a computer without a graphics card.
        self.model.distilbert.embeddings.requires_grad_(False)

    def _batches(self, texts, size, order):
        for i in range(0, len(order), size):
            j = order[i:i + size]
            yield j, self.tok([texts[k] for k in j], truncation=True, max_length=self.max_len, padding=True, return_tensors="pt").to(self.device)

    def fit(self, texts, labels, epochs=2, size=16, lr=5e-5):
        torch, texts = self.torch, list(texts)
        y = torch.tensor(np.asarray(labels)).to(self.device)
        rng = np.random.default_rng(self.seed)
        length = np.array([len(t) for t in texts])
        steps = epochs * -(-len(texts) // size)
        opt = torch.optim.AdamW([p for p in self.model.parameters() if p.requires_grad], lr=lr, weight_decay=0.01)
        warm = max(1, steps // 10)
        plan = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min((s + 1) / warm, max(0.0, (steps - s) / (steps - warm + 1))))
        self.model.train()
        start = time.time()
        for _ in range(epochs):
            order = rng.permutation(len(texts))
            # similar lengths together (less padding), batches in random order
            chunks = [c[np.argsort(length[c])] for c in np.array_split(order, max(1, len(order) // (size * 20)))]
            batches = [c[i:i + size] for c in chunks for i in range(0, len(c), size)]
            for b in rng.permutation(len(batches)):
                j, x = next(self._batches(texts, size, batches[b]))
                loss = self.model(**x, labels=y[j]).loss
                loss.backward()
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
                opt.step(); plan.step(); opt.zero_grad()
        self.seconds = time.time() - start
        return self

    def predict(self, texts, size=64):
        torch, texts = self.torch, list(texts)
        order = np.argsort([len(t) for t in texts])
        out = np.zeros(len(texts))
        self.model.eval()
        with torch.inference_mode():
            for j, x in self._batches(texts, size, order):
                out[j] = self.model(**x).logits.softmax(-1)[:, 1].cpu().numpy()
        return out
