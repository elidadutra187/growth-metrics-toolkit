"""Sequential-cohort funnels and Wilson intervals for binomial observations."""

import math
from statistics import NormalDist
from ._validation import number, ratio


def calculate_conversion_rate(conversions, visitors, confidence_level=0.95):
    number(visitors, "visitors", integer=True)
    number(conversions, "conversions", integer=True, maximum=visitors)
    number(confidence_level, "confidence_level", positive=True)
    if confidence_level >= 1:
        raise ValueError("confidence_level must be between zero and one.")
    if not visitors:
        return {
            "conversion_rate": None,
            "conversions": conversions,
            "visitors": visitors,
            "confidence_interval": None,
        }
    rate = conversions / visitors
    z = NormalDist().inv_cdf((1 + confidence_level) / 2)
    denominator = 1 + z * z / visitors
    center = (rate + z * z / (2 * visitors)) / denominator
    spread = (
        z
        * math.sqrt((rate * (1 - rate) + z * z / (4 * visitors)) / visitors)
        / denominator
    )
    return {
        "conversion_rate": round(rate * 100, 2),
        "conversions": conversions,
        "visitors": visitors,
        "confidence_interval": {
            "lower": round(max(0, center - spread) * 100, 2),
            "upper": round(min(1, center + spread) * 100, 2),
            "confidence_level": confidence_level,
        },
    }


def analyze_funnel(stages, name_field="name", count_field="count"):
    if not stages or len(stages) < 2:
        return {"error": "Need at least 2 stages for funnel analysis"}
    processed = []
    names = set()
    first = number(stages[0][count_field], "count", integer=True)
    for i, stage in enumerate(stages):
        name = stage[name_field]
        count = number(stage[count_field], "count", integer=True)
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("Stage names must be unique and nonempty.")
        names.add(name)
        previous = stages[i - 1][count_field] if i else first
        if count > previous:
            raise ValueError("Sequential funnel counts cannot increase.")
        rate = count / previous if previous else None
        processed.append(
            {
                "stage": name,
                "count": count,
                "overall_conversion": ratio(count * 100, first),
                "stage_conversion": round(rate * 100, 2) if rate is not None else None,
                "drop_off_rate": round((1 - rate) * 100, 2)
                if rate is not None
                else None,
                "lost": previous - count if i else 0,
            }
        )
    worst = max(
        processed[1:],
        key=lambda x: x["drop_off_rate"] if x["drop_off_rate"] is not None else -1,
    )
    downstream = stages[-1][count_field] / worst["count"] if worst["count"] else None
    improvement = worst["lost"] * 0.2 * downstream if downstream is not None else None
    return {
        "stages": processed,
        "total_stages": len(stages),
        "top_of_funnel": first,
        "bottom_of_funnel": processed[-1]["count"],
        "overall_conversion": processed[-1]["overall_conversion"],
        "biggest_drop_off": {
            "stage": worst["stage"],
            "drop_off_rate": worst["drop_off_rate"],
            "lost_count": worst["lost"],
        },
        "optimization_opportunity": {
            "target_stage": worst["stage"],
            "potential_additional_conversions": round(improvement)
            if improvement is not None
            else None,
            "potential_lift_percent": ratio(
                improvement * 100, processed[-1]["count"], 1
            )
            if improvement is not None
            else None,
            "assumption": "Illustrative recovery of 20% of lost entrants; unchanged downstream conversion, not a causal forecast.",
            "recommendation": "Test the hypothesis using aligned cohorts before making a business decision.",
        },
    }


def compare_funnels(funnel_a, funnel_b, labels=("A", "B")):
    if len(labels) != 2 or labels[0] == labels[1]:
        raise ValueError("Two distinct labels required.")
    a = analyze_funnel(funnel_a)
    b = analyze_funnel(funnel_b)
    if "error" in a or "error" in b:
        return {"error": "Invalid funnel data"}
    if [x["name"] for x in funnel_a] != [x["name"] for x in funnel_b]:
        raise ValueError("Funnel stages must align.")
    raw_a = (
        funnel_a[-1]["count"] / funnel_a[0]["count"] if funnel_a[0]["count"] else None
    )
    raw_b = (
        funnel_b[-1]["count"] / funnel_b[0]["count"] if funnel_b[0]["count"] else None
    )
    difference = (
        (raw_b - raw_a) * 100 if raw_a is not None and raw_b is not None else None
    )
    winner = (
        None
        if difference is None or difference == 0
        else labels[1]
        if difference > 0
        else labels[0]
    )
    comparison = []
    for x, y in zip(a["stages"], b["stages"]):
        delta = (
            y["stage_conversion"] - x["stage_conversion"]
            if y["stage_conversion"] is not None and x["stage_conversion"] is not None
            else None
        )
        comparison.append(
            {
                "stage": x["stage"],
                labels[0] + "_conversion": x["stage_conversion"],
                labels[1] + "_conversion": y["stage_conversion"],
                "difference": round(delta, 2) if delta is not None else None,
                "improved": delta > 0 if delta is not None else None,
            }
        )
    return {
        "funnel_" + labels[0]: a,
        "funnel_" + labels[1]: b,
        "comparison": {
            "overall_difference": round(difference, 2)
            if difference is not None
            else None,
            "relative_change_percent": ratio(difference, raw_a)
            if difference is not None and raw_a is not None
            else None,
            "winner": winner,
            "stage_comparison": comparison,
        },
        "recommendation": "Descriptive comparison only; no statistical winner or causal conclusion is inferred.",
    }
