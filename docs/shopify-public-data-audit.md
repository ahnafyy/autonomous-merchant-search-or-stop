# Alternate access to real Shopify merchant observations — 2026-12-26

Research direction: retain Shopify and merchant-level sequential inspection as
the main target. Public shopping access is a real capability, not a hypothetical
one. Shopify's [Shop MCP quickstart](https://shop.dev/docs/quickstart) documents
unauthenticated catalog search using ordinary HTTP; [Global Catalog](https://shopify.dev/docs/agents/catalog)
documents cross-merchant and single-store tools. The existing collectors already
exercise these interfaces. A new adapter is not the missing evidence.

For this academic study, inspect independently published datasets with stated
research licenses instead of confusing public shopping access with unrestricted
research collection. The [Catalog guidelines](https://shopify.dev/docs/agents/catalog#usage-guidelines)
and [API terms](https://www.shopify.com/legal/api-terms) remain relevant to
direct collection; this check does not lift the direct-collection hold.

## Real Shopify sample audited

Zalize's [Shopify storefront dataset sample](https://github.com/wookat/shopify-products-dataset-sample/tree/fc796abfa3d795717bd9afc6ac4cd232159656e8)
explicitly describes the sample as CC BY-NC 4.0 for non-commercial evaluation.
The publisher describes the data as originating from public storefront endpoints,
not Shopify Global Catalog; upstream collection rights have not been independently
audited. Use this as an exploratory source-screening exercise only. The CSVs are
not redistributed here. This does not assert that the full commercial dataset
or its underlying listings are cleared for publication.

Pinned upstream revision: `fc796abfa3d795717bd9afc6ac4cd232159656e8`.
Download the two CSV files from that revision and run:

```sh
python scripts/audit_shopify_public_sample.py catalog_sample_500.csv price_changes_sample.csv
```

Actual local Python execution, on 2026-12-26:

```json
{
  "available": 443,
  "catalog_rows": 500,
  "change_dates": [
    "2026-08-03"
  ],
  "change_rows": 198,
  "change_rows_linking_catalog_variant": 0,
  "change_store_domains": 44,
  "change_types": {
    "new_listing": 4,
    "out_of_stock": 86,
    "price_drop": 70,
    "price_increase": 36,
    "restocked": 2
  },
  "country_guesses": {
    "CA": 2,
    "GB": 2,
    "US_OR_GLOBAL": 496
  },
  "cross_store_normalized_sku_groups": 0,
  "cross_store_normalized_title_groups": 0,
  "cross_store_normalized_title_variant_groups": 0,
  "cross_store_normalized_vendor_title_variant_groups": 0,
  "input_sha256": {
    "catalog_sample_500.csv": "0adb026446b71d9b2ffe22bdd13964838dc1a46e6664fd4eb5a78c672abd5f31",
    "price_changes_sample.csv": "4fe0108fb35d7abadbf952e0370a608a7b8aea7a70798db396af8eb6ab199624"
  },
  "sku_present": 292,
  "snapshot_dates": [
    "2026-08-01"
  ],
  "store_domains": 154
}
```

The exact title and SKU checks are intentionally only discovery screens. Zero
groups does not establish that differently worded listings cannot match. A SKU
is not a global identifier. Variant, condition, pack and ownership evidence
are not established. The sample represents 154 domains, not 154 verified
independent operators. The country field is inferred; there is no explicit
currency column. The event sample and catalog do not join by store and variant.
No valid multi-merchant price decks or additional policy evidence result.

## More promising cross-merchant discovery source, not a replacement result

Pricelists.org provides versioned [product](https://www.pricelists.org/en/datasets/global-products)
and [offer](https://www.pricelists.org/en/datasets/global-offers) snapshots. The
November 2026 [product manifest](https://pricelists.org/datasets/releases/pricelists-global-products/2026-11.2/manifest.json)
and [offer manifest](https://pricelists.org/datasets/releases/pricelists-global-offers/2026-11.2/manifest.json)
describe CC BY 4.0 releases with SHA-256 per shard. The publisher lists
10,636,629 product records and 49,816,260 offer records globally, including
1,857,001 products and 5,041,679 offers partitioned by USD. USD is a listing
currency, not evidence of US geography. Neither snapshot count is a verified
study sample. The offers have observation timestamps and named merchants;
products have global identifiers and manufacturer model fields. Condition,
pack, legal ownership and concurrent quote validity still require independent
verification. Most observations are stale, and a single release is not a
30-day panel. The publisher's [license page](https://www.pricelists.org/en/licenses)
describes additional possible restrictions; preserve attribution and clarify
rights for redistribution of merchant-supplied text. The DOI targets could not
be independently retrieved in this session. No shards have been downloaded
or scored. Treat publisher metadata as a discovery lead rather than measured
coverage.

Next evidence-first action: inspect the immutable USD shards locally,
verify hashes, and report how many distinct valid GTINs have at least three
distinct merchant names with in-stock prices observed in the same UTC day
before investing in manual identity and ownership adjudication. Distinct names
do not prove distinct owners. Reject invalid/missing observations and keep
the exact dates; never forward-fill into an apparent simultaneous quote.
The alternate source is for development feasibility only, not a silent
change to the registered research question or a confirmatory cohort.

## Shopify research permission request (unsent)

Request a narrow, explicit written research grant via Shopify's developer
support channel. Ask for a stratified, non-personal academic dataset or for
permission to collect public product/variant identifiers, merchant identifiers,
displayed USD quote and availability, and observation timestamps under an
agreed small request budget. Explain the independent research objective:
compare sequential search/stopping policies on equal products from independent
merchants, no actual checkout or customer data. Ask specifically about
retention for longitudinal analysis, derived-model use, anonymous reviewer
access and whether aggregate or deidentified replication artifacts may be
published. Offer an attribution statement, removal route and a bounded cohort.
Obtain written scope before activating a prospective Shopify API study. This
request is a draft; no outreach or permission has been represented as sent or
granted.

Keep the six historical pilots exploratory; no new Shopify API request,
publication, score or study lock was made in this work.

## Full November archive check, December 26 evening

The public manifests and all 29 gzip files in their USD partitions were
downloaded without authentication, then checked against exact lengths, SHA-256
and declared row counts. This involved only released files, not live catalog
requests or refreshed merchant quotes. The two manifest digests are pinned in
`scripts/audit_pricelists_release.py`. The expected counts are in
`research/pricelists-2026-11.2-feasibility.json`. On a second execution with
a separate database and the same verified files, the output matched byte for
byte. No raw rows are committed. This establishes access to these archived
files from this environment on December 26, not to historical Shopify
inputs, nor to a final anonymous study bundle.

To reproduce, retrieve the two manifests linked above into a local directory
as `offers.json` and `products.json`. In each manifest select
`currencies.USD.files` entries with format `jsonl.gz`, retain their order,
and save as `offer-01.gz` through `offer-21.gz` or `product-01.gz` through
`product-08.gz`. These contain about 89 MB and 146 MB of compressed data,
respectively. Verify every hash before processing. With Python 3.11+ and
SQLite in the standard library, run:

```sh
python scripts/audit_pricelists_release.py LOCAL_INPUT_DIR NEW_SQLITE_PATH
```

The database contains individual source rows' identifiers and merchant
labels. Keep it private. Use the aggregate JSON output for comparisons. The
script rechecks all digests, fails on duplicate eligible offer IDs or duplicate
joinable product IDs, checks positive finite prices and converts offset-aware
timestamps to UTC dates. A checksum-valid GTIN is an identifier lead and not
proof that every offer references the same variant. Different catalogue
product IDs with one GTIN are not pooled to manufacture seller coverage.

### Counts obtained from released data

The named USD offer partition contains 5,041,679 rows, including 1,306,667
offers actually denominated in other currencies. Filter per offer. The
remaining USD rows are 3,735,012, of which 3,508,553 had explicit stock,
positive finite prices, usable identifiers and valid aware timestamps. The
partition is not a complete inventory of every USD quote across all other
shards. Of 1,857,001 rows in the corresponding product partition, 1,460,246
had checksum-valid GTINs. The join is restricted to those retrieved files.

| Same-day screen | Three or more labels or partial owner groups | Four or more |
|---|---:|---:|
| Product IDs before product-table join | 7,263 | 365 |
| Canonical GTINs after join, no cross-ID pooling | 5,951 | 297 |
| Canonical GTINs after partial documented owner collapse | 4,925 | 127 |

The last row is still an upper bound. Only a few high-frequency ownership
aliases were independently checked. Unmapped names may represent aliases,
platforms, distributors with common ownership or marketplace intermediaries.
The partial map collapses the following documented brand families.

- [EssilorLuxottica's 2024 universal registration document](https://www.essilorluxottica.com/api/getCapContent/?download=true&id=247386#page=14)
  and [Target Optical agreement](https://www.essilorluxottica.com/en/newsroom/press-releases/essilorluxottica-renews-license-agreement-target-optical/)
  identify the eyewear banners. Oakley Standard Issue is an [Oakley line](https://www.oakley.com/en-us/product/W0OO9253INS).
- [DICK'S September 2025 acquisition announcement](https://investors.dicks.com/news/press-releases/news-details/2025/DICKS-Sporting-Goods-Completes-Acquisition-of-Foot-Locker/)
  includes WSS. The [ScoreCard terms](https://www.dickssportinggoods.com/s/scorecard/scorecard-terms-and-conditions)
  link its other banners including Going Going Gone and Public Lands.
- [Wayfair's brand portfolio](https://www.aboutwayfair.com/leadership-bios)
  includes Perigold, AllModern, Joss & Main and Birch Lane.

For example the Oakley Holbrook XL lead (UPC 888392336491) had eight
same-day labels including six EssilorLuxottica banners. Those six cannot
count as six independent sellers. Do not infer absence of matching products
from a title screen. Genuine matching leads exist in the archive.

The dates with any GTIN achieving the partial 3+ screen were August 9,
16, 20 and 21, 2026 (2, 20, 1,404 and 3,501 canonical product-days,
respectively). The separation from the first to the last is 12 days.
Only two canonical GTINs qualified on more than one day and neither on more
than two. No 30-day holdout is supported by this release. No nonempty
category field was present for the 3+ GTIN leads in the joined product
records. Price levels and merchant alternatives were not used for fitting
or scoring.

### Product identity spot checks

Four varied leads have stronger product-reference evidence than an
unverified merchant-local SKU. These are exploratory selections from the
4+ name screen, before owner and offer adjudication. They do not establish
that all archived offers were for the same unit, available at the same
time, new, or deliverable to a fixed place. The individual offer table
does not contain a variant GTIN, condition, quantity or shipping market.
Current indexed references cannot retrospectively repair missing fields.

| Canonical GTIN (zero-padded) | Product-reference evidence | Remaining gap |
|---|---|---|
| 00722510035005 | [O'Keeffe's Working Hands](https://www.okeeffescompany.com/products/working-hands) and [Blick's UPC](https://www.dickblick.com/items/okeeffes-working-hands-hand-cream/) support the archived hand cream title. | Other four merchant records not independently linked to the 3.4 oz unit. |
| 00680692102000 | [Numi Rooibos Chai](https://numitea.com/collections/tea-bags/products/rooibos-chai), [Vitacost's 18-bag listing](https://www.vitacost.com/products/numi-tea-organic-herbal-teasan-rooibos-chai-caffeine-free-18-non-gmo-tea-bags-1-71-oz-48-6-g-62708), and [World Market](https://www.worldmarket.com/p/numi-organic-rooibos-chai-tea-18-count-488358.html) support the product and size. | The manufacturer sells other pack sizes. Condition, exact archived sale unit and common destination remain unknown; other indexed references may be regional. |
| 00192876886878 | [ASUS PA247CV](https://www.asus.com/us/displays-desktops/monitors/proart/proart-display-pa247cv/) and [Abt's model and UPC](https://www.abt.com/ASUS-23.8-ProArt-Display-1080P-Full-HD-Monitor-PA247CV/p/163778.html) establish the monitor identity; [UnbeatableSale's index](https://unbeatablesale.com/monitors?pagenumber=2) also identifies the model. | The other archived offers could be different conditions or packages. |
| 00746775054540 | [Mattel's W4729 record](https://service.mattel.com/us/productPopup.aspx?prodno=W4729&siteid=27), [Zoro's model and UPC](https://www.zoro.com/mattel-card-game-phase-10-multicolored-12-pc-multicolored-w4729/i/G316252152/) and [Books-A-Million's product identifier](https://www.booksamillion.com/p/Phase/Mattel/F746775054540) agree. | At least a third independent offer with established unit, condition and common destination is needed. |

Exclude the inspected product identifiers and aliases from confirmation.
Treat this entire dated release as development evidence, and use GTIN
disjointness when selecting a later holdout. The new results overcome the
earlier 100-row preview's zero candidate count, but not the prospective
access and evidence requirements. The research question remains sequential
merchant search. No prospective lock, extrapolation to consumer savings,
adaptive score or collection request has been made.

### Separate longitudinal source access check

[PriceLens v1](https://doi.org/10.17632/jvkn4hsjgp.1) describes an online
electronics price panel in Bangladesh with a CC BY 4.0 release. On December
26 the public file-list API returned metadata for five documentation files
after correcting the folder parameter. The advertised public download of
CHECKS.md (file ID `7d2878fb-a619-4a82-80b6-4ae0fabedc8d`) returned HTTP 403.
The separate folder-list request, launched by the same command, returned
404. No documentation or price rows were downloaded. Record this refusal
and do not repeat the file request or try alternate routes to those restricted
files. Anonymous file retrieval has not been established for this source.
The repository description alone does not establish same-product overlap,
condition, stock or comparability. No scoring or substitution was made.

### Bounded current public API feasibility, December 26

The [developer documentation](https://pricelists.org/en/agent-docs) expressly
offers a public, unauthenticated read API, including a product-ID GET that
returns at most 50 offers and states a 60 requests/minute limit. The
[terms](https://pricelists.org/en/terms) distinguish automated collection
through the API from collection outside it. The paid API pricing matrix
does not determine the documented public read route. No registration,
purchase, paid plan, API key, write call or direct merchant query occurred.
The general data license still needs source-specific review for a final
deposit. This source is not Shopify; the Shopify collection hold and
existing refusal list remain unchanged.

The plan was four exact product IDs from the four spot checks above, one
request each with at least 2.1 seconds between completed requests,
no redirects and no retries. The request budget was entirely used. All
four returned HTTP 200. Record the response receipt digests and actual
request durations in
`research/pricelists-public-read-01.json`. The receipt dates are December 27
UTC, December 26 local. No refusal was recorded. These are actual retrieval
durations for an aggregator (median 1,953.93 ms, range 1,478.79–2,401.12 ms),
including response reading and JSON parsing. They are not independent
seller response times or billing amounts. Actual billing is unknown.

| Product lead | Returned offers | Explicit in-stock, original USD offers | Distinct merchant IDs among those |
|---|---:|---:|---:|
| Hand cream | 11 | 11 | 8 |
| Tea | 12 | 9 | 9 |
| Monitor | 7 | 7 | 6 |
| Card game | 25 | 6 | 6 |

Every product response returned the exact archived product ID and EAN.
Some merchants had multiple records. Use the original currency field:
the response normalizes displayed prices to USD even when the original
currency differs. There were 55 returned offers in total, 33 in-stock
original USD records, and no nonnull condition, target-country, shipping
cost or last-seen timestamp across all 55. The API returns a last-changed
and an updated timestamp; neither substitutes for the absent last-seen
evidence. Only four of the 33 original USD in-stock records had last
changed since December 1. This fresh read establishes actual accessibility
and a richer schema with named merchant IDs. It does not establish fresh
merchant quotes, condition, delivery market or independent ownership.
Do not convert missing fields to a new-condition or US flag.

All four products remain exploratory. Do not repeat this plan. For any
later distinct developmental plan, require a documented path to observed
date and per-seller unit, condition, country and independent owner; use
the data access terms and declared request budget. No policies have been
scored, and no raw API responses are committed.
