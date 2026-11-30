"""Attributed revenue ratios and contribution after explicitly included costs."""

from dataclasses import dataclass
from typing import Optional
from ._validation import number, ratio


@dataclass
class ROASResult:
    roas: Optional[float]
    revenue: float
    ad_spend: float
    profit: Optional[float]
    margin_adjusted_roas: Optional[float]
    is_profitable: Optional[bool]
    break_even_roas: Optional[float]


def calculate_roas(revenue, ad_spend, gross_margin=None, fixed_costs=0):
    number(revenue, "revenue")
    number(ad_spend, "ad_spend")
    number(fixed_costs, "fixed_costs")
    if gross_margin is not None:
        number(gross_margin, "gross_margin", maximum=1)
    contribution = (
        revenue * gross_margin - ad_spend - fixed_costs
        if gross_margin is not None
        else None
    )
    adjusted = (
        ratio(revenue * gross_margin, ad_spend) if gross_margin is not None else None
    )
    breakeven = (
        (1 + fixed_costs / ad_spend) / gross_margin
        if ad_spend and gross_margin
        else None
    )
    return ROASResult(
        ratio(revenue, ad_spend),
        revenue,
        ad_spend,
        round(contribution, 2) if contribution is not None else None,
        adjusted,
        contribution > 0 if contribution is not None else None,
        round(breakeven, 2) if breakeven is not None else None,
    )


def calculate_blended_roas(channels, gross_margin=None):
    if not channels:
        return {"error": "No channel data provided"}
    results = []
    for channel in channels:
        r = calculate_roas(
            channel.get("revenue", 0), channel.get("spend", 0), gross_margin
        )
        results.append(
            {
                "channel": channel.get("name", "Unknown"),
                "revenue": r.revenue,
                "spend": r.ad_spend,
                "roas": r.roas,
                "net_roas": r.margin_adjusted_roas,
            }
        )
    revenue = sum(x["revenue"] for x in results)
    spend = sum(x["spend"] for x in results)
    for x in results:
        x["share_of_spend"] = ratio(x["spend"] * 100, spend, 1)
        x["share_of_revenue"] = ratio(x["revenue"] * 100, revenue, 1)
    results.sort(
        key=lambda x: (x["roas"] is None, -x["roas"] if x["roas"] is not None else 0)
    )
    comparable = [x for x in results if x["roas"] is not None]
    return {
        "blended_roas": ratio(revenue, spend),
        "total_revenue": revenue,
        "total_spend": spend,
        "total_profit": calculate_roas(revenue, spend, gross_margin).profit,
        "channels": results,
        "best_performer": comparable[0]["channel"] if comparable else None,
        "worst_performer": comparable[-1]["channel"] if comparable else None,
        "efficiency_opportunity": None,
    }


def calculate_target_roas(target_profit, gross_margin, ad_spend, fixed_costs=0):
    number(target_profit, "target_profit")
    number(gross_margin, "gross_margin", maximum=1)
    number(ad_spend, "ad_spend")
    number(fixed_costs, "fixed_costs")
    required = (
        (target_profit + ad_spend + fixed_costs) / gross_margin
        if gross_margin
        else None
    )
    return {
        "target_roas": ratio(required, ad_spend) if required is not None else None,
        "required_revenue": round(required, 2) if required is not None else None,
        "ad_spend": ad_spend,
        "expected_profit": target_profit,
        "gross_margin": gross_margin,
        "break_even_roas": calculate_roas(
            0, ad_spend, gross_margin, fixed_costs
        ).break_even_roas,
    }
