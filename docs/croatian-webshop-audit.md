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

## December 28 · fresh publisher day, a barcode-field diagnosis

Two bounded preselected plans advanced the fourth-operator search on a
new publisher date, December 28. The [receipt ledger](../research/croatian-webshop-read-04.json)
records all eight metadata reads and four exact date-pinned online CSV
reads, including timestamps, status, byte counts, and SHA-256 digests.
No December 23 archive was fetched again. Ten GETs succeeded (six
metadata and four archive GETs), one returned 503 (Mikronis; stop, no
retry), and Harvey Norman's designated price-list host returned **403**.
That host and its storefront aliases are permanently excluded; do not
seek another route. No redirects or retries occurred. The Links
[designated archive index](https://app.store-explorer.com/cjenici/links)
returned 200 but did not expose a literal dated archive link in its
HTML; no undocumented API was called. The Futura publisher now lists
dated all-outlet CSVs only; the previous schema lacks availability, so
no further Futura CSV was requested. The Zentro file is a literal
date-pinned regulatory price-list download designated by its own public
page, **not** a Shopify Catalog API request. The Catalog hold stays in
force.

| Source | Parsed records | Strict price candidates | Positive stock labels |
| --- | ---: | ---: | ---: |
| [Elipso](https://www.elipso.hr/cjenici/) | 10,933 | 10,727 | unknown |
| [Chipoteka](https://www.chipoteka.hr/cjenici/) | 9,515 | 298 | unknown |
| [Zentro](https://zentro.hr/pages/cjenik) | 559 | 487 | 487 |
| [Printmedia](https://printmedia.hr/cjenik/) | 8 | 0 | 0 qualifying GTINs |

The four archive transfers contain 2,340,597 bytes and take
3.61–8.82 seconds each. These are actual full-file transfers; they are
not individual merchant-query latency or charges. The strict
[aggregate](../research/croatian-webshop-feasibility-04.json) covers
21,015 parsed records and 11,512 retained source-label candidates.
All 47 strict two-label overlaps are between Elipso and Chipoteka;
39 have matching nonempty normalized brand fields. No exact normalized
titles agree. There is no three-label overlap or two-label
nonconflicting stock intersection in these four files. This is not a
zero-stock finding in the market. These two largest CSVs have no stock
column. Zentro's 559 lines span household, garden, toys, sports and
small appliances, with 487 retained positive-label GTINs concentrated in
different brands from the earlier electronics triple. Printmedia's eight
rows have positive raw availability labels but lack usable canonical
GTINs. Neither shares retained keys with the other two sources.
Do not read the known three electronics archives again for this
disjoint set.

Legal entity evidence: [E PLUS d.o.o.](https://infobiz.fina.hr/tvrtka/e-plus-d-o-o/OIB-93923226222)
(Elipso) and [Z - EL d.o.o.](https://infobiz.fina.hr/tvrtka/z-el-d-o-o/OIB-11374156664)
(Chipoteka) have distinct registration numbers and no overlapping
named company members/representatives in the reviewed public records.
[Zentro Trade d.o.o.](https://zentro.hr/pages/contact) and
[Printmedia d.o.o.](https://printmedia.hr/kontakt/) identify their
operators. This does not establish ultimate beneficial ownership,
shared supplier independence, or fulfillment.

### Why the titles matter: mislabeled secondary identifiers

Inspection of the actual Chipoteka header and rows exposes a specific
retrieval problem, not a lack of common products. Of 9,515 records,
7,848 have a checksum-valid first barcode and a noncanonical second
field labeled EAN; 6,492 of those second values are not ASCII digit-only.
Many are manufacturer-model strings rather than GTINs. Separately, 31
rows have two valid but different canonical IDs; they must remain
excluded. The strict screen deliberately requires agreement between
supplied fields, retaining only 298 Chipoteka candidates.

A separately named **nonadmitting diagnostic** accepts a valid first
barcode when the secondary field looks like a model string rather than
a GTIN or GTIN-shaped token. It rejects two conflicting valid IDs, and
still applies duplicate, positive price and indicated-sale exclusions.
This broadens Chipoteka's retrieval leads to 7,141 and Elipso/Chipoteka
common leads to **798 distinct keys (751 more than strict)**, of which
709 have matching nonempty normalized brands. Other pairs have zero.
None has two positive availability labels. This does not modify the
strict screening counts, the canonical matching rule used for policy
evaluation, or admission to confirmation. Blank sale markers are
treated as no indicated special sale, not as verified checkout prices.

Inspected both titles of all 47 strict pairs and a 30-key seeded sample
from the 751 additional pairs (Python random.Random(20261228), sample
of sorted canonical keys, without looking at their prices to select).
This brings the title inspection to 154 titles. Numerous examples have
matching model and variant cues despite no identical normalized title:
Nintendo Switch OLED neon red/blue, Xiaomi TV Stick 4K second generation,
Logitech K250, Ariete four-litre fryer, JBL Flip Essential 2, Logitech
M171 white, and several videogames and accessories. Manufacturer
references corroborate the [Xiaomi generation](https://www.mi.com/global/product/xiaomi-tv-stick-4k-2nd-gen/specs/),
[Logitech model](https://www.logitech.com/en-us/shop/p/k250),
and [Ariete 4L/1400W specifications](https://www.ariete.net/en/script/product-sheet/id/ariete-air-fryer-4633-03#page=2).
These spot checks support compatible product lines, not exact barcode
binding for every regional SKU, pack or condition.

Actual discrepancies matter: a strict Redragon K530 PRO pair names red
versus brown switches ([manufacturer distinguishes them](https://redragonshop.com/products/draconic-k530));
one additional TP-Link pair describes powerline versus a
[TL-WA860RE range extender](https://www.tp-link.com/us/home-networking/range-extender/tl-wa860re/);
a USB audio adapter pair differs in stated cable length. Ambiguous game
media (download code vs cartridge), color and pack counts must also be
resolved, not guessed. This is a contextual title inspection rather
than an independent blinded estimate of matching accuracy. It supports
Ahnaf's observation that many apparently mismatched titles are genuine
common-product leads. Neither the 47 nor 798 is an admitted deck count.

### Access and exclusion implications

The [November 16 Croatian rule, Article 3(2), (6) and Article 5](https://narodne-novine.nn.hr/clanci/sluzbeni/2026_11_132_1584.html)
requires accessible machine-readable retail price lists, with an
archive minimum of 15 days after replacement. Availability is not a
required field in that updated schema. Thus the observed stock-less
exports and short retention are not collection-code failures.
The regulation enables automated price reads but does not by itself
establish indefinite anonymous archival access or redistribution rights.
[Price.download's documentation](https://price.download/en/api)
describes key-based access, even for the free tier, and
[history](https://price.download/en/api/history) describes changes and
carried-forward prices, not independent daily stock observations.
No key was requested, no account was created and no API call made.
Do not substitute that history for verified daily seller inventories.

The four source bytes are temporary local inputs; the prior December 23
raw sources were not present in this run's scratch workspace. Do not
claim that receipt hashes alone reconstruct data. A **private
exclusion-only checkpoint** named `Track-A webshops exclusion witness
2026-12-28.json` was saved in the owner's Library (18,529 distinct
canonical barcode digests covering all valid barcode fields from these
four files, including discarded rows and disagreements; SHA-256
`ca1105dd8a57d444f204f890c94c9881120549b7b729bbfac4fd83f6e446116f`).
It contains no prices, titles, offers or raw identifiers. It is
not a public artifact, a complete historical exclusion register, a
reviewer access route, or permission to deposit the exports.
For a future lock, recover prior immutable cohorts' exclusions or
prove disjoint product families; test each proposed canonical key
against the private witness using the documented transform. Do not
expose the witness or author-linked storage identifiers in anonymous
materials.

Reproduce the fourth screen with the same command as above, substituting
`croatian-webshop-read-04.json` and its four exact CSV files.
Two offline runs are byte-identical (aggregate SHA-256
`67aaa4119c8eab191cec9b3c56956b4f1ab31c57f2be09d9384ee7c0009a7bbb`).
Thirteen targeted synthetic tests and Ruff pass. Previous schemas and
strict matching semantics remain intact (the prior raw inputs were
not available locally to rerun). No policy scores calculated. Before
additional collection, narrow to a new seller demonstrably publishing
both online availability and overlapping model families, or a new
immutable licensed longitudinal source. A different market or posted-
price-only design cannot silently substitute for the prospective
online-availability estimand. Preserve the original historic evidence
and do not repeat unchanged sample files.

## December 29 · four and five online sellers

**Development only.** The [receipts](../research/croatian-webshop-read-06.json)
pin five newly accessed December 29 webshop CSVs and the sequence of
decisions. The [aggregate](../research/croatian-webshop-feasibility-06.json)
contains no listing text or offer prices. Eleven paced GETs on December 30
UTC yielded ten HTTP 200 responses and one upstream 503 connection timeout
before headers at ADM's index. No retry, redirects or explicit refusals.
The five CSVs total 7,420,151 bytes. Transfer times ranged from 3.01 to
3.53 seconds per CSV. These are archive reads, with no estimate of
individual seller response time or billing.

| Online archive | Displayed local time on Dec 29 | Registered operator | Positive candidates |
| --- | ---: | --- | ---: |
| [Centar](https://www.centar-tehnike.hr/cjenik-proizvoda/) | 01:22 | [Centar Tehnike](https://infobiz.fina.hr/tvrtka/centar-tehnike-d-o-o/OIB-95735819993) | 8,595 |
| [Tehno-mag](https://tehno-mag.hr/cjenik-proizvoda/) | 04:24 | [Tehno-Mag](https://infobiz.fina.hr/tvrtka/tehno-mag-d-o-o/OIB-74887997071) | 1,636 |
| [Bukal](https://bukal.hr/cjenik/) | 06:01 | [Bukal Elektronika](https://infobiz.fina.hr/tvrtka/bukal-elektronika-d-o-o/OIB-42520462368) | 2,783 |
| [Sokoli](https://shop.sokoli.hr/cjenici/) | 09:30 | [Sokol Info](https://infobiz.fina.hr/tvrtka/sokol-info-d-o-o/OIB-93439603835) | 7,372 |
| [Zola](https://zola.hr/cjenik) | 17:16 | [Zola](https://infobiz.fina.hr/tvrtka/zola-d-o-o/OIB-18687961705) | 603 |

These are separate publication times on a common local date. Simultaneous
purchasability, checkout costs and physical inventory remain unknown.
The Tehno-mag index identifies the operator, as do the [Sokoli contact
page](https://shop.sokoli.hr/kontakt/) and [Zola terms](https://zola.hr/uvjeti-kupnje).
All five OIBs differ. No member or representative overlaps in the FINA
records inspected. Ultimate control, warehouses and upstream suppliers
remain unverified.

### Selection sequence

Tehno-mag's export had an explicit availability column. In the targeted
check it and Bukal reported the black GH-2444 PEACOCK-2, EAN 3858894507436.
Bukal also carried the separate white code. Centar's similar black and
white PEACOCK titles omit the revision suffix, lack barcodes and indicate
unavailability. Do not infer a PEACOCK-2 match. PLB-4269T-2 did not yield
the targeted Tehno-mag match. The related PLB-5948T-2 illustrates a
second problem. Even with the [same barcode](https://smit-electronic.hr/en/sbox-plb-5948t-2-tv-wall-mount),
Tehno-mag's title specifies 90 inches and 70 kg while Bukal and Centar
give 100 inches and 75 kg, consistent with the [brand specification](https://sbox.biz/hr/zidni-stalak-sbox-plb-5948t-2).
Exclude the unresolved revision. No ADM observation was carried forward.

A separate **post hoc** check used one previously studied product outside
the two Šmit brands. The black Epson 101 C13T03V14A had the same barcode
and positive availability in the three files. Two further stores with
declared dated online archives and a matching model were screened for
this product only. Sokoli was positive. Zola explicitly marked it
unavailable. Only after this four-way result did we run a separate
exploratory overlap analysis offline on the five existing files. The
source selection favors this product family. Do not estimate population
match rates or policy effects from it.

### What survived the screen

Among 51,488 rows, 20,989 seller–GTIN candidates had a unique valid
barcode within source, a title and local identifier, positive price,
no indicated promotion and affirmative availability. Sokoli requires
agreement among populated barcode fields and EUR. Zola requires a goods
row and uses its status field. The respective counts at exactly three,
four and five sellers were 88, seven and one. Upper-median price bands
among these 96 were 41 below EUR 25, 42 from 25 to below 100, 12 from
100 to below 500 and one at least 500. Every four-plus case fell below 25.

Each manufacturer link gives model, color and nominal bottle size. EAN
agreement is from the dated files. The references do not independently
verify every barcode, pack or listing.

| Epson bottle | Black | Cyan | Magenta | Yellow |
| --- | --- | --- | --- | --- |
| 101, 127 ml black and 70 ml colors | [C13T03V14A](https://www.epson.hr/hr_HR/proizvodi/ink-and-paper/potro%C5%A1ni-materijal-tinte/101-ecotank-black-ink-bottle/p/22054) | [C13T03V24A](https://www.epson.hr/hr_HR/proizvodi/ink-and-paper/potro%C5%A1ni-materijal-tinte/101-ecotank-cyan-ink-bottle/p/22055) | [C13T03V34A](https://www.epson.hr/hr_HR/proizvodi/ink-and-paper/potro%C5%A1ni-materijal-tinte/101-ecotank-magenta-ink-bottle/p/22056) | [C13T03V44A](https://www.epson.hr/hr_HR/proizvodi/ink-and-paper/potro%C5%A1ni-materijal-tinte/101-ecotank-yellow-ink-bottle/p/22057) |
| 103, 65 ml each | [C13T00S14A](https://www.epson.hr/hr_HR/proizvodi/ink-and-paper/potro%C5%A1ni-materijal-tinte/103-ecotank-black-ink-bottle/p/22804) | [C13T00S24A](https://www.epson.hr/hr_HR/proizvodi/ink-and-paper/potro%C5%A1ni-materijal-tinte/103-ecotank-cyan-ink-bottle/p/22805) | [C13T00S34A](https://www.epson.hr/hr_HR/proizvodi/ink-and-paper/potro%C5%A1ni-materijal-tinte/103-ecotank-magenta-ink-bottle/p/22806) | [C13T00S44A](https://www.epson.hr/hr_HR/proizvodi/ink-and-paper/potro%C5%A1ni-materijal-tinte/103-ecotank-yellow-ink-bottle/p/22807) |

Bukal, Centar, Sokoli and Tehno-mag cover all eight. Zola adds only
103 black. The 33 retained titles all identify Epson, the model and
the expected color. Twenty-five give the expected volume. Tehno-mag
omits it in all eight titles. None have a title repeated verbatim after
normalization across all four stores. Bukal's brand column is blank on
all eight, yet its titles agree exactly with Centar's on each.

Across 96 products, 80 include both Bukal and Centar and 44 of these
share their normalized title. Counting the pair as a single possible
feed on **every** product reduces coverage at three or more clusters to
24, including only one with four. This stress test does not establish
common sourcing. The eight color variants span two families of one
brand and provide little independent variation for estimating effects.

### Reproduction and exclusions

With the five private CSVs named by receipt source, run from the root.

```sh
python -I -S scripts/audit_croatian_webshops.py --receipts research/croatian-webshop-read-06.json --input "$PRIVATE_DIR" --output "$PRIVATE_DIR/check.json"
cmp "$PRIVATE_DIR/check.json" research/croatian-webshop-feasibility-06.json
```

An independent implementation using positional columns and a separate
check-digit calculation reproduced the seller multiplicities and checked
the 33 model/color cues on the same bytes. This is an internal check.
The [Croatian rule](https://narodne-novine.nn.hr/clanci/sluzbeni/2026_11_132_1584.html)
allows automated collection and provides for 15 days of archive access
after replacement. It does not establish enduring access or the right
to redistribute the exact inputs for [Track A](https://onlinelibrary.wiley.com/page/journal/15405915/homepage/call-for-papers/agentic-era-decisions).

The private `Track-A webshops exclusion witness 2026-12-29.json` contains
36,991 canonical digests using the December 28 convention, including
discarded rows. Its SHA-256 is
`de8989bd368f346fcef6b90ff56fe6e0732f60d82f2f9e135f35a3306869c3e7`.
The December 28 checkpoint already includes 6,081 of those identifiers,
48 of the 96 three-plus cases and all eight four-plus cases.
Exclude the union and review products without usable barcodes separately.
This private exclusion aid cannot reproduce the offers. No new empirical
claim, policy evaluation, prospective enrollment or currency change.

## December 30 · personal care and price dependence

**Development only.** Three new online sources have 251 candidate GTINs
with positive availability, the same brand and the same stated volume.
None occurs in the December 28 or 29 webshop exclusion checkpoints.
All now belong to development. No seller or product has been admitted to
confirmation. Earlier pilots and archives are outside this comparison.

### Retrieval and selection

The [plans and receipts](../research/croatian-webshop-read-07.json) cover
nine anonymous HTTP 200 responses, without redirects, retries or refusals.
One online file per participating operator was selected for December 30,
2026 in Zagreb. The three stock-bearing CSV transfers took 5.73 to 19.39
seconds each, including download. These are archive latencies. There is
no observed per-offer latency or billing. Publication times differ and
do not establish simultaneous orderability.

| Index | Time | Rows | Retained within brand screen | Operator evidence |
| --- | ---: | ---: | ---: | --- |
| [Mandis](https://mandispharmljekarne.hr/cjenik-proizvoda/) | 02:08 | 9,196 | 495 | [Terms](https://mandispharmljekarne.hr/upload/cms/webshop_terms/uvjeti-kupnje-280325-111206.pdf#page=1) and [FINA](https://infobiz.fina.hr/subjekt/mandis-pharm-ljekarna-zagreb/OIB-07406857929) |
| [Prima](https://ljekarne-prima-farmacia.hr/cjenik-proizvoda/) | 01:16 | 6,746 | 440 | [Contact](https://ljekarne-prima-farmacia.hr/kontakt/) and [FINA](https://infobiz.fina.hr/subjekt/ljekarne-prima-farmacia/OIB-55199637900) |
| [Salus](https://ljekarnaonline.hr/cjenik-proizvoda/) | 01:16 | 7,252 | 483 | [Contact](https://ljekarnaonline.hr/kontakt/) and [FINA](https://infobiz.fina.hr/tvrtka/ljekarna-salus/OIB-04020846922) |

The three operator names and registry identifiers differ. Prima's
[terms](https://ljekarne-prima-farmacia.hr/upload/cms/webshop_terms/uvjeti-kupnje-261120-140946.pdf#page=1)
print 55199637990. Its contact page and FINA agree on 55199637900
at the same named operator. Count only one Prima. Salus lists its
[founding history](https://ljekarnaonline.hr/en/about-us/), but the
public FINA member section checked was blank. Do not treat distinct
operators as independently verified ultimate owners.

The initial check separated Curaprox CS 5460 single, triple and Ortho
packs. Several Salus rows with similar names lacked a barcode. No code
was filled from another store. All three files had explicit stock for
the following separate Cicaplast variants. External references corroborate
product identity only. The availability flags come from the dated files.

| EAN | Reference | Title check |
| --- | --- | --- |
| 3337875816809 | [B5+ 40 ml](https://www.dm.hr/p/d/1906849/la-roche-posay-umirujuci-cicaplast-baume-b5-balzam) | No SPF number in the three titles |
| 3337875816847 | [B5+ 100 ml](https://www.dm.hr/p/d/2275017/la-roche-posay-cicaplast-baume-b5-balzam) | Different volume and code |
| 3337875876940 | [SPF 50, 40 ml](https://www.vidal.fr/parapharmacie/cicaplast-la-roche-posay-baume-b5-spf-50-ultra-reparateur-apaisant-165116.html) | All three titles specify SPF 50. The plus sign is inconsistent. Preserve the formulation question. |

Two additional operators were checked for a fourth online source.
[Galešić](https://ljekarne.hr/cjenik-i-arhiva/) published a dated 13:58
CSV without an availability field. Stopped at its header. The latest
online file linked by [Kos](https://apotekos.com/cijene/) was dated
December 23. No CSV was requested there. Neither observation means
out of stock.

### Matching and dependence checks

The broader brand screen was chosen after the initial inspection. It is
a diagnostic with purposive selection, unsuitable for population rates.
The [offline audit](../scripts/audit_personal_care.py) uses the existing
GTIN check and discards duplicate keys before filtering by brand. It
requires item units, a local identifier, a positive retail price at
cent precision, no promotion flag or promotion name, and explicit
availability. Its ten named personal care brand labels yield 304
three-way candidates. Fifty have missing or ambiguous volume or possible
bundle cues. Three have contradictory volumes, including Hydraphase
HA UV Light (40 versus 50 ml), Hyalu B5 SPF 30 (40 versus 50 ml) and
CeraVe Vitamin C cleanser (236 versus 237 ml). The
[manufacturer catalog](https://nl.lorealdermatologicalbeautypartnershop.com/default/nav-brand-la-roche-posay-brand-page-facecare-hydraphase)
supports 40 ml for Hydraphase 3337875846110. The two conflicting rows
at Prima and Salus have the same retail price, but their unit prices
imply different volumes. Keep the conflict excluded.

Of the [remaining 251](../research/croatian-webshop-feasibility-07.json),
224 have three different normalized titles and 27 have two. None has
one identical normalized title across all sellers. Median posted prices
fall below EUR 25 for 136 and from EUR 25 to below EUR 100 for 115.
Agreement on brand, code and volume does not establish formulation,
shade, bundle, fulfillment or delivered cost.

[L’Oréal](https://www.loreal.com/en/usa/news/group/loreal-groupe-appoints-christina-fair-as-president/)
accounts for 177 candidates through Vichy, La Roche-Posay and CeraVe.
Dropping these leaves 48 Eucerin and 26 Bioderma. Checked the lowest
and highest canonical identifiers of each remaining brand against
[Eucerin Acute Lip 10 ml](https://www.eucerin.it/meta-pages/~/media/b998a7b052334cdcb5bf436e9cce49e9.ashx#page=6),
[pH5 250 ml](https://www.lilly.rs/eucerin-ph5-losion-za-telo-250ml-520599),
[Hydrabio Perfecteur 40 ml](https://www.vidal.fr/parapharmacie/bioderma-hydrabio-perfecteur-spf-30-emuls-soin-hydratant-lissant-booster-d-eclat-169274.html)
and [Hydrabio Hyalu+ 30 ml](https://www.vidal.fr/parapharmacie/bioderma-hydrabio-hyalu-serum-251001.html).
Only Prima explicitly calls pH5 Light. Keep its revision unresolved.

Prima and Salus have identical posted prices on 124 of 251 candidates,
including 34 of the 74 outside L’Oréal. Each pair involving Mandis
matches on six. Only five have three identical prices. All three
publication pages credit Marker.hr for site development. Common software
and price ties do not establish common inventory or coordinated pricing.
Collapsing even one pair as a dependence sensitivity eliminates all
three-group coverage in this panel. A fourth source with a distinct
supply path matters more than further dates from this same panel.

### Reproduction and access

Name the three private files mandis.csv, prima.csv and salus.csv.
The offline check requires their recorded hashes and never queries a shop.

```sh
python -S -m scripts.audit_personal_care "$PRIVATE_DIR" research/croatian-webshop-read-07.json > "$PRIVATE_DIR/check.json"
cmp "$PRIVATE_DIR/check.json" research/croatian-webshop-feasibility-07.json
```

A separate positional CSV parser with SQLite grouping reproduced the
251 candidates, price multiplicities and pair counts on the same bytes.
This is an internal cross-check. The private exclusion checkpoint
`Track-A webshops exclusion witness 2026-12-30.json` includes 10,736
distinct digests from the three stock-bearing sources, including
discarded rows, using the December 28 convention. Its SHA-256 is
`720c20925efa1d01d3fc52dc96ce30af5c270a62080b1461b69ca6f4b043df5e`.
It cannot resolve items without codes or reproduce offers.

[Article 3(6) and Article 5](https://narodne-novine.nn.hr/clanci/sluzbeni/2026_11_132_1584.html)
provide for archive access for 15 days after replacement and automated
price retrieval. No permanent anonymous access or redistribution grant
was established. Keep the files outside the public PR and claims.
