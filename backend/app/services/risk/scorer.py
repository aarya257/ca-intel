from datetime import datetime, timedelta, timezone
from functools import lru_cache
from itertools import product

import lightgbm as lgb
import numpy as np

from app.schemas.contracts import QueryIntel, RiskResult


# ============================================================
# CONFIGURATION
# ============================================================

IST = timezone(timedelta(hours=5, minutes=30))

BASE = {
    "itr": 10,
    "other": 15,
    "tds": 20,
    "notice": 30
}

CATEGORY = {
    "itr": "ITR filing",
    "other": "Other",
    "tds": "TDS",
    "notice": "Notice"
}


# ============================================================
# LIGHTGBM MODEL TRAINING AND CACHING
# ============================================================

@lru_cache(maxsize=2)
def _model(has_amount: bool):

    """
    Train and cache separate LightGBM models for cases
    with and without financial information.

    Training data uses synthetic, rule-generated labels.
    """

    # Generate feature combinations

    axes = [
        BASE.values(),
        range(4),
        (0, 20, 45)
    ]

    # Include financial information only when available

    if has_amount:
        axes.append((0, 15, 30, 40))

    rows = list(product(*axes))

    # Generate provisional training labels

    labels = [
        min(
            100,
            base + 8 * missing + urgency + sum(amount_points)
        )
        for base, missing, urgency, *amount_points in rows
    ]

    # Convert training features into NumPy array

    X = np.asarray(rows, dtype=float)

    # Create LightGBM dataset

    data = lgb.Dataset(
        X,
        label=labels
    )

    # LightGBM hyperparameters

    params = {
        "objective": "regression",
        "verbosity": -1,
        "num_threads": 1,
        "min_data_in_leaf": 3,
        "seed": 42,
        "force_col_wise": True,
        "monotone_constraints": [1] * len(axes)
    }

    # Train LightGBM model

    model = lgb.train(
        params,
        data,
        num_boost_round=80
    )

    return model


# ============================================================
# MAIN RISK SCORING FUNCTION
# ============================================================

def score_case(intel: QueryIntel) -> RiskResult:

    """
    Calculate case review priority using LightGBM,
    deterministic rules and SHAP explanations.

    Input:
        QueryIntel

    Output:
        RiskResult containing score, band and top_factors.
    """

    reasons = []

    floor = 0
    urgency = 0

    # ========================================================
    # 1. DEADLINE FEATURE AND CRITICAL RULES
    # ========================================================

    if intel.deadline is not None:

        today = datetime.now(IST).date()

        days = (intel.deadline - today).days

        if days <= 7:

            # Overdue deadline

            if days < 0:

                timing = "has passed"
                floor = 90

            # Deadline today

            elif days == 0:

                timing = "is today"
                floor = 85

            # Upcoming deadline

            else:

                timing = (
                    f"is in {days} day"
                    + ("s" if days != 1 else "")
                )

                floor = 75 if days <= 3 else 40

            # Deadline urgency feature

            urgency = 45 if days <= 3 else 20

            action = (
                "Urgent CA review required."
                if days <= 3
                else "Verify the date."
            )

            reasons.append(
                f"Reported deadline {timing}. {action}"
            )

    # Missing notice deadline

    elif intel.category == "notice":

        floor = 40

        reasons.append(
            "Notice deadline unknown. "
            "Check the complete notice."
        )

    # ========================================================
    # 2. MISSING INFORMATION FEATURE
    # ========================================================

    missing = {
        key.strip()
        for key in intel.missing_fields
        if key.strip()
    }

    # Deadline and amount are handled separately

    missing -= {"amount", "deadline"}

    # Validate important notice fields

    for key in ("section", "tax_year"):

        if getattr(intel, key):

            missing.discard(key)

        elif intel.category == "notice":

            missing.add(key)

    # Convert field names into readable text

    details = ", ".join(
        sorted(
            key.replace("_", " ")
            for key in missing
        )
    )

    # ========================================================
    # 3. FEATURE ENGINEERING
    # ========================================================

    row = [
        BASE[intel.category],
        min(len(missing), 3),
        urgency
    ]

    # Human-readable explanations corresponding
    # to each model feature

    facts = [
        f"Case type: {CATEGORY[intel.category]}.",

        (
            f"Please confirm missing details: {details}."
            if missing
            else None
        ),

        None
    ]

    # ========================================================
    # 4. FINANCIAL AMOUNT FEATURE
    # ========================================================

    amount = intel.amount

    # Check whether valid financial information exists

    has_amount = (
        amount is not None
        and amount.is_finite()
        and amount >= 0
    )

    if has_amount:

        # Calculate financial risk tier

        if amount >= 500000:

            tier = 40

        elif amount >= 100000:

            tier = 30

        elif amount >= 50000:

            tier = 15

        else:

            tier = 0

        # Include amount feature in the model

        row.append(tier)

        # Human-readable financial explanations

        amount_factors = {

            40: (
                "Reported amount is at least "
                "INR 5,00,000."
            ),

            30: (
                "Reported amount is at least INR 1,00,000 "
                "and below INR 5,00,000."
            ),

            15: (
                "Reported amount is at least INR 50,000 "
                "and below INR 1,00,000."
            ),

            0: (
                "Reported amount is below INR 50,000."
            )
        }

        facts.append(amount_factors[tier])

    # Invalid amount handling

    elif amount is not None:

        floor = max(floor, 40)

        reasons.append(
            "Check the invalid amount. "
            "Financial exposure was excluded."
        )

    # Missing amount handling

    elif (
        intel.category == "notice"
        or "amount" in intel.missing_fields
    ):

        reasons.append(
            "Amount unavailable. "
            "Financial exposure was excluded from scoring."
        )

    # ========================================================
    # 5. LOAD APPROPRIATE LIGHTGBM MODEL
    # ========================================================

    model = _model(has_amount)

    input_data = np.asarray(
        [row],
        dtype=float
    )

    # ========================================================
    # 6. LIGHTGBM PREDICTION WITH TREE SHAP
    # ========================================================

    values = model.predict(
        input_data,
        pred_contrib=True,
        num_threads=1
    )[0]

    # SHAP contributions plus the expected value
    # give the LightGBM regression prediction

    prediction = float(values.sum())

    # ========================================================
    # 7. HYBRID RISK SCORE CALCULATION
    # ========================================================

    # Preserve critical deadline priority.
    # Restrict the final score between 0 and 100.

    points = max(
        floor,
        min(100, round(prediction))
    )

    # ========================================================
    # 8. SHAP-BASED HUMAN-READABLE EXPLANATIONS
    # ========================================================

    # Exclude the final SHAP bias value.
    # Rank features by absolute SHAP contribution.

    important_features = np.argsort(
        -np.abs(values[:-1])
    )

    # Return understandable explanations instead
    # of displaying raw SHAP numerical values.

    for i in important_features:

        if i != 0 and facts[i]:

            reasons.append(facts[i])

        if len(reasons) >= 3:

            break

    # Provide a default explanation when no
    # additional risk factors are present.

    if not reasons:

        reasons.append(facts[0])

    # ========================================================
    # 9. RISK BAND CLASSIFICATION
    # ========================================================

    if points >= 70:

        band = "high"

    elif points >= 40:

        band = "medium"

    else:

        band = "low"

    # ========================================================
    # 10. RETURN SHARED PYDANTIC CONTRACT
    # ========================================================

    return RiskResult(
        score=points / 100,
        band=band,
        top_factors=reasons
    )