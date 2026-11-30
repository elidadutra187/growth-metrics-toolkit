# Changelog

## 2.0.0 — 2026-11-30

- Undefined ratios and unrecovered payback now return `None`, rather than misleading zeros or infinity.
- Finite, nonnegative inputs, valid proportions and sequential-cohort counts are validated.
- Profit fields require an explicit margin; they describe contribution after the included costs, not complete net income.
- CAC/payback health labels and automatic budget allocation advice are removed. Compatibility fields return `None` / `not_assessed`.
- Wilson intervals use the requested confidence level. Funnel improvement scenarios retain downstream conversion; ties have no descriptive winner.
- LTV exposes an observation window and optional order count. Zero observed churn does not imply known infinite lifetime. Cohorts report observed values without extrapolating cumulative revenue.
- Added edge-case tests, formula/migration documentation and a standalone interactive dashboard using fictional data.
