![Growth Metrics Toolkit](profile-cover.svg)

# Growth Metrics Toolkit

[![Python tests](https://github.com/elidadutra187/growth-metrics-toolkit/actions/workflows/python-tests.yml/badge.svg?branch=main)](https://github.com/elidadutra187/growth-metrics-toolkit/actions/workflows/python-tests.yml)


Python calculators for acquisition costs, revenue LTV, advertising ratios, contribution-based payback and sequential funnels. A small, dependency-free library with explicit assumptions and fictional examples.

## Explore the demo

Open [the dashboard source](dashboard/index.html) locally to change fictional acquisition, revenue and funnel inputs. It is independent of a live store. The core library handles undefined metrics explicitly rather than presenting missing values as zero.

**Try it:** clone the repository, run the tests, then open the dashboard using the instructions below. This is an educational companion to [Élida Dutra's commerce product showcase](https://github.com/elidadutra187/eluna-lab-showcase), not an analytics service.

**Verification evidence** (18 December 2026): [Python tests — passed in verified run](https://github.com/elidadutra187/growth-metrics-toolkit/actions/runs/46422679016). This links a completed historical check, not a promise of current or production test coverage. [Current workflow runs](https://github.com/elidadutra187/growth-metrics-toolkit/actions).

## Run locally

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
python -m http.server 8000
# Open http://localhost:8000/dashboard/
```

The dashboard is standalone HTML/CSS/JavaScript; open `dashboard/index.html` directly if preferred. It does not use APIs, cookies, customer records or a database. Values are fictional and recalculate locally.

```python
from metrics import calculate_cac, calculate_roas, calculate_ltv

acquisition = calculate_cac(1000, 500, 30)
ads = calculate_roas(5000, 1000, gross_margin=0.4, fixed_costs=200)
lifetime = calculate_ltv(12000, 100, 3, observation_months=12)
```

## Definitions and assumptions

| Metric | Formula / interpretation |
|---|---|
| CAC | (marketing + sales cost) / new customers in the aligned acquisition period |
| Revenue LTV | average order value × expected annual purchase frequency × expected lifetime in years |
| AOV | revenue / actual order count; if absent, order count is inferred from customers × annual frequency × observation months / 12 |
| ROAS | attributed revenue / ad spend; it is a revenue ratio, not proof of profit |
| Margin-adjusted ROAS | attributed revenue × gross margin / ad spend |
| `profit` compatibility field | revenue × gross margin − ad spend − explicitly included fixed costs; contribution only, not complete net income |
| Break-even ROAS | (1 + included fixed costs / ad spend) / gross margin |
| Simple payback | CAC / monthly contribution, where contribution = monthly revenue × gross margin |
| Conversion rate | conversions / eligible visitors; counts must describe the same cohort and period |
| Wilson interval | binomial Wilson score interval using the requested confidence level; independent-trial assumptions must fit the observation |

All monetary inputs must use the same currency, cost basis and period. Margins/churn are proportions from 0 to 1. Annual purchase frequency and monthly churn/lifetime have different units. The `1 / monthly churn` lifetime model assumes stationary churn; zero observed churn cannot establish a lifetime. LTV is revenue-based; compare acquisition spend to a margin-adjusted customer value when judging unit economics.

Blended channel calculations require mutually exclusive attribution/customer counts; the toolkit cannot detect double-counted customers across supplied channel aggregates. Fixed costs may already include sales costs: avoid counting the same expense twice. Individual channel ROAS is descriptive; it is not causal incremental return or a budget allocation rule.

Sequential funnels require nonincreasing counts, unique aligned stages and the same cohort. The optional 20% recovery scenario propagates recovered entrants through the observed downstream conversion. It is an illustrative assumption, not a forecast. Funnel comparisons name a descriptive higher conversion only when unequal; they do not establish statistical significance or causality.

Cohort LTV accumulates observed revenue per original customer. Missing months remain missing: there is no geometric projection of cumulative revenue. Payback based on a cohort reports recovery only when observed. Expansion payback explicitly assumes the supplied growth rate and limits the scenario to 120 months; `None` means recovery was not established within that horizon.

## 2.0 migration and limitations

Zero denominators return `None` (render as “undefined”), not zero or infinity. Zero acquisition cost with acquired customers remains a valid CAC of zero. No customers means CAC is undefined. Zero spend means ROAS is undefined. Missing gross margin means profitability is unknown. Counts, amounts and proportions reject negative, NaN, infinity, booleans and invalid domains.

`is_healthy` is now `None`, `rating`/`confidence` are `not_assessed`, and universal benchmark/budget recommendations are removed. `projected_12m_ltv` remains `None`; `observed_12m_ltv` is provided only for complete months 1–12. Consumers of v1 should update serialization and display logic. Python `None` serializes to JSON `null`.

These are transparent simplified calculators. They do not model discount rates, taxes, refunds, attribution uncertainty, contractual cash flows or all business costs. No result establishes sustainable growth or investment profitability. The Apps Script directory is a separate historical automation example; it is not part of these calculators or the dashboard and was not certified for production by this arithmetic review.

Tests: `tests/test_metrics.py` and `tests/test_edge_cases.py`. See [CHANGELOG.md](CHANGELOG.md), [SECURITY.md](SECURITY.md) and [LICENSE](LICENSE).
