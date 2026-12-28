# Croatian online price-list feasibility · December 27, 2026

**Update:** the supplementary three-source read below establishes 130
three-operator stock-label candidate GTINs. The initial six-source counts
remain preserved as the first-stage audit, not the current coverage result.

**Development only; no policy evaluation, no new confirmatory observations.**
This follows the [supermarket archive audit](cijene-public-price-audit.md).
Unlike the supermarket files, several exports are explicitly labeled as
webshop prices. The objective was to see whether the same retail variant
has a comparable posted price and an unambiguous availability label across
at least three independently operated online sellers on one date. The date
was fixed before any prices were read: December 23, 2026.

## Actual anonymous read

[Plan and receipt ledger](../research/croatian-webshop-read-02.json) pins
the six publication pages, the six archive paths actually linked by those
pages, exact UTC timestamps, byte counts, curl durations and SHA-256
digests. On December 27 Central time (December 28 UTC), all 12 GETs
returned HTTP 200: six metadata pages (1,197,337 bytes) and six CSV
archives (13,486,045 bytes). The 2.1-second minimum inter-request gap,
4 MiB metadata / 24 MiB archive cap, no redirect and no retry limits
were applied. No known refused source or Shopify catalog endpoint was
contacted. CSV durations were 2.86–3.71 seconds per archive GET in this
environment, including transfer; they are **not** individual seller
quote latency, marginal search cost or billing. Nor is the download date
a timestamp at which the recorded offer was checked out.

The governmental price-list access framework is linked in the preceding
audit. It enables machine-readable access; it does not by itself establish
an irrevocable research redistribution license. All prices, titles,
local IDs, CSV/HTML source files, and product-level joining outputs
remain outside the PR. The publisher pages supply time-limited archives:
anonymous access to these exact snapshots today is not a durable reviewer
access plan. No author identity or restricted raw material has been sent
to an external review service.

