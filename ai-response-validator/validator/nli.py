"""NLI verifier built on a Hugging Face MNLI-style model (loaded lazily)."""
from . import config


class NLIVerifier:
    def __init__(self, model_name=None):
        self.model_name = model_name or config.NLI_MODEL
        self._pipe = None

    def _load(self):
        if self._pipe is None:
            from transformers import pipeline
            self._pipe = pipeline("text-classification", model=self.model_name, top_k=None)
        return self._pipe

    def score(self, premise, hypothesis):
        """Return {'entailment','contradiction','neutral'} probabilities."""
        out = self._load()({"text": premise, "text_pair": hypothesis}, truncation=True, max_length=512)
        if out and isinstance(out[0], list):
            out = out[0]
        probs = {"entailment": 0.0, "contradiction": 0.0, "neutral": 0.0}
        for item in out:
            label = item["label"].lower()
            for k in probs:
                if label.startswith(k[:5]):
                    probs[k] = float(item["score"])
        return probs
