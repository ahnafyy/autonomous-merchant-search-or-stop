# Does a third quote pay after a product identity check?

December 31, 2026 · historical development analysis. All costs in the
[results table](../research/us-groups.csv) are US cents. Product references
check identities. Neither source verifies every historical seller's price
for the exact variant, condition, destination and independent owner.

## September merchant codes

Replayed all 95 [candidates](us-identity.md) using only matching same-day
seller groups. Select the largest pairwise compatible group, breaking ties
by domain order before reading prices. The six subset cases use only that
group. No title from another date supplies a missing price.

For each seller check whether one normalized reference title was assigned
to more than one SKU by that merchant in the September 2 file. Require
three compatible sellers after removing ambiguous mappings. This retains
37 codes. A failed uniqueness test can reflect legitimate size or color
variants. It makes a parent price hard to assign. It does not establish a
wrong listing. Absence of siblings in this file cannot prove exclusivity.

Checked all 37 against [product and model references](../research/us-product-references.json).
These include publishers, manufacturer catalogs, and retailer listings,
sometimes from one of the sellers. Seven were held out of the reference
analysis because of preorder status (2), limited model evidence (2), unit
ambiguity (2) or brand ambiguity (1). The other 30 have corroborating
product-code evidence. This is a post hoc screen, not independent
certification of 90 offers. The narrower barcode and DJI checks are
nested sensitivity analyses. The two preorders are retained only in
broader sensitivities.

## November release

Credit [Pricelists.org](https://www.pricelists.org/en/datasets/global-offers),
release 2026-11.2, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Derived counts and policy comparisons. See [source manifests, owner aliases
and the four previously cross-checked products](shopify-public-data-audit.md).

Verified both manifest hashes, all 29 compressed file hashes, sizes and
record counts. The USD files have 1,857,001 product rows and 5,041,679
offer rows. Use positive original USD prices with affirmative stock and
a dated offer. Group within product ID, valid GTIN and UTC date. Apply
the prior partial owner collapse. In the broad replay retain the first
lexicographic offer ID per owner group without consulting its price.

All 4,925 products have one catalog title each and no separate per-offer
titles. There is no independent seller text to compare. Instead we applied
the same normalizer across the entire USD product partition and checked
how many valid GTINs map to each title. Of 4,925, 3,583 map uniquely.
Requiring one offer per owner group on the qualifying date leaves 3,342.
This is an archive robustness check. Do not pool these observations with
September or count these as verified US seller matches. The four earlier
reference examples have their own tiny diagnostic and cannot validate
the rest of the archive.

## Experimental comparison

Enumerate every seller order within each product-day. Average equally
over orders within day, days within product and products within panel.
For the product with different horizon lengths across dates, replicate
the shorter order set to equalize date weights. Check the mean gross
saving from two to all against an independent sorted-pair formula.
The reported order count excludes balancing copies.

Cross-fit by product, shuffling sorted keys with seed 20261230, then
assigning round-robin to five folds or one fold per code if fewer.
Keep every date of a product together. Refit the [original normalized
policy and cap](us-wait-replay.md) on the other folds using their existing
trajectory and product weights respectively. An unseen adaptive state
stops. Compare dollars using the same ten [cost schedules](../research/us-wait-replay.json)
at their recorded precision. No new paid calls. A positive X-minus-Y
value favors Y. The top-tail sensitivity removes the largest 1% of
product-level gains rounded down, with a minimum of one, without refitting.

In the two-second paid scenario the 30 reference-checked products generated
58 product-days and 348 orders. Search all cost 82.39 cents less than
stopping after two on average, but won on just five products. Median net
gain was −1.95 cents. Removing the largest gain reduced the mean to
17.49 cents. The adaptive rule stopped early on 8.33% of paths under
product weighting and cost 2.67 cents more than all serially. The
trained cap selected three in every fold. Search all in parallel had
the lowest mean among these policies under the assumed timing.
At eight seconds the adaptive deficit against serial exhaustion grew
to 75.33 cents. These are simulated costs, with shared merchants,
few dates and no prospective inference.

Reproduce with Python 3.11 or newer using the archive directory layout
in scripts/audit_pricelists_release.py and the existing September inputs.

```sh
PYTHONPATH=packages/python/src:. python -m scripts.verify_us_groups "$ARCHIVE" > /tmp/groups.csv
cmp /tmp/groups.csv research/us-groups.csv
PYTHONPATH=packages/python/src:. python -m pytest tests/test_verify_us_groups.py
```
