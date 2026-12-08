from validator.claims import extract_claims
from validator.models import Evidence, SUPPORTED, CONTRADICTED, INSUFFICIENT, UNVERIFIABLE
from validator.pipeline import validate


def test_splits_sentences_and_compound_claims():
    c = [t for t, _ in extract_claims("Python was created by Guido van Rossum and is dynamically typed. It is popular.",
                                       "Who created Python?")]
    assert "Python was created by Guido van Rossum." in c
    assert "Python is dynamically typed." in c
    assert "Python is popular." in c  # pronoun resolved


def test_opinion_flagged_unverifiable():
    (text, ok), = extract_claims("Python is the best language ever.")
    assert ok is False


class FakeRetriever:
    def retrieve(self, claim):
        return [Evidence("Python", "http://x", "Python was created by Guido van Rossum.")]


class FakeNLI:
    def score(self, premise, hyp):
        if "Gosling" in hyp:
            return {"entailment": 0.02, "contradiction": 0.95, "neutral": 0.03}
        if "Guido" in hyp:
            return {"entailment": 0.97, "contradiction": 0.01, "neutral": 0.02}
        return {"entailment": 0.3, "contradiction": 0.3, "neutral": 0.4}


def test_end_to_end_labels_and_scores():
    rep = validate("Who made Python?", "Python was created by Guido van Rossum. Python was created by James Gosling. "
                   "Python has many users today.", FakeRetriever(), FakeNLI())
    st = [c["status"] for c in rep.claims]
    assert st == [SUPPORTED, CONTRADICTED, INSUFFICIENT]
    assert rep.risk == "High" and rep.claims[1]["suggestion"]


def test_empty_answer_rejected():
    import pytest
    with pytest.raises(ValueError):
        validate("q", "  ", FakeRetriever(), FakeNLI())
