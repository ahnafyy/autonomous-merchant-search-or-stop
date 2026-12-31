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
