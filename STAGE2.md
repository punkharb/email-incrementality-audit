# Stage 2 complete | 22 Dec 2026
Frozen design, script and policy hashes in FREEZE.sha256 were recorded before any holdout outcomes were summarized. Source hashes reverified. The best development fixed policy sends Mens email. One of six predetermined strata (recent Multichannel, 2,099 holdout customers) switches to Womens email in the segmented policy; older Multichannel failed the minimum of 500 per development arm and fell back to Mens. Both policies send to everyone; this is a content-selection test, not a demonstration of reducing send volume.

## Holdout (25,600 rows)
Known randomized propensity 1/3; all estimates per eligible assigned customer over two weeks. Policy values are IPW revenue, minus a hypothetical $0.10 mailing cost per chosen email. Approximate confidence intervals use paired differences, not unpaired intervals of revenue among purchasers.

| Frozen policy | Revenue USD | Revenue less assumed email cost USD | Matched assignments |
|---|---:|---:|---:|
| No email | 0.56308 | 0.56308 | 8,514 |
| Mens email to all | 1.31799 | 1.21799 | 8,616 |
| Segmented content | 1.21012 | 1.11012 | 8,605 |

- Fixed vs no email: +$0.65491 (unadjusted approximate 95% CI +0.24195 to +1.06787).
- Segmented vs no email: +$0.54704 (CI +0.14844 to +0.94565).
- Segmented vs fixed: -$0.10787 (CI -0.25719 to +0.04145). The added rule does not demonstrate benefit; fixed is preferred under the frozen criterion. Do not claim proof that segmentation universally hurts or retune the holdout.
- At $0.50 and $1.00 mailing costs, both email policy intervals vs no email include zero. Segmented-vs-fixed remains identical across cost scenarios because both email everyone. These are hypothetical costs only, not margins or profit.
- Holdout arm counts: 8,616 Mens / 8,514 no email / 8,470 Womens; equal allocation chi-square 1.315 (2 df). Independent SQLite matches all policy counts, weighted revenue, visits, purchases and paired first/second moments in integer cents. Byte-identical repeat, input/freeze hashes and a hand-calculated paired interval fixture passed.
- Price/margin, individual traits, external validity, multiple comparisons, skew and customer independence remain limitations. No actual change to a business campaign; neither a modern marketing recommendation nor a claim of work by Pun.

## Stage 3 next
Reproduce the exact source hashes and frozen policy from a fresh directory (fetch.sh only if necessary, no raw file redistribution). Verify Stage 1 and Stage 2 JSON byte-for-byte and interval fixture. Create README, a runnable aggregate-first notebook with optional full rebuild, chart with intervals and primary comparison, and short Thai interview explanation. Explicitly explain why the simplest policy won and distinguish spend minus hypothetical mailing cost from profit. Package only code and aggregates; no original source, row-level records or row-level assignments. Do not alter the results or optimize on holdout. Publication requires usual checks and authorized verified repository; report only at end of cycle.
