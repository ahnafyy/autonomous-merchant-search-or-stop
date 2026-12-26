# Artifact Note

The study examines when an automated buyer should acquire one more quote.
The artifact separates three tasks that use different information. The first
reconstructs a historical catalog replay. The second measures the sensitivity
of a fixed search cap to record linkage. The third documents six live feasibility runs. The first three
collectors omitted barcode arrays. The final three checked typed barcodes
and nested descriptions. The last four runs link observations by packet identifier. Run six retains
classification flags and timings without prices or listing text. Reconcile the planned merchant and edition
pairs, timestamps, counts and file digests before summarizing the runs.
The live searches supply evidence about retrieval and latency only.

The structured configuration describes what the agent can observe, the
actions available after each reveal, the aggregation unit and the limits of
the design. The configuration includes the historical seed, dates,
workloads and seller order count. The agent retains the lowest quote and
cannot see unopened prices. A full group median enters only the retrospective
loss and training targets. All dates of a merchant code stay on the same side
of the calibration split. The comparison weights codes equally after averaging
over dates and seller orders.

The original matching rule can join unrelated items, and the old collection
process can substitute a parent listing minimum for the price of an individual
variant. To make these weaknesses testable, the audit attaches earlier titles
to co-observed offers and recomputes the fee at which checking two sellers
and checking every seller cost the same in expectation. It also enumerates
all first pairs to check the effect of randomized order. The screens select
different products. None identifies the causal effect of correcting a match.

For a fixed fee, calculate the difference between the cap and exhaustive
search for each historical code. Sort the differences in the direction of
the full sample's sign. The shortest prefix whose removal strictly reverses
that sign gives an exact deletion count. Restrict eligible removals to
the flagged set and repeat. This calculation keeps all remaining prices
and actions fixed. It cannot measure the effect of repairing a price or
retraining the agent.

Run `python -I verify_historical.py study.json` with Python 3.11 or newer.
The accompanying derived file contains screen flags, average price gaps,
avoided calls and pilot timings with variant counts. The checker recomputes
boundaries, intervals, deletions and timing summaries without a checkout.
This assumes the supplied flags and gaps. Add INPUT_ROOT as the final
argument to check permitted source files, reconstruct screens and seller
orders, and verify absolute means. Neither mode refits the adaptive rule
or authenticates merchant responses. Redistribution remains under review.

The reasoning file explains the fixed cap and the limits of free recall.
A prospective extension would refit all rules on common calibration draws
and pair their losses on fresh products observed later. Inspect date and
owner omissions separately. Products sharing sellers or market shocks can
remain dependent across clusters. Count every launched request and only
incremental waiting time.
