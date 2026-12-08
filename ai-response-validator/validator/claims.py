"""Claim extraction: sentence split -> clause split -> decontextualize -> opinion filter."""
import re
from .text_utils import split_sentences

VERBS = r"(?:is|are|was|were|has|have|had|can|uses|supports|created|developed|founded|invented|released|built|wrote|written)"
OPINION = re.compile(
    r"\b(i think|i believe|i feel|in my opinion|best|worst|beautiful|amazing|awesome|terrible|"
    r"should|might|perhaps|probably|arguably|better than|favorite|favourite)\b", re.I)
_CLAUSE = re.compile(rf";\s+|,?\s+and\s+(?={VERBS}\b)", re.I)
_SUBJECT = re.compile(rf"^(.*?)\s+{VERBS}\b", re.I)
_PRONOUN = re.compile(r"^(He|She|It|They|This|That)\b")
_ENTITY = re.compile(r"\b([A-Z][\w\-]*(?:\s+[A-Z][\w\-]*)*)")
_SKIP = {"Who", "What", "When", "Where", "Why", "How", "Which", "The", "A", "An", "In", "On", "Is", "Are",
         "Was", "Were", "Did", "Does", "Do", "Can", "He", "She", "It", "They", "This", "That", "However"}


def _entity(text):
    for m in _ENTITY.finditer(text):
        words = [w for w in m.group(1).split() if w not in _SKIP]
        # drop leading skip-words but keep the rest of the entity
        if words:
            return " ".join(words)
    return None


def extract_claims(answer, question=""):
    """Return list of (claim_text, verifiable) tuples."""
    out, last_entity = [], _entity(question or "")
    for sent in split_sentences(answer):
        sent = sent.strip().rstrip(".!?")
        parts = [p.strip() for p in _CLAUSE.split(sent) if p and p.strip()]
        subject = None
        m = _SUBJECT.match(parts[0]) if parts else None
        if m:
            subject = m.group(1)
        for i, part in enumerate(parts):
            if i > 0 and re.match(rf"^{VERBS}\b", part, re.I) and subject:
                part = f"{subject} {part}"
            if _PRONOUN.match(part) and last_entity:
                part = _PRONOUN.sub(last_entity, part, count=1)
            if len(part.split()) < 3:
                continue
            ent = _entity(part)
            if ent:
                last_entity = ent
            out.append((part + ".", not OPINION.search(part)))
    return out
