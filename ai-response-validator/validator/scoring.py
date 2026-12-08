from collections import Counter
from . import config
from .models import STATUSES, SUPPORTED, CONTRADICTED, INSUFFICIENT, UNVERIFIABLE


def decide(evidence, cfg=config):
    """Compare best entailment vs best contradiction across passages, with a margin."""
    if not evidence:
        return INSUFFICIENT, 0.0
    ent = max(e.entail for e in evidence)
    con = max(e.contradict for e in evidence)
    if ent >= cfg.ENTAIL_T and ent - con >= cfg.MARGIN:
        return SUPPORTED, ent
    if con >= cfg.CONTRA_T and con - ent >= cfg.MARGIN:
        return CONTRADICTED, con
    return INSUFFICIENT, max(0.0, 1.0 - max(ent, con))


def summarize(results):
    """Return (support_score %, risk label, counts). Unverifiable claims are excluded from the score."""
    counts = {s: 0 for s in STATUSES}
    counts.update(Counter(r.status for r in results))
    verifiable = len(results) - counts[UNVERIFIABLE]
    if verifiable == 0:
        return 0.0, "Unknown", counts
    support = counts[SUPPORTED] / verifiable * 100
    if counts[CONTRADICTED] > 0 or support < 50:
        risk = "High"
    elif counts[INSUFFICIENT] / verifiable >= 0.3 or support < 80:
        risk = "Medium"
    else:
        risk = "Low"
    return round(support, 1), risk, counts
