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

From the draft folder run `python -I verify_historical.py study.json INPUT_ROOT`
with Python 3.11 or newer. Supply the permitted data tree separately under
INPUT_ROOT. The checker verifies the input hashes and reconstructs the
historical screens, price means, break-even intervals and deletion counts
using sorted prices. It cannot refit the adaptive rule or validate the
original merchant responses. No live searches are required.

The companion reasoning file describes why a tuned cap matters and where
the assumption of free recall fails. An extension can replace local codes with adjudicated variants, fit for a
specified monetary objective and compare serial with batched acquisition.
The analysis should retain all launched calls in the cost and count only
incremental waiting time. Shared merchant infrastructure, changing availability,
nonpersistent prices and unresolved product identity limit transfer to actual
purchases.
