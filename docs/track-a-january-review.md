# January 4 review · US merchant search

December 30 checkpoint for PR #21. This is an evidence audit. No fresh policy
score, prospective lock, market change or submission is implied.

## What survives the data checks?

The November [Pricelists.org archive audit](shopify-public-data-audit.md)
and [aggregate receipt](../research/pricelists-2026-11.2-feasibility.json)
are development inputs. The counts below use distinct products within each
screen. The identifier changes between the first and second rows.

| Screen | At least three | At least four |
| --- | ---: | ---: |
| Archive product keys with merchant labels | 7,263 | 365 |
| Canonical GTIN with merchant labels | 5,951 | 297 |
| After known common owners are grouped | 4,925 | 127 |
| Independently confirmed US products for fresh testing from this release | 0 | 0 |

The partial ownership check alone removes 1,026 three-label candidates.
The remaining 4,925 are an upper bound. The archive does not supply enough
offer-level information to count confirmed US delivery, condition and
independent sellers. A separate four-product public API check returned
55 offers, 33 originally USD and in stock. No offer had a recorded target
country or last-seen timestamp. Those four examples cannot estimate the
eligibility rate of the full archive. See the [API receipt](../research/pricelists-public-read-01.json).

## Why the date distribution matters

August 20 and 21 account for 4,905 of 4,927 three-seller product-days
(99.55%) and all 127 four-seller product-days. Only two codes repeat.
For a product-day weighted diagnostic with independent equal-variance
additive date shocks, the variance of their contribution to the mean
is the date variance times the sum of squared date shares. The inverse
sum is 1.71 equivalent equally weighted dates for three or more sellers
and 1.74 for four or more. At an illustrative one-cent date standard
deviation the normal 95% half-width contribution alone is 1.50 cents
and 1.49 cents respectively. This is a sensitivity calculation, not a
confidence interval or an estimate of date variance. Recalculate with
actual product weights on fresh data. Do not infer stability over time
from the number of products.

Run `python -m scripts.us_frame_precision` from the repository root.
The script uses only archived aggregate counts and checks the two totals.

## One new US storefront check

Development only. Exclude UPC 071662000646 and aliases from future testing.
This product differs from the four previous API examples. Overlap with
the wider archive remains unknown. Six page attempts via a search index
produced five readable pages, one retrieval error and three pages with
visible matching identifiers, 64-count box, sharpener, single-unit price
and stock language in the inspected text. Search-index freshness varies.

| Page | Evidence used |
| --- | --- |
| [Target](https://www.target.com/p/-/A-14151825) | Matching UPC and unit, indexed today |
| [AFRYH](https://store-afryh.com/products/crayola-classic-crayons-64-count-with-sharpener) | Matching UPC and unit, indexed today |
| [ColoringBook](https://coloringbook.com/product/crayola-64ct-crayons/) | Matching UPC and unit, single-box tier, index older than one year |
| [Thrifty White](https://shop.thriftywhite.com/crayons-non-peggable-assorted-64ct-1-pkg/) | Stale index, incomplete evidence in inspected excerpt |
| [DK Outlet](https://shop.dkoutlet.com/crayola-regular-size-crayon-64pk) | Stale index, incomplete evidence in inspected excerpt |
| [DK Classroom Outlet](https://www.dkclassroomoutlet.com/crayola-regular-size-crayon-64pk) | Retrieval error, possible alias of preceding source |

No common-time three-seller set was established. Seller ownership, condition,
US destination eligibility and independently replayable dated records remain
unverified. Treat these pages as leads only. No billing, latency, geographic
representativeness or merchant-level price comparison is inferred.

## Remaining work before review

Keep the US question fixed. Compare the incremental cost of an adaptive
policy with an optimized fixed cap under identical seller order. Isolate
ranking, visible latency and parallel commitment. Preserve the [cost rerun](us-wait-replay.md)
as exploratory, including its influential-code sensitivity. Use separate
development and evaluation products and dates for any new empirical test.
Record independent ownership, exact pack, availability, common market and
observation time before admitting a set. Do not count repeated listings as
independent products.

The January 4 review deadline supersedes the February planning dates.
Thirty new days cannot accrue before review. The journal permits formal
models and simulations. Changing the primary evidence requires an author
decision. Keep the original US protocol available for follow-up. Before
delivery, reconcile manuscript claims, machine-readable configuration,
anonymous inputs and executable checks, rebuild from clean inputs, check
the artifact note, disclosures and cover letter, and report any gaps.

## December 31 referee check

The 30-product exploratory analysis now includes a held-out constant forecast
(Brier 0.063469 vs 0.074927 for the live estimator) and the headline calibrated
cap (all three in every fold; live gain 0.065036 cents per product). The live
mean predicted gross saving is 505.52 cents versus 84.34 observed. Conditional
paired intervals do not remove shared merchant/date dependence or design
selection. No new products or prospectively scored observations were added.
See [referee assessment](track-a-referee-review.md) and the aggregate
[forecast audit](../research/live-forecast-audit.json). The critical path
remains independent fresh US data and durable anonymous access.

## January 1 · author-review gate and planning for the live decision

The five retained US public-page lead files record 24 offer-page entries,
22 with visible price fields and 12 labeled in stock. These are recorded
entries, not a complete request log or independently verified offers.
Manufacturer store entries, stale pages, alternate delivery destinations,
shared contacts, conflicting identifiers, preorder and contact-to-purchase
signals are not silently counted as eligible seller offers. The earlier
Crayola check above is separate. None of the five newer lead sets clears the
same-observation, unit, condition, owner and US-destination gate. Do not
repeat any of these screens or use their prices to estimate policy effects.
The 4,925 archive codes are still a distinct exploratory sensitivity.

### What precision can the accessible aggregates support?

The publicly linked `scripts/quote_counts.json` gives the rank patterns
000, 001, 011 and 012 for 30 historical reference-screened products.
Six products have a unique minimum (011 or 012). With a uniformly random
ordering of three labeled sellers, a third quote strictly improves the best
of the first two precisely when the unique minimum is last. Thus there are
12 winning orders among 180, but only six unique-low products among 30.
For a new population of independent complete three-quote products,
write the unique-low probability as q. The marginal third-quote win
probability is q/3, rather than the success probability of 180
independent Bernoulli trials.

At the observed q = 0.20, an illustrative product-level Wilson interval
scaled by one third is 3.17–12.44%. This is an independence sensitivity
calculation, not valid inference for the screened historical cohort.
For a hypothetical 95% normal planning half-width h on the marginal win
rate, the independent-product count is ceil(z² q(1−q)/(9h²)),
where z is the 97.5th normal percentile.

| Target win-rate half-width | At development q = 0.20 | Worst-case Bernoulli variance |
| --- | ---: | ---: |
| 3 percentage points | 76 | 119 |
| 2 percentage points | 171 | 267 |
| 1 percentage point | 683 | 1,068 |

These are illustrative counts of eligible distinct products, not chosen
sample sizes, power to establish economic superiority, or estimates of
source eligibility. They exclude calibration products and any design
effect or missingness inflation. The historical rate is not a population
estimate. The dollar endpoint requires paired product losses, which
depend on the size of the rare wins; the aggregate count certificate
cannot estimate their variance or the variability of refitting. Use
the separate verified development templates and the existing
`scripts/plan_reviewed_precision.py` simulator after valid inputs exist;
the earlier Croatian results must not supply a US variance estimate.

Run `python -I -S scripts/us_live_precision.py` to reproduce the
illustrative calculations using only the existing rank counts. The
independent offline check also ran
`python -I -S scripts/verify_quote_comparison.py` in a clean directory
with only the pinned checker, its aggregate input, and the expected
summary. It reproduced all nine comparable fields exactly, including
the 30 products, 180 calls, both Brier scores and zero revised advantage
against the tuned cap. No private source rows or services were used.
This verifies arithmetic conditional on the aggregates, not their
source authenticity, provenance, or permission to redistribute.

### Draft prospective final-inspection protocol (not frozen)

Keep the original US study and existing multi-seller configuration.
The following prospective comparison operationalizes the central live
question without silently substituting a new estimator or market.

* Admit single-unit, new, exact-variant offers for the same defined US
  delivery destination, price basis and observation window. Record full
  provenance, observed timestamp, stock and the independently adjudicated
  corporate owner. Document shared distributors separately. Do not infer
  geographic eligibility from USD. Require durable, permitted reviewer
  access before a source is accepted. Exclude every previously examined
  product, alias, pilot, and developmental item from the evaluation frame.
* Construct the sampling frame without price outcomes, stratify by category,
  predeclared price bands (using permitted frame information) and coverage
  of three versus four or more owners. Choose an exact three-seller subset
  by a fixed price-blind seeded ordering of canonical owner identifiers
  if more than three qualify. Keep the full four-plus-seller path for
  the existing separately reported multi-step comparator. Freeze all
  eligible product IDs, sample strata, observation slots, owner maps,
  exclusions, seeds, and the disposition of absent offers. No replacements
  chosen after seeing prices. Complete the full planned observation
  window, including at least 30 calendar days as required by the existing
  prospective lock, before evaluation. Never backdate.
* Calibrate on earlier, disjoint products. On each complete three-quote
  episode evaluate the shipped live rule conditional on the first two
  quotes versus a fixed two/three cap selected once by mean dollar loss
  on calibration products at the identical fee and retailer order.
  Keep the original adaptive estimator, calibrated depth, first, two,
  all, and parallel-all comparisons from the broader prospective plan;
  the order-invariant alternative and constant held-out forecast are
  secondary and not replacements for the shipped policy. Freeze
  minimum support and abstention fallback on calibration only.
* For a final decision let G be the positive reduction offered by the last
  seller, c its incremental retrieval cost, and d the decision to inspect.
  The paired improvement over the fixed cap with inspection decision k is
  (d−k)(G−c) minus any incremental policy computation costs. Use dollars,
  equal product weighting, identical seller order, dated quotes and full
  price availability for replay; keep decisions blind to the last quote.
  Separately compare end-to-end serial versus parallel acquisition,
  including the fees of every launched call, only exposed delay, and
  token/API/application charges without double counting. Use measured
  telemetry where available and explicitly label assumed cost scenarios.
* Before scoring, select an economically relevant dollar margin and
  determine calibration/evaluation sizes prospectively from paired loss
  variability, calibration refits, eligibility attrition and shared
  seller/date sensitivity. Freeze the comparison and all cost parameters.
  Use paired product-cluster resampling with calibration refits, seller
  and time dependence diagnostics, predeclared group/time splits,
  forecast calibration and influential-product removal. Report directional
  improvements, losses, and inconclusive estimates; absence of significance
  is not equivalence. Report all exclusions and missing slots.

### Author-review versus journal-submission gate

The [current call](https://onlinelibrary.wiley.com/page/journal/15405915/homepage/call-for-papers/agentic-era-decisions)
and its [Track A Author Guide](https://onlinelibrary.wiley.com/pb-assets/assets/15405915/DSJ_TrackA_AuthorGuide_final-1787068727193.pdf)
(rechecked January 1 Central time) allow formal models and observational
or simulation research, but require accessible inputs, an anonymized
submission channel, a structured Level 1 file, a 300–500 word Artifact
Note and an open-license deposit commitment upon acceptance. January 15
is the fast-track deadline; rolling Track A remains available.

On the current pinned parent, push run 53234115539 and PR run 53234119623
both passed evidence, packages, site and manuscript jobs. The initially
delayed PR manuscript installation finished; its manuscript artifact is
18441655348. The January review predecessor checks 52901002858 and
52901009381 also passed all four jobs. The current Artifact Note has
498 whitespace-separated words including its heading. The author can
review the internal package; this does not establish anonymous external
access, source-level reconstruction, permission to share underlying inputs,
or fresh empirical validity. A signed deposit commitment and author
review of the AI and submission disclosures are not yet available.
The author review deadline remains January 4; do not confuse a successful
build or a partial offline reconstruction with submission readiness.
