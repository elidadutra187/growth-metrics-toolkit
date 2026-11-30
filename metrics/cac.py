"""Acquisition costs. Sustainability requires business-specific assumptions."""

from dataclasses import dataclass
from typing import Optional
from ._validation import number, ratio


@dataclass
class CACResult:
    cac: Optional[float]
    total_spend: float
    new_customers: int
    ltv_cac_ratio: Optional[float]
    is_healthy: Optional[bool]
    recommendation: str


def calculate_cac(marketing_spend, sales_spend, new_customers, ltv=None):
    number(marketing_spend, "marketing_spend")
    number(sales_spend, "sales_spend")
    number(new_customers, "new_customers", integer=True)
    if ltv is not None:
        number(ltv, "ltv")
    total = marketing_spend + sales_spend
    cac = total / new_customers if new_customers else None
    comparison = ratio(ltv, cac) if ltv is not None and cac is not None else None
    return CACResult(
        round(cac, 2) if cac is not None else None,
        total,
        new_customers,
        comparison,
        None,
        "Compare aligned periods, contribution margin, retention and attribution; no universal health threshold is applied.",
    )


def calculate_cac_by_channel(channels, ltv=None):
    if not channels:
        return {"error": "No channel data provided"}
    results = []
    names = set()
    for channel in channels:
        name = channel.get("name")
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("Channel names must be unique and nonempty.")
        names.add(name)
        result = calculate_cac(
            channel.get("spend", 0), 0, channel.get("customers", 0), ltv
        )
        results.append(
            {
                "channel": name,
                "spend": result.total_spend,
                "customers": result.new_customers,
                "cac": result.cac,
                "ltv_cac_ratio": result.ltv_cac_ratio,
                "efficiency": None,
            }
        )
    results.sort(
        key=lambda x: (x["cac"] is None, x["cac"] if x["cac"] is not None else 0)
    )
    total = sum(x["spend"] for x in results)
    customers = sum(x["customers"] for x in results)
    comparable = [x for x in results if x["cac"] is not None]
    return {
        "channels": results,
        "blended_cac": ratio(total, customers),
        "total_spend": total,
        "total_customers": customers,
        "most_efficient": comparable[0]["channel"] if comparable else None,
        "least_efficient": comparable[-1]["channel"] if comparable else None,
        "recommendations": [],
    }
