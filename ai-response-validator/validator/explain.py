from .models import SUPPORTED, CONTRADICTED, INSUFFICIENT, UNVERIFIABLE
from .text_utils import best_sentence


def explain(result):
    """Template-based explanations (deliberately not auto-rewriting claims)."""
    ev = max(result.evidence, key=lambda e: max(e.entail, e.contradict), default=None) if result.evidence else None
    if result.status == UNVERIFIABLE:
        result.explanation = "Looks like an opinion or subjective statement, so it is excluded from the score."
    elif result.status == SUPPORTED and ev:
        result.explanation = f"Supported by '{ev.title}' (entailment {ev.entail:.0%})."
    elif result.status == CONTRADICTED and ev:
        snippet = best_sentence(ev.text, result.claim)
        result.explanation = f"Contradicted by '{ev.title}' (contradiction {ev.contradict:.0%})."
        result.suggestion = f"Evidence indicates: \"{snippet}\" (source: {ev.url})"
    elif result.status == INSUFFICIENT:
        result.explanation = ("No retrieved passage clearly confirmed or contradicted this claim."
                              if result.evidence else "No evidence was retrieved for this claim.")
    return result
