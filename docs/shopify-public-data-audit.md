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
