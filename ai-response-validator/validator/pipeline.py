from . import config
from .claims import extract_claims
from .explain import explain
from .models import ClaimResult, Report, UNVERIFIABLE, INSUFFICIENT
from .scoring import decide, summarize


def validate(question, answer, retriever=None, verifier=None, progress=None):
    if not answer or not answer.strip():
        raise ValueError("Please provide an AI answer to validate.")
    if len(answer) > config.MAX_ANSWER_CHARS:
        raise ValueError(f"Answer too long (max {config.MAX_ANSWER_CHARS} characters).")
    if retriever is None:
        from .retrieval import WikipediaRetriever
        retriever = WikipediaRetriever()
    if verifier is None:
        from .nli import NLIVerifier
        verifier = NLIVerifier()

    claims = extract_claims(answer, question)
    if not claims:
        raise ValueError("No checkable claims were found in the answer.")

    results = []
    for i, (text, verifiable) in enumerate(claims):
        r = ClaimResult(claim=text)
        if not verifiable:
            r.status = UNVERIFIABLE
        else:
            try:
                r.evidence = retriever.retrieve(text)
                for ev in r.evidence:
                    s = verifier.score(ev.text, text)
                    ev.entail, ev.contradict, ev.neutral = s["entailment"], s["contradiction"], s["neutral"]
                r.status, r.confidence = decide(r.evidence)
            except Exception as e:  # network/model failure must not crash the whole report
                r.status = INSUFFICIENT
                r.explanation = f"Could not verify: {e}"
        if not r.explanation:
            explain(r)
        results.append(r)
        if progress:
            progress((i + 1) / len(claims), text)

    support, risk, counts = summarize(results)
    return Report(question, answer, [c.__dict__ | {"evidence": [e.__dict__ for e in c.evidence]} for c in results],
                  support, risk, counts)
