import re

STOP = set("""a an the of in on at to for from by with and or but is are was were be been being has have had
do does did it its this that these those as he she they his her their i you we who what when where why how
which not no yes than then so such""".split())

_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(\[])")


def tokens(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP and len(w) > 1}


def split_sentences(text):
    text = re.sub(r"\s+", " ", text.strip())
    return [s.strip() for s in _SENT.split(text) if s.strip()]


def overlap(claim, passage):
    c = tokens(claim)
    return len(c & tokens(passage)) / len(c) if c else 0.0


def best_sentence(text, claim):
    sents = split_sentences(text) or [text]
    return max(sents, key=lambda s: overlap(claim, s))