| Label | Publication page | Distinct reported legal operator evidence |
| --- | --- | --- |
| Bukal | [webshop price list](https://bukal.hr/cjenik/) | [Bukal Elektronika](https://bukal.hr/onama/), [FINA record](https://infobiz.fina.hr/tvrtka/bukal-elektronika-d-o-o/OIB-42520462368) |
| Futura | [all outlets incl. online](https://servis.futura-it.hr/cjenik/) | [Futura Informatička Tehnologija](https://www.futura-it.hr/download/obrazac-za-jednostrani-raskid-ugovora.pdf), [FINA record](https://infobiz.fina.hr/tvrtka/futura-informaticka-tehnologija-d-o-o/OIB-70113857391) |
| KomKom | [webshop price list](https://komkom.hr/cjenik) | [Crofil 3D](https://komkom.hr/info/o-nama); [marketplace rules](https://komkom.hr/info/pravne-informacije) describe third-party sellers |
| Cyber | [webshop price list](https://cybershop.hr/index.php?route=extension/module/digital_pricelist/page) | [Cyberspace terms](https://www.cybershop.hr/odredbe-i-uvjeti) |
| Fibar | [price lists](https://fibar-informatika.hr/cjenici/) | [Fibar Informatika](https://fibar-informatika.hr/izjava-o-privatnosti/), [FINA record](https://infobiz.fina.hr/tvrtka/fibar-informatika-d-o-o/OIB-44993548290) |
| MP | [all outlets incl. online](https://www.mp-elektronika.hr/maloprodajni-cjenici) | [MP Elektronika Shop](https://mp-elektronika.hr/informacije-o-tvrtki), [FINA record](https://infobiz.fina.hr/tvrtka/mp-elektronika-shop-d-o-o/OIB-31869306709) |

Distinct legal IDs are not proof of ownership independence, nor do
they rule out shared distributor/fulfilment dependence. KomKom does not
attribute the underlying seller per CSV row, so we show its exclusion as
a separate, more conservative screen. Neither screen counts verified
independent merchant groups.

## Candidate screen

The reproducible [offline program](../scripts/audit_croatian_webshops.py)
reads the receipt-pinned archives, preserves the declared field mapping,
and outputs only [aggregate results](../research/croatian-webshop-feasibility-02.json).
Require a checksum-valid 8/12/13/14-digit barcode (conservatively exclude
zero and potentially restricted leading 2/02 ranges); canonicalize to
14 digits. Do not join on merchant-local SKU. Reject conflicting or
invalid supplied EANs and every duplicate canonical barcode within a
seller file. Retain unambiguous positive, nonpromotional EUR retail-price
fields and nonempty titles/IDs. Cyber also requires EUR and consistency
between current and retail prices. Exclude explicit unavailable rows;
unknown availability remains unknown. No imputation. Exact normalized
title and brand agreement counts are deliberately sensitivity diagnostics,
not inclusion rules: localized titles and abbreviation differ.

| Export | Parsed records | Posted candidates | Available label | Unknown availability |
| --- | ---: | ---: | ---: | ---: |
| Bukal | 5,267 | 2,854 | 2,854 | 0 |
| Cyber | 4,508 | 2,720 | 2,720 | 0 |
| Fibar | 33,742 | 15,651 | 0 | 15,651 |
| Futura | 16,368 | 2,679 | 0 | 2,679 |
| KomKom | 17,698 | 9,099 | 9,099 | 0 |
| MP | 2,651 | 0 | 0 | 0 |
| Total | 80,234 | 33,003 | 14,673 | 18,330 |

MP's two designated barcode fields did not establish a valid
unambiguous GTIN on any row; this is not evidence its products are
different. Cyber's 2,720 retained positive availability labels **all**
also specify stock on request. This creates a stock ambiguity rather than
confirmed prompt fulfillment. Fibar and Futura do not have explicit stock
fields in these files. No absent field is interpreted as in stock.

| Distinct barcode coverage | All six export labels | Excluding KomKom |
| --- | ---: | ---: |
| Posted price, 2+ | 5,953 | 3,438 |
| Posted price, 3+ | 979 | 87 |
| Posted price, 4+ | 61 | 0 |
| Three+ agreeing nonempty brands, none conflicting | 312 | 14 |
| Three+ identical normalized titles | 203 | 0 |
| Three+ positive availability labels | 10 | 0 |
| Three+ nonconflicting stock labels | 0 | 0 |

Among the 979 three-or-more label candidates, upper-median posted-price
bands are 283 under EUR 25, 349 EUR 25–under 100, 274 EUR 100–under
500, and 73 at EUR 500 or above. Excluding the marketplace these
are 16, 33, 34 and 4 respectively. These are development coverage
measures, not sample-size or effect estimates.

### Hand-check of all ten three-label availability candidates

Read each of the 30 underlying titles locally; nine show compatible
model/variant cues, and the tenth also shares model cues but disagrees on
rated page yield. This was a complete check of this narrowly defined
intersection (not a random audit of the 979). Examples below are
manufacturer model identifiers, not copied seller titles or quotes.
Matching model cues are insufficient to establish packaging, condition,
seller identity, actual available stock or final cost. Some independent
reference pages corroborate a model rather than its exact GTIN.

| Brand/model or model cue | Independent reference and conclusion |
| --- | --- |
| HP 415X W2030X black | [HP specifications](https://www.hp.com/ie-en/products/ink-toner/product-details/product-specifications/21959581) agree with model/color/high-yield cue. |
| HP 149X W1490X black | [HP specifications](https://www.hp.com/ie-en/products/ink-toner/product-details/product-specifications/35832647) state 9,500 pages; one source title states 9,000. Keep excluded pending resolution. |
| JBL Flip 7 red | [JBL red variant](https://global.jbl.com/bluetooth-speakers/FLIP-7.html?dwvar_FLIP-7_color=Red-GLOBAL-Current) corroborates model/color. |
| Iiyama XB2493HSU-B1 | [Manufacturer specification with EAN](https://iiyama.com/pdf/Product/1491/cz_cs.pdf#page=4) confirms exact model and barcode. |
| Iiyama XB2491H-B1 | All titles name the same model cue; exact manufacturer model/GTIN still needs check. Do not substitute the adjacent XUB model. |
| Logitech MX Brio graphite | All titles agree on line/color, one includes 960-001559; region/pack still needs independent check. |
| Philips 328E1CA/00 | [Distributor reference](https://www.eetgroup.com/en-eu/328e1ca00-philips-315-3840x2160-va-curved-wid-w125767375) corroborates model. |
| Philips 242B1H/00 | [Distributor reference](https://www.eetgroup.com/en-eu/242b1h00-philips-b-line-lcd-monitor-with-windows-hello-webcam-238-1920x1080-ips-flat-ha-150-mm-wid-w125836283) corroborates model. |
| Philips 34E1C5600HE/00 | [Manufacturer specification](https://www.documents.philips.com/assets/20230612/e723667dbc9f4eebb6d8b01f012e60b0.pdf#page=4) corroborates model. |
| Philips 272S1MH/00 | [Distributor reference with EAN](https://www.eetgroup.com/en-gb/272s1mh00-philips-27in-ips-1920x1080-169-250-wid-w128229824) corroborates model and barcode. |

The results support Ahnaf's title observation: differing descriptions often
refer to the same manufacturer model. However, six of the ten candidates
are computer monitors from two brands; the others are two toners, a
speaker and a webcam. Two seller labels are not
independent stock evidence: the marketplace seller is unknown and Cyber
has a contradictory on-request stock marker. None is a new confirmed deck.
No row-level artifact or policy score was emitted.

## Reproduction and next concrete work

Run offline with the exact archives under their source-label filenames:

```sh
python scripts/audit_croatian_webshops.py \
  --receipts research/croatian-webshop-read-02.json \
  --input /private/webshop-archives \
  --output /private/webshop-feasibility.json
```

Two offline executions on the same exact bytes produced the same JSON
(SHA-256 `43455a2e342772e8f8c536293f638bf27b385edfb67ec50669c99d4c19679792`).
Ten synthetic unit tests and Ruff passed locally. These test the screen,
not the existence of merchant inventory or any research hypothesis.

The next bounded source screen should target additional independent
electronics sellers that publish designated machine-readable price
lists. [ADM](https://www.adm.hr/Cjenik/) advertises dated daily CSV
archives retained 30 days; [Links](https://www.links.hr/hr/cjenici)
advertises daily CSV; [HGSPOT](https://www.hgspot.hr/cjenik) advertises
branch CSVs and [describes availability](https://www.hgspot.hr/kako-kupovati).
Select only genuinely webshop-designated archives with explicit availability,
not a physical store substituted for an internet quote. These are leads
only, no archive requests made to them. A targeted public search for
Protis returned an explicit non-retryable robots.txt block; no direct
request was attempted. The domain and www alias are permanently added
to the denylist; do not seek another route. [Excetra](https://excetrashop.hr/content/8-cjenik)
had a stock field in an indexed older description, but its current
publisher specification omits availability; deprioritize that source;
[Zentro](https://zentro.hr/pages/cjenik) has a stock-bearing public
price-list page but its storefront is Shopify and the Catalog restriction
remains. Do not call the Shopify Catalog or use a generic catalog
endpoint. Do not re-download the six unchanged December 23 archives.

Before considering a prospective lock, establish a positive intersection
of independently owned sellers with stock, same-market condition/pack
evidence and permitted durable reviewer input access. Compare new distinct
products and price ranges, not repeated unchanged samples. If a Croatia
EUR study of online listed prices becomes feasible, that is a separate
market and estimand from the original USD online study, requiring
explicit scope and frozen costs and inclusion rules before any scoring.
Preserve all previous exploratory/pilot exclusions. A single date has
not met the 30-day observation or precision requirements.

## Supplementary direct reads · December 27 evening

The original six-file screen above lacked three nonconflicting stock
labels. Rather than request the same sample again, we accessed three more
explicitly designated electronics webshop archives for the same fixed
development date. The [supplementary receipt ledger](../research/croatian-webshop-read-03.json)
records two bounded plans for ADM and then Računala.hr/Centar Tehnike,
their publication and exact linked archive URLs, six successful HTTP 200
GETs, timestamps, hashes and transfer durations. These three CSV files
total 9,762,472 bytes (3.50–5.36 seconds per CSV GET), not checkout or
per-offer timing. No refusal, retries, redirects, private credentials,
or additional request to the six already downloaded archives.

| New source | Parsed | Retained price candidates | Positive availability label | Owner evidence |
| --- | ---: | ---: | ---: | --- |
| [ADM](https://www.adm.hr/Cjenik/) | 7,679 | 6,640 | 6,640 | [Acquisitum Magnum, FINA](https://infobiz.fina.hr/tvrtka/acquisitum-magnum-d-o-o/OIB-89836623071) |
| [Centar Tehnike](https://www.centar-tehnike.hr/cjenik-proizvoda/) | 16,353 | 8,617 | 8,617 | [Contact/legal entity](https://www.centar-tehnike.hr/kontakt/), [FINA registry](https://infobiz.fina.hr/tvrtka/centar-tehnike-d-o-o/OIB-95735819993) |
| [Računala.hr](https://www.racunala.hr/Cjenik/) | 61,257 | 29,569 | unknown | [Bits And Bytes, FINA](https://infobiz.fina.hr/tvrtka/bits-and-bytes-d-o-o/OIB-17235438781) |

ADM has an availability field, every exported row marked available.
Centar has both available and unavailable rows; 4,491 unavailable rows
are excluded after previous filters. The Računala.hr archive has no
availability column. All units in the three new archives are listed as
pieces. This still does not establish single-pack manufacturer contents,
condition, destination, immediate fulfillment or purchase eligibility.
Publication pages advertise time-limited access (ADM 30 days,
Računala.hr 15 days after replacement); anonymous durable preservation
is still unresolved.

Across all nine labels, the aggregate [expanded screen](../research/croatian-webshop-feasibility-03.json)
contains 165,523 parsed rows and 77,829 retained source-label candidates.
It finds 3,522 GTINs with posted prices at three or more labels and 1,090
at four or more. Excluding KomKom, the respective counts are 2,203 and
468. More importantly, **130 distinct, checksum-valid GTINs now have
positive, nonconflicting availability labels and posted prices in
all three of Bukal, ADM and Centar Tehnike's webshop-designated files**.
Without KomKom, there is still no four-label intersection with
nonconflicting stock. Three source labels with availability, including
some flagged on request, would overstate the size of usable coverage.

Reviewed the public company-member and representative sections of the
[FINA Bukal](https://infobiz.fina.hr/tvrtka/bukal-elektronika-d-o-o/OIB-42520462368),
[ADM](https://infobiz.fina.hr/tvrtka/acquisitum-magnum-d-o-o/OIB-89836623071)
and [Centar](https://infobiz.fina.hr/tvrtka/centar-tehnike-d-o-o/OIB-95735819993)
records. The named members and representatives do not overlap between
these three business entities. We do not publish individual names.
This is stronger evidence of distinct operating/ownership groups than
domain names alone, not a full beneficial-ownership or supply-chain
audit. Distinct owners do not imply independent price or stock processes.

All 390 titles across the 130 triple-label candidates were inspected
locally for model and variant cues. They include TV and monitor mounts,
gaming furniture, audio/headphones, computer peripherals, bags, printer
ink, chargers and network switches. The shared GTIN and model cues are
substantive evidence of overlap, rather than merely similar category
names. Exact normalized titles agree across all three for only seven
GTINs, but Bukal and Centar's titles agree exactly for 94. Bukal leaves
the separate brand field empty for all 130, which explains the zero
three-field brand corroboration statistic. ADM and Centar agree on the
nonempty brand field for 126; the four naming differences include a
brand/sub-brand distinction and three branded collaboration products.
SBOX (48) and White Shark (37) represent 85 of 130 candidates; a
[distributor's catalog page](https://smit-electronic.hr/en/downloads)
lists both brands. Shared text and brand concentration motivate a
supplier-source dependence analysis, not an assumption of independent
price processes or proof that these retailers share actual stock.

Upper-median EUR price bands within the 130 are 61 under 25, 48 at
25–under 100, 20 at 100–under 500, and one at 500+.
The manual title review found important caveats, notably:
[JBL Tune 530C](https://www.jbl.com/TUNE530C-USB-C.html) is wired USB-C
according to the manufacturer; two Bukal color variants are described
as Bluetooth. [Mercusys MS108](https://www.mercusys.com/en/product/switch/ms108/v3/)
and [MS108G](https://www.mercusys.com/en/product/switch/ms108g/v1/) have
different speed capabilities; a source title includes the gigabit
suffix alongside 10/100 wording. The SBOX PLB-4269T-2 support range
differs between titles ([manufacturer reference](https://sbox.biz/en/wall-stand-sbox-plb-4269t-2)).
The JBL Flip 7 red title has inconsistent IP67/IP68 wording.
These are specific cases for exclusion/review, not evidence that the
entire intersection is mismatched. On the positive side,
[Epson C13T03V14A](https://www.epson.eu/en_EU/products/ink-and-paper/ink-consumables/101-ecotank-black-ink-bottle/p/22054)
matches the black 127 ml ink model/volume cues, and
[Logitech 960-001592](https://www.logitech.com/en-ch/products/webcams/brio-105-business-webcam.960-001592.html)
corroborates the Brio 105 model. Neither is a verification of condition,
inventory or final delivered cost. This manual exercise is not a blinded
independent full-variant validation; no candidate is admitted to a
confirmatory sample.

The offline script now also supports the three new schemas and an
explicit, declared three-source stock intersection diagnostic. All nine
exact CSVs can be placed together under source-label filenames and
processed using the same reproduction command above with
`croatian-webshop-read-03.json`. Two offline runs matched byte for byte
(SHA-256 `6e8460b5a7589d64460e6fc0fda9073f5d45e8a60e8b9ef25824a786a8f38a48`);
running the first-stage ledger still produces its original digest. Eleven
synthetic tests and Ruff pass. No CSV, per-row titles or price arrays
are released. No policy score was generated.

**Next:** use the 130 development candidates only for defining error
taxonomy, stock and owner checks and prospective clustered precision.
All are excluded from the eventual holdout. Seek at least one further
stock-bearing separately owned webshop, using only a bounded new
declared source; Links' page points to a designated external
price-list publisher and HGSPOT's search-indexed page describes store
lists, but the latter's page was not accessible in the web research
tool. Do not try to bypass any refusal or substitute physical store
files. Excetra's live description lists barcode/EAN but not availability
despite older indexed text. Deprioritize. Expand to less concentrated
brands and groups; use fresh unrelated GTINs once the permission and
anonymous replication route is established, then freeze prospective
inclusion, actual observation dates, costs, comparison and sample size.
The nine same-date files remain development, not a longitudinal cohort.
