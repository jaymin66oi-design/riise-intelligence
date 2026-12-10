"""Never fabricate unavailable signals. Coverage and provenance are mandatory."""
from dataclasses import dataclass
from .config import WEIGHTS

@dataclass
class ScoreResult:
    score: float | None
    coverage: float
    decision: str
    missing: list[str]
    breakdown: dict


def combine(scores: dict[str, float | None], min_coverage=.65) -> ScoreResult:
    unknown = [name for name in WEIGHTS if scores.get(name) is None]
    known = {name:float(scores[name]) for name in WEIGHTS if scores.get(name) is not None}
    for value in known.values():
        if not 0 <= value <= 100:
            raise ValueError('All component scores must be within [0,100]')
    coverage = round(sum(WEIGHTS[n] for n in known), 4)
    score = round(sum(WEIGHTS[n]*v for n,v in known.items())/coverage, 2) if coverage else None
    if coverage < min_coverage or scores.get('fundamentals') is None or scores.get('entry') is None:
        decision = 'INSUFFICIENT_EVIDENCE'
    elif scores.get('fundamentals',0) < 70 or scores.get('entry',0) < 75:
        decision = 'WAIT_OR_REJECT'
    elif score is not None and score >= 80:
        decision = 'RESEARCH_CANDIDATE'
    else:
        decision = 'WATCHLIST'
    return ScoreResult(score, coverage, decision, unknown, known)


def company_quality(snapshot):
    """Tiny sector-agnostic demo heuristic, NOT an institutional valuation model."""
    fields = ['revenueGrowth','earningsGrowth','freeCashflow','profitMargins']
    if any(snapshot.get(x) is None for x in fields):
        return None
    checks = [snapshot['revenueGrowth'] > .10, snapshot['earningsGrowth'] > .10,
              snapshot['freeCashflow'] > 0, snapshot['profitMargins'] > .08]
    return 100 * sum(checks)/4


def valuation_quality(snapshot):
    pe=snapshot.get('forwardPE')
    if pe is None or not isinstance(pe,(float,int)) or pe <= 0:
        return None
    # Deliberately NO score: sector-aware peer history is essential.
    return None
