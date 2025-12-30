from typing import Literal
from app.schemas.finding import Finding

RiskLevel = Literal["low", "medium", "high"]

def apply_rules(finding: Finding) -> RiskLevel:
    """
    Deterministic legal risk rules.
    NEVER lowers risk, only maintains or increases it.
    """

    # Default
    risk: RiskLevel = finding.risk_level

    # Rule 1: Appeals are always high risk
    if finding.action_type == "appeal":
        return "high"

    # Rule 2: Very short deadlines are high risk
    if finding.deadline_type == "relative":
        if isinstance(finding.deadline_value, int):
            if finding.deadline_value <= 5:
                return "high"
            elif finding.deadline_value <= 10:
                risk = max(risk, "medium", key=_risk_weight)

    return risk


def _risk_weight(level: RiskLevel) -> int:
    return {
        "low": 1,
        "medium": 2,
        "high": 3
    }[level]
