# The economics of an additional agent lookup

December 31, 2026. This is a cost sensitivity, not a new merchant sample or
a head-to-head model performance evaluation. No paid model or search requests
were made. The same 30 historical reference-checked US-study product codes,
180 seller permutations and leave-one-product-out forecasts from the
[live replay](live-decision.md) are used. Known uncertainties in historical
prices, exact variant identity, US availability and seller ownership remain.
The 4,925 provisional archive codes are not pooled with this sample.

## Rate card

Public provider standard API prices in USD per million tokens, checked
December 31. All scenarios are uncached and short-context. They are not
subscription prices or a measurement of Codex consumption.

| API model | Input | Output |
| --- | ---: | ---: |
| [GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) | 8 | 40 |
| [GPT-6.2 Sol](https://developers.openai.com/api/docs/pricing) | 2 | 10 |
| [Claude Opus 5.6](https://platform.claude.com/docs/en/models/opus-5-6/overview) | 4 | 20 |
| [Claude Fable 5.2](https://platform.claude.com/docs/en/models/fable-5-2/overview) | 8 | 40 |

Each additional inspection costs the sum of (1) actual billed input and
output tokens times their respective rates, (2) zero or $0.005 for a search
request, (3) modeled incremental application compute from the existing
[US cost audit](us-wait-replay.md), and (4) seconds of exposed delay times
hourly time value divided by 3,600. Output counts include any billed reasoning.
The four constant workloads per seller are compact (116 input / 17 output),
structured (2,000 / 250), agentic (8,000 / 1,500) and heavy (50,000 / 10,000).
The first corresponds to a synthetic third-call payload in the earlier audit;
the remaining examples are assumptions, not telemetry. The constant
workload simplifies the comparison with launching all calls in parallel.

Cross four models, four workloads, five time valuations ($0, $25.81, $50,
$100, $300 per hour), three assumed durations (2, 8, 32 seconds) and two
retrieval fees. Add five direct structured/no-model scenarios at 0.4 seconds
and no retrieval fee, for 485 rows. A background job at $0/hour has no
opportunity cost of exposed waiting; it can still incur tokens and compute.
Real deployments may cache, batch, use different reasoning effort, have
overlapping work or pay different fees. Use only avoidable incremental
charges, including cache writes if incurred, not sunk session costs.
No rate-card price implies measured accuracy, latency, or token consumption.

## What changes the decision?

At a $25.81/hour time value, two seconds of exposed delay and a $0.005 search
charge, all money below is in USD cents per product/lookup as appropriate.

| Model, workload | Cost per lookup | Search final seller | Live vs calibrated fixed cap | Live vs check all in parallel |
| --- | ---: | ---: | ---: | ---: |
| Sol, agentic | 5.03 | 93.3% | +0.34 | -2.53 |
| Opus, agentic | 8.13 | 90.6% | -2.07 | -4.93 |
| Astra or Fable, agentic | 14.33 | 83.9% | -0.52 | -3.39 |
| Astra or Fable, heavy | 81.93 | 40.0% | +104.41 | +30.35 |

At the agentic Astra/Fable fee, the conditional paired 95% bootstrap range
for live minus calibrated cap advantage is -6.35 to +3.34 cents; deleting
one product and refitting generates -6.47 to +69.06 cents. At the heavy fee,
the large nominal advantage over the calibrated cap arises partly because
leaving out influential products changes which cap is chosen. The delete-one
range is -22.49 to +107.84 cents: this does not establish superiority.
At $300/hour and 32 seconds, agentic Astra/Fable costs $2.796 per extra
inspection and the rule continues on 21.1% of orders. These contrasting
assumptions illustrate why time and model choice matter, rather than
establishing how any named model will behave in practice.

The live policy uses the existing conditional expected saving and tolerance,
with the scenario fee as the cost. Fixed cap is chosen on the other 29
products: stop at two versus check all three, using equal-product expected
dollar cost and identical seller ordering. Cap selection remains separate
from forecast fitting. All comparisons are net benefit, positive favoring
the live rule. The parallel alternative simultaneously launches all three
queries, pays every resource charge, and incurs one equal-duration visible
wait. Relative to serial exhaustion, it saves two modeled waits. This is an
idealized scheduling assumption, not observed production concurrency.

The CSV records component costs, search share, cap choice, comparisons to
two, three, calibrated cap and parallel all, and influence of the largest
gross saving. Pointwise paired 2,000-replicate product bootstraps condition
on the cross-fitted decisions rather than refitting within the bootstrap.
Product deletion reruns both forecast and cap selection. Neither addresses
shared merchant/day shocks or post-hoc selection; no simultaneous inference
across the grid is implied.

## Reproduce

From the repository root with the Python package installed:

```sh
python -m scripts.model_cost_replay > /tmp/model-cost-replay.csv
cmp /tmp/model-cost-replay.csv research/model-cost-replay.csv
```

The output is aggregate only: no SKU, offer, merchant, or new restricted
payload. The test suite verifies the rate arithmetic, target-product
exclusion in cap selection and byte reproduction. The scenario grid is
development evidence, not a prospective freeze.
