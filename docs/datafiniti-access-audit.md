# Anonymous retrieval and seller dependence in a US electronics archive

Development only, December 29, 2026. An unauthenticated reader could
retrieve an exact historical input with availability, condition, price,
merchant and observation timestamps. Most apparent multi-seller choices
in this extract use a single platform. The two products spanning three
hosts after screening occur on just one date. No product was scored.

## Source and reproduction

Datafiniti, [Electronic Products and Pricing Data, version 1](https://www.kaggle.com/datasets/datafiniti/electronic-products-prices),
July 31, 2018. The [metadata and transfer ledger](../research/datafiniti-v1-read.json)
records the publisher's [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
designation. The transformations below are selection, grouping and counting.
Keep the source attribution and terms with any reused material. The
repository's software license does not relicense the data. No raw
rows, prices, listing URL arrays, account details or signed links are
included. The noncommercial and share-alike terms require separate
assessment before using this source for a public journal artifact.

The initial web route returned a redirect with no file bytes. The
[versioned public Kaggle API](https://api.kaggle.com/v1/datasets/download/datafiniti/electronic-products-prices?datasetVersionNumber=1)
returned a redirect to storage.googleapis.com. One transfer produced
a 9,616,988-byte ZIP containing a 192,370,777-byte CSV. The API and file
requests took 4.26 and 5.36 seconds respectively, excluding the pacing
interval. These measurements concern archive access only. No billing
or merchant search duration was observed. The download required no
login or key on the audit date. Long-term hosting remains outside the
authors' control.

Use a private working directory for the downloaded archive. For offline
verification with Python 3.11 or later, run from the repository root.

```sh
python -I -S scripts/audit_datafiniti.py /private/archive.zip > /private/coverage.json
cmp /private/coverage.json research/datafiniti-v1-coverage.json
```

The script checks the ZIP digest before opening it. Two isolated runs
on the same downloaded bytes gave SHA-256
`9abfb711f0b88e23172d422e2fd79f7f2c7e820a715817387361dfa9f7819633`
for the [aggregate](../research/datafiniti-v1-coverage.json).
A separate SQLite aggregation of the parsed candidate observations
reproduced the host counts below. It shares the parser. The test does
not establish that a second independent reader has retrieved the data.

## Selection and interpretation

Of 14,592 parsed records, 45 had populated fields beyond the 26 named
columns and were discarded. Among the rest, 9,669 have scientific
notation in the UPC field. Only a standalone 12–14 digit numeric token
in the provider's keys can generate a candidate. Require one distinct
left-zero-padded value, a valid check digit, and agreement with any
supplied UPC or EAN at its recorded precision. For example, a rounded
UPC cannot recover the missing digits. A numeric token passing these
tests can still be an unrelated identifier.

Require USD, positive equal minimum and maximum at cent precision,
explicit new condition, an affirmative availability label (in stock,
yes or true), false sale flag, nonempty merchant and provider ID.
There are 8,178 qualifying rows. Expand only listed UTC dateSeen
timestamps. No interpolation, carry-forward, or inference from dateUpdated.
Stock and condition are attached to the price record. Their validity
at every expanded timestamp cannot be independently verified.

| Screen | Products with 3+ | Product-days with 3+ | Products with 4+ | Product-days with 4+ |
| --- | ---: | ---: | ---: | ---: |
| Provider ID and case-folded merchant labels | 86 | 237 | 40 | 98 |
| Barcode candidate, model, host and partial alias checks | 58 | 124 | 22 | 47 |
| One qualifying observation per merchant, key and day | 54 | 100 | 18 | 36 |
| Count distinct source hosts within that screen | 2 | 2 | 0 | 0 |

The second line requires a consistent provider ID, brand and model for
each candidate and a single source host per retained price row. Remove
punctuation, spaces and a trailing .com from seller names. Conservatively
group BuyDig with Beach Camera because the [trademark records](https://trademarks.justia.com/owners/beach-trading-company-inc-3366188/)
list a common owner. This is a sensitivity grouping. Historical control
of marketplace accounts remains unverified. The next screen discards
1,700 merchant-key-days with multiple observations, even identical prices,
to avoid selecting a convenient quote or counting a merchant twice.

Of the resulting 100 product-days with at least three merchant labels,
59 use one host, 39 use two and two use three. Of the 36 with at least
four labels, 24 use one host and 12 use two. Distinct sellers can use
one platform, and one owner can sell on several platforms. Host count
measures exposure to common platform conditions. It cannot identify the
number of independent owners. The three-label days span May 23, 2017
through June 19, 2018, but cover only 29 dates in total and at most 11
per product. They cannot supply a fresh prospective panel.

## Variant review of both three-host cases and a counterexample

Both three-host cases link B&H, Best Buy and Walmart marketplace URLs
on June 19, 2018. The offer URL paths give named model cues at B&H
and Walmart. The Best Buy SKU was checked separately for each.
The archive attaches a shared product title across offers, so agreement
of those titles would be circular.

The [Onkyo TX-8270 specification](https://files.bbystatic.com/yduXuNXRGKm%2BPLpBxffbIQ%3D%3D/f0ad992f-c913-44a6-b524-b36b04b17d63.pdf#page=2)
links black to UPC 889951000730. [Best Buy SKU 5884793](https://www.bestbuy.com/product/onkyo-tx-2-0-ch-hi-res-4k-ultra-hd-a-v-home-theater-receiver-black/J3ZZ3VRJX3)
matches. The Best Buy observation precedes the other two by four hours.
The Walmart listing names Wholesale Connection as the seller in the
archive. Do not attribute it to Walmart itself.

The [ASUS PG279Q reference](https://shop.americandigitals.com/pg279q-asus-27in-gaming-monitor.html)
gives UPC 889349143674 and [Best Buy SKU 4854304](https://www.bestbuy.com/site/asus-27-ips-led-hd-g-sync-monitor/4854304.p)
identifies the model. This is the sole three-host group at one recorded
timestamp, 23:00 UTC. DealClock is the archived Walmart marketplace
merchant. Rounded observation times do not establish simultaneous
retrieval. Neither case establishes independent fulfillment, ownership,
identical pack contents, destination eligibility or delivered cost.

A June 29, 2017 JBL Clip 2 record demonstrates why the provider key
alone is unsafe. The model field indicates blue, while seller URL paths
include black, red and teal. The Best Buy listings use different SKUs.
The multiple-observation rule removes this apparent three-host match.
Keep the whole archive exploratory. A future study needs seller-level
variant evidence and separately verified corporate and platform links.
Do not fetch the same release again for cohort growth.
