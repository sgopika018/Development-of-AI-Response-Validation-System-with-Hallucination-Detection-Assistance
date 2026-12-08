from validator.models import ClaimResult, Evidence, SUPPORTED, CONTRADICTED, UNVERIFIABLE, INSUFFICIENT
from validator.scoring import decide, summarize


def ev(e, c):
    return Evidence("t", "u", "x", entail=e, contradict=c)


def test_weak_entailment_cannot_override_strong_contradiction():
    assert decide([ev(0.75, 0.0), ev(0.0, 0.99)])[0] == CONTRADICTED  # strong contradiction wins
    assert decide([ev(0.80, 0.0), ev(0.0, 0.85)])[0] == INSUFFICIENT  # too close -> no verdict


def test_clear_verdicts():
    assert decide([ev(0.95, 0.02)])[0] == SUPPORTED
    assert decide([ev(0.05, 0.95)])[0] == CONTRADICTED
    assert decide([])[0] == INSUFFICIENT


def test_summary_excludes_unverifiable():
    rs = [ClaimResult("a", SUPPORTED), ClaimResult("b", UNVERIFIABLE)]
    score, risk, _ = summarize(rs)
    assert score == 100.0 and risk == "Low"
