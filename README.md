# Email Incrementality Audit

**Decision:** Does a simple customer-segment rule improve campaign value over sending the same email to everyone? This is an experimental analytics case study, not a predictive response model.

## Data and reproducibility

Kevin Hillstrom's [2008 MineThatData challenge](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html) reports 64,000 customer records randomly allocated with probability 1/3 to Mens E-Mail, Womens E-Mail, or No E-Mail; outcomes cover two weeks. The original download was unavailable during the audit, so the [scikit-uplift documented copy](https://www.uplift-modeling.com/en/latest/api/datasets/fetch_hillstrom.html) was used. No explicit data redistribution license was established. The package excludes original records and row-level assignments.

Python 3 (standard library) and SQLite (bundled with Python) suffice for the analysis. From the extracted directory:

```sh
sh fetch.sh
sh verify.sh
```

If fetching is unavailable, use the aggregate-first notebook (Python 3, optional matplotlib for plots) to inspect the saved results. The downloaded files stay local. The verification script checks the frozen design and source hashes, independently reconciles SQL/Python integer totals, rebuilds JSON and compares bytes. The notebook has an opt-in full verification cell. A failed hash or assertion should stop interpretation, not be ignored.

## Design

- Seed 4827, row-index split independent of outcomes: 38,400 development / 25,600 holdout. No customer IDs available to verify independent unique customers.
- Development EDA is SQL arm-level counts, revenue and second moments. Compare mean revenue over all assigned customers, not just purchasers.
- Freeze best fixed email and six channel × recency groups (recent = <=6 months). Use only pre-treatment fields. Require 500 observations per arm on development and at least $0.10 estimated improvement to override; otherwise use fixed choice. One segment switches to Womens, and one falls back due to low support.
- Evaluate both frozen policies and no-email on the same held-out customers. For a policy action matching the actual random assignment, weight observed spend by 3; otherwise use zero. Average over ALL eligible holdout rows. Deduct $0.10 hypothetical sending cost for every customer selected for email. Paired differences account for shared observations; approximate unadjusted 95% normal intervals. No holdout retuning.

## Results

| Frozen policy | Estimated revenue per customer | Revenue minus assumed $0.10/email | Matched records |
|---|---:|---:|---:|
| No email | $0.56308 | $0.56308 | 8,514 |
| Fixed Mens email | $1.31799 | $1.21799 | 8,616 |
| Segmented content | $1.21012 | $1.11012 | 8,605 |

![Holdout contrasts](contrasts.png)

Fixed versus no email: +$0.65491 per eligible customer (approximate 95% CI $0.24195 to $1.06787). Segmented versus fixed: −$0.10787 (−$0.25719 to +$0.04145). The segmented rule does not demonstrate improvement; keep the simpler fixed rule under the predeclared criterion. At costs of $0.50 and $1.00, the intervals of both email strategies versus no email span zero. Both email strategies send to everyone, so this is content selection, not reduced send volume.

## Limitations

Hypothetical mailing costs, not actual cost or margin; **not profit**. Historical randomized dataset, not a current business recommendation. Approximate unadjusted intervals assume independent records and may be sensitive to skew; secondary/sensitivity comparisons are exploratory. Sample ratios are diagnostic, not proof of randomization. No evidence that segmentation always loses; the chosen rule failed to show improvement in this example. No actual deployment, individual effect prediction or causal generalization outside the experiment.

See PLAN.md and STAGE2_DESIGN.md for frozen analysis choices; JSON files contain aggregate results only. AI-assisted portfolio exercise prepared by Dot for Punnatorn Boonkrajang; Pun should independently reproduce and explain results before presenting.
