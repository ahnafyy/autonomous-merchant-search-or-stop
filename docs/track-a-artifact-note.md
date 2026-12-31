# Artifact Note

The artifact examines when an automated buyer should acquire another quote.
It reconstructs a historical replay, tests linkage sensitivity and documents
six feasibility runs. Run six retains only flags and timings. Live searches
inform retrieval and latency, not policy scores.

The configuration specifies observations, actions, seeds, dates and workloads.
The agent retains the lowest quote and cannot see unopened prices or the
full-group scoring median. All dates of a code stay within one split.
The comparison weights codes equally after averaging dates and orders.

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
The private derived file supplies screen flags, gaps, avoided calls,
pilot durations and counts, calibration transitions and held-out
price changes grouped by prior observations. The checker recomputes
boundaries, intervals, deletions and timing summaries. It fits the
adaptive rule by backward induction on pooled visits and chooses
a fixed cap by mean normalized loss across calibration codes. It
checks both rules against first and exhaustive search on common orders.
Dollar results evaluate the same rules. Intervals resample codes while
holding fits fixed.

This assumes the supplied aggregates. Add INPUT_ROOT as the final
argument to check permitted source files and rebuild the screens,
orders and policy inputs. Neither mode authenticates merchant responses
or reproduces every comparator. Inverse medians can reveal prices.
Redistribution remains under review.

The live rule uses the first eligible day per reference-checked code.
It withholds all orders of the target product and compares the final
inspection with stopping and exhaustion. The live result file reports forecasts, support and deletion sensitivity.
`python -m scripts.live_forecast_audit` compares probability forecasts with a
product-held-out constant baseline and checks the calibrated cap at the
headline fee. It requires the same historical inputs.
A 485-scenario cost replay varies API rates, workload and exposed delay against
a calibrated cap and parallel exhaustion. It requires screened inputs. Run `python -I verify_live.py` to check calibration and cost comparisons
from private decision summaries. It also reproduces headline benchmarks from grouped private summaries. Forecast refits and deletions require screened inputs. Keep price gaps private.
