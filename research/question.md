# Research Question

## The Practical Problem

An agent that shops on a user's behalf can retain the best seller offer it has found
while deciding whether to inspect another seller. Another inspection can improve the
retained price, but it costs time, calls, money, or user attention.

An always-search agent opens every available seller card, even when the expected
saving from the next card is smaller than its cost. This project asks whether an
adaptive stop-or-continue rule can avoid those unproductive inspections without
giving up worthwhile price improvements.

## Research Question

**When should an autonomous shopping agent stop inspecting sellers and buy the best
offer it has retained?**

The original historical replay compared normalized cost against exhaustion.
That comparison remains reproducible, but does not isolate the benefit of using
price history. The current US study asks whether a learned decision saves more
than a fixed inspection cap selected on calibration products at an identical
seller order. Rare discounts may justify further search without making a
price-conditioned rule better than that cap. The live one-step estimator reports
probability, conditional saving, dispersion and incremental cost; the historical
multi-step policy is a separate benchmark. The 30-code replay and archive analyses
are exploratory; the prospective dollar-cost comparison remains unfrozen.

## Why This Is Answerable Now

Shopify Global Catalog provides seller offers for the same product in one structured
response, making contemporaneous seller decks observable. The Shopify stratum uses
the recovered complete 39-query prefix of a deeper frozen collection; it does not
silently treat its nine uncollected planned queries as absent. This can remove discovery
work inside the graph it covers, but the collection does not establish universal
merchant coverage. The main policy replay uses UCP direct-merchant decks, grouped by SKU across
dates. The Shopify replay remains separate and exploratory.

## Benchmark

An episode is one product deck with seller cards in one currency. A card reveals a
seller and price. The agent retains the cheapest revealed card, then either buys that
best offer or pays a declared inspection cost to reveal another card. Every policy faces the same seeded orders. All dates of a SKU belong
to the same split. Unopened prices remain hidden from online policies.

## Policies Compared

| Arm | Role |
| --- | --- |
| Search all | Online control: reveal every available seller and pay every inspection cost |
| Adaptive stopping | Recall-aware dynamic policy fitted only on calibration decks |
| Fixed depth | Tune a single cap on calibration products |
| Threshold | Stop at a calibrated fraction of the first price |
| First | Stop after the first reveal |
| Random | Draw a feasible depth uniformly |
| Oracle | Hindsight minimum over prefixes including fees |

The last five arms are exploratory UCP controls added after the original analysis.

## Historical outcome (preserved)

For each replay, divide the retained price plus inspection fees by the full
deck median. The median is available for scoring only. Average across orders
and dates within each SKU and give each SKU equal weight. Report paired
bootstrap intervals across SKUs. Also report unscaled USD outcomes for the
same fitted policies. Fees model workload assumptions, not checkout spending.

## Prospective primary outcome (proposed, not frozen)

Equal-product paired difference in modeled dollar cost, with a calibrated cap
and identical seller order. Fit separately for normalized loss as a secondary
objective. Compare ordering at common depths, and include serial and parallel
execution with only avoidable exposed waiting. Freeze sampling, cost, estimand,
uncertainty and the minimum relevant effect before revealing fresh outcomes.
See `track-a.json` for scope and access requirements.

## Falsifiers

- A comparative advantage is not reportable unless its product-clustered held-out
  interval excludes zero under a preregistered inspection-cost scenario.
- Seller-order permutations are not independent evidence; resample by UCP SKU or Shopify title cluster.
- If inspection cost is zero and recall is free, every feasible card should be opened;
  failure indicates an implementation error.
- A product identity rule introduced after collection makes the resulting analysis
  exploratory until reproduced on a preregistered collection.

## Non-Goals

- Cross-episode bandit learning during the held-out evaluation.
- Strategic merchant behavior and personalized pricing; parallel calls are a separate scheduling comparator.
- Universal merchant coverage by any aggregator.
- Checkout persistence, shipping, tax, returns, or paid revalidation.
- Third-party historical price datasets.
- Multi-product baskets and multi-attribute utility. Shipping, tax, and returns
  enter only where landed price is completely observed.
- Any claim that the merchants observed here represent retail commerce generally.
