from dataclasses import dataclass, field, asdict
from datetime import datetime

SUPPORTED = "Supported"
CONTRADICTED = "Contradicted"
INSUFFICIENT = "Insufficient Evidence"
UNVERIFIABLE = "Unverifiable"
STATUSES = [SUPPORTED, CONTRADICTED, INSUFFICIENT, UNVERIFIABLE]


@dataclass
class Evidence:
    title: str
    url: str
    text: str
    similarity: float = 0.0
    entail: float = 0.0
    contradict: float = 0.0
    neutral: float = 0.0


@dataclass
class ClaimResult:
    claim: str
    status: str = INSUFFICIENT
    confidence: float = 0.0
    explanation: str = ""
    suggestion: str = ""
    evidence: list = field(default_factory=list)


@dataclass
class Report:
    question: str
    answer: str
    claims: list
    support_score: float
    risk: str
    counts: dict
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def to_dict(self):
        return asdict(self)
