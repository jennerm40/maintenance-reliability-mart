# Maintenance Reliability Mart

A synthetic maintenance dataset modelled end-to-end - Python data generation, BigQuery warehouse, dbt transformations with tests, and a Power BI dashboard - to answer questions a maintenance planner actually asks:

- Which assets fail most often, and are failures getting more frequent? (MTBF)
- How long does each repair really take on average, by asset and failure mode? (MTTR)
- Are preventative maintenance tasks completed on time and what is the backlog?
- Which failure modes drive the largest amount of downtime? (Pareto)

## Why the synthetic data?
Built as part of my level 4 data analyst apprenticeship. The generator creates 3 years lf assets, work orders, breakdowns, PM tasks and downtime events with deliberate messiness - duplicates, late entries, missing codes - so the modelling layer has to earn its keep. No employer data is used anywhere.

## Architecture
Python Generator - raw CSV's - BigQuery(raw) - dbt staging - intermediate - marts(star chema) - Power BI

## Metrics (defined in docs/metric-definitions.md)

- **MTBF** - Mean Time Between Failures - the operational up time on average between machinery stoppages
- **MTTR** - Mean Time To Repair - the average amount of time it takes to recover a machine from a fault/stop condition and return it to a running condition
- **PM Compliance** - % of PM tasks completed within their scheduled window
- **Backlog ageing** - Open work orders by age band and priority
- **Repeat Failure rate** - % of failures on an asset within 30 days of a previous failure

## Status
- [x] Repo and Metric definitions
- [ ] Synthetic Data Generator (Python)
- [ ] BigQuery raw load
- [ ] dbt staging + intermediate models with tests
- [ ] star schema marts (fact_work_order, fact_downtime, dim_asset, dim_date)
- [ ] Power BI dashboard
- [ ] Findings write-up

## What I am learning
Production SQL patterns (grain management, deduplication, window functions),
dimensional modelling, dbt testing/documentation, DAX measures vs calculated columns, and writing metric definitions a stakeholder can trust.