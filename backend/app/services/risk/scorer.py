from app.schemas.contracts import QueryIntel, RiskResult


def score_case(intel: QueryIntel) -> RiskResult:
    """STUB: M4 replaces this with LightGBM, rules and SHAP."""
    return RiskResult(score=0.4, band="medium", top_factors=["stub factor"])
