"""Contribution-based CAC recovery, without universal health benchmarks."""

from dataclasses import dataclass
from typing import Optional
from ._validation import number, ratio


@dataclass
class PaybackResult:
    payback_months: Optional[float]
    cac: float
    monthly_revenue: float
    gross_margin: float
    is_healthy: Optional[bool]
    rating: str


def calculate_payback_period(
    cac,
    avg_monthly_revenue,
    gross_margin=1.0,
    include_expansion=False,
    monthly_expansion_rate=0.0,
):
    number(cac, "cac")
    number(avg_monthly_revenue, "avg_monthly_revenue")
    number(gross_margin, "gross_margin", maximum=1)
    number(monthly_expansion_rate, "monthly_expansion_rate")
    contribution = avg_monthly_revenue * gross_margin
    payback = 0 if cac == 0 else cac / contribution if contribution else None
    if cac and include_expansion and monthly_expansion_rate and contribution:
        cumulative = 0
        current = contribution
        payback = None
        for month in range(1, 121):
            if cumulative + current >= cac:
                payback = month - 1 + (cac - cumulative) / current
                break
            cumulative += current
            current *= 1 + monthly_expansion_rate
    return PaybackResult(
        round(payback, 1) if payback is not None else None,
        cac,
        avg_monthly_revenue,
        gross_margin,
        None,
        "not_assessed",
    )


def calculate_cohort_payback(cohort_data, cac, gross_margin=1.0):
    number(cac, "cac")
    number(gross_margin, "gross_margin", maximum=1)
    if not cohort_data:
        return {"error": "No cohort data provided"}
    cumulative = 0
    payback = 0 if cac == 0 else None
    breakdown = []
    for month, revenue in enumerate(cohort_data, 1):
        number(revenue, "revenue")
        contribution = revenue * gross_margin
        if payback is None and contribution and cumulative + contribution >= cac:
            payback = month - 1 + (cac - cumulative) / contribution
        cumulative += contribution
        breakdown.append(
            {
                "month": month,
                "revenue": revenue,
                "contribution": round(contribution, 2),
                "cumulative": round(cumulative, 2),
                "cac_recovered_pct": ratio(cumulative * 100, cac, 1),
            }
        )
    return {
        "payback_months": round(payback, 1) if payback is not None else None,
        "cac": cac,
        "total_recovered": round(cumulative, 2),
        "recovery_rate": ratio(cumulative * 100, cac, 1),
        "months_of_data": len(cohort_data),
        "monthly_breakdown": breakdown,
        "is_recovered": cumulative >= cac,
    }


def calculate_target_cac(target_payback_months, avg_monthly_revenue, gross_margin=1.0):
    number(target_payback_months, "target_payback_months")
    number(avg_monthly_revenue, "avg_monthly_revenue")
    number(gross_margin, "gross_margin", maximum=1)
    return {
        "max_cac": round(target_payback_months * avg_monthly_revenue * gross_margin, 2),
        "target_payback_months": target_payback_months,
        "monthly_revenue": avg_monthly_revenue,
        "gross_margin": gross_margin,
        "monthly_contribution": round(avg_monthly_revenue * gross_margin, 2),
    }
