"""Revenue LTV, explicitly distinct from margin-adjusted customer value."""

from dataclasses import dataclass
from typing import Optional
from ._validation import number


@dataclass
class LTVResult:
    ltv: Optional[float]
    aov: Optional[float]
    purchase_frequency: float
    customer_lifespan_months: Optional[float]
    method: str
    confidence: str


def calculate_ltv(
    total_revenue,
    total_customers,
    avg_purchase_frequency,
    avg_customer_lifespan_months=24,
    churn_rate=None,
    observation_months=12,
    total_orders=None,
):
    number(total_revenue, "total_revenue")
    number(total_customers, "total_customers", integer=True)
    number(avg_purchase_frequency, "avg_purchase_frequency")
    number(avg_customer_lifespan_months, "avg_customer_lifespan_months")
    number(observation_months, "observation_months", positive=True)
    if total_revenue and not avg_purchase_frequency:
        raise ValueError("Positive revenue contradicts zero purchase frequency.")
    if total_orders is not None:
        number(total_orders, "total_orders", positive=True, integer=True)
    lifespan = avg_customer_lifespan_months
    method = "historical"
    if churn_rate is not None:
        number(churn_rate, "churn_rate", maximum=1)
        method = "constant-monthly-churn-assumption"
        lifespan = 1 / churn_rate if churn_rate else None
    orders = (
        total_orders
        if total_orders is not None
        else total_customers * avg_purchase_frequency * observation_months / 12
    )
    aov = total_revenue / orders if orders else None
    ltv = (
        aov * avg_purchase_frequency * lifespan / 12
        if aov is not None and lifespan is not None
        else None
    )
    return LTVResult(
        round(ltv, 2) if ltv is not None else None,
        round(aov, 2) if aov is not None else None,
        avg_purchase_frequency,
        lifespan,
        method,
        "not_assessed",
    )


def calculate_ltv_cohort(
    cohort_data,
    revenue_field="revenue",
    customers_field="customers",
    month_field="month",
):
    if not cohort_data:
        return {"error": "No cohort data provided"}
    data = sorted(cohort_data, key=lambda x: x[month_field])
    months = set()
    initial = number(
        data[0][customers_field], "initial_customers", positive=True, integer=True
    )
    cumulative = 0
    curve = []
    retention = []
    observed_12 = None
    for row in data:
        month = number(row[month_field], "month", positive=True, integer=True)
        if month in months:
            raise ValueError("Cohort months must be unique.")
        months.add(month)
        customers = number(
            row[customers_field], "customers", integer=True, maximum=initial
        )
        cumulative += number(row[revenue_field], "revenue")
        curve.append({"month": month, "cumulative_ltv": round(cumulative / initial, 2)})
        retention.append(
            {"month": month, "retention_rate": round(customers / initial * 100, 1)}
        )
        if month == 12 and months == set(range(1, 13)):
            observed_12 = round(cumulative / initial, 2)
    return {
        "initial_cohort_size": initial,
        "months_observed": len(data),
        "cumulative_ltv_by_month": curve,
        "current_ltv": curve[-1]["cumulative_ltv"],
        "projected_12m_ltv": None,
        "observed_12m_ltv": observed_12,
        "retention_curve": retention,
        "method": "observed_only",
    }
