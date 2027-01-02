# Croatian public price lists · December 27 feasibility

This is a development-only source screen. It is not the US online quote
sample, a checkout or stock study, or a test of a stopping policy.

## Permitted access and scope

The Croatian [price-list rule, NN 132/2026, articles 3, 5–7](https://sredisnjikatalogrh.gov.hr/wh/sdurdd-pprh/narodne-novine.nn.hr/clanci/sluzbeni/full/2026_11_132_1584.html)
took effect November 17, 2026. It explicitly requires machine access to
published retail prices, specifies CSV/XML and product identifiers, and requires
availability of superseded price lists for 15 days. The published fields do
not require inventory. The [ministry guidance, page 5](https://savjetodavna.mps.hr/wp-content/uploads/2026/11/Brosura_sidrene-cijene2026.pdf)
also identifies webshops as distinct price-list locations.

DobarKod's [Cijene API documentation](https://www.cijene.dev/docs/) explicitly
includes scientific research under noncommercial use, allows downloading daily
archives without accounts, and documents the meaning of the availability field:
1 = available, 0 = unavailable, blank = unknown. Its
[terms](https://cijene.dev/uvjeti-koristenja/) permit use of the data but do not
warrant accuracy. The code's AGPL license is not a blanket license for all
upstream merchant records. Do not redistribute raw records or assert durable
deposit rights. The archive is an aggregator of merchant-posted EUR price lists
for Croatian stores; prices are not necessarily executable online quotes, and
availability, fulfillment and per-merchant request costs are distinct.

## Bounded collection

The plan was written before querying: one documented anonymous
`https://api.cijene.dev/v0/list` GET, then the exact advertised ZIP files for
November 20 and December 23 (ordinary weekdays, after the schema change,
33 days apart). No repeated dates, authentication, payment, redirects or
retries. The manifest returned 592 dated archive entries from May 15, 2025
through December 27, 2026. Both downloads returned HTTP 200 and exactly the
listed lengths (242,317,405 and 388,545,151 bytes); no refusal. The plan,
provider update times, actual byte lengths, receipt times and SHA-256 digests
are in `research/cijene-archive-plan-01.json`. Archive bytes were retrieved
on December 27, not observed by this project on the two listed dates.
These were two GETs of aggregate files, not seller-level request latency.

The publisher describes daily archives as mutable as late data arrive.
An archive at the same URL with a different SHA-256 is a different input.
An independent anonymous download worked at the recorded time; long-term
anonymous retrieval of these exact bytes is not assured. No archive was
uploaded to GitHub. Only aggregate counts, schema checks, pins and hashes
are retained here.

## Price-blind screening

Select one physical location in Zagreb per declared chain, by lexical
store ID on November 20 and require the same ID and normalized address on
December 23. Join store prices to that chain's product IDs; never join
retailer-local product IDs across chains. Require a checksum-valid standard
GTIN and exclude obvious restricted-circulation prefixes and zero IDs.
Reject duplicate store-GTIN records as ambiguous, invalid prices and
explicitly unavailable products. Blank availability is retained solely for
a *posted-price* feasibility count. Use the positive product-price field,
not a special or unit price. No price minimum across sibling stores.

The preselected eight-chain screen collapses Lidl and Kaufland to one
Schwarz group, uses Kaufland without substituting Lidl, and excludes
Plodine from the conservative owner count pending its supplementary
review. Independent sources for the six distinct documented group labels:

| Chain | Group evidence |
| --- | --- |
| Konzum | [Fortenova portfolio](https://fortenova.hr/en/Portfolio/) |
| Kaufland / Lidl | [Schwarz retail divisions](https://gruppe.schwarz/en/who-we-are) and [Croatian Competition Agency, 2025 market study](https://www.aztn.hr/en/trziste-trgovine-na-malo-mjesovitom-robom-u-2025-godini-prihodi-porasli-za-62-posto-koncentracija-trzista-ostala-stabilna/) |
| SPAR | [SPAR International, Croatia](https://spar-international.com/country/croatia-2/) |
| Tommy | [November 2026 consolidated financial statements](https://investitori.tommy.hr/dokumenti/konsolidirani-financijski-izvjestaji-izdavatelja-za-razdoblje-od-osam-mjeseci-2026-godine-i-to-od-1-sijecnja-do-31-kolovoza-2026-godine.pdf), [Zagreb exchange investor presentation](https://zse.hr/UserDocsImages/docs/issuers/ipo/2026%20-%20TOMMY/HR/TOMMY%20d.d.%20-%20Prezentacija%20za%20investitore.pdf?vel=6131344) |
| Studenac | [Enterprise Investors portfolio](https://www.ei.com.pl/en/portfolio/studenac) |
| Eurospin | [Eurospin 2024 sustainability report](https://www.eurospin.it/wp-content/uploads/Bilancio-Sostenibilita-2024.pdf) |

Group mapping is evidence of different corporate groups, not statistical
independence; shared wholesalers, brand promotions and market shocks
remain possible. Strict title-size corroboration requires an explicit
single matching mass or volume in at least three/four titles with no
conflicting parsed size among covered groups. Reject obvious multipack
patterns. A separate exact normalized title screen is intentionally
narrow. Neither screen verifies model/color/edition/condition/pack
identity independently.

| Candidate GTIN screen | Nov 20 | Dec 23 | Present on both dates |
| --- | ---: | ---: | ---: |
| 3+ chain labels | 5,533 | 5,508 | 5,279 |
| 4+ chain labels | 3,332 | 3,341 | 3,190 |
| 3+ documented group labels, one fixed chain/group | 3,637 | 3,647 | 3,533 |
| 4+ documented group labels | 1,980 | 1,978 | 1,923 |
| 3+ matching visible package sizes | 2,897 | 2,886 | 2,807 |
| 4+ matching visible package sizes | 1,580 | 1,581 | 1,537 |
| 3+ exact normalized titles | 80 | 80 | 80 |
| 4+ exact normalized titles | 5 | 5 | 5 |
| 3+ documented groups explicitly available | 0 | 0 | 0 |

For December 23, the 2,886 size-corroborated triples span supplied
(nonexclusive, not harmonized) food, beverages, cosmetics, cleaning and
household categories. For descriptive support only, 249 have an upper
median listed EUR price under 1; 2,111 from 1 to under 5; 364 from 5 to
under 10; 162 at least 10. This is **not** a policy score. Two dates 33
days apart are not a 30-day observed panel or independent fresh sample.
The exact-title and size screens overlap; neither is a nested subset of
the other. No stock claim follows from 5,000+ listed candidates.

### Follow-up stock screen using the same bytes

A separate offline prefix inspection of up to 10,000 price rows per chain
indicated explicit availability in four chains with Zagreb locations on
both days: Dukat, Gavranovic, NTL and Plodine. Screen only these four
chains using the same store pin and join rules. The
[NTL group description](https://ntl.hr/ntl-grupa/) shows shared ownership
and procurement relationships with Gavranovic and others. Collapse NTL
and Gavranovic and choose Gavranovic as the fixed chain.
[Dukat's own history](https://dukat.hr/o-nama/nasa-povijest/) places it
in Lactalis, and [public shareholding reporting](https://www.companywall.hr/tvrtka/plodine-d-d/MMxnReYY/osobe)
identifies Plodine's separate ownership, corroborated by
[2023 family ownership reporting](https://en.lider.media/2023/10/18/family-businesses-heirs-prefer-ownership-without-management/).
Do not infer probabilistic independence.

375 and 245 GTINs respectively reach three chain labels on the two days
(215 both days), but zero reach three after the group collapse. No eligible
stock-backed deck was found in these selected locations. A prefix screen
and these pins do not establish the coverage of every national price list.

## Reproduction and online path

Run from the branch root with the original downloaded ZIPs locally:
```sh
python scripts/audit_cijene_archives.py --spec research/cijene-archive-plan-01.json \
  --output /tmp/cijene-primary.json /private/2026-11-20.zip /private/2026-12-23.zip
python scripts/audit_cijene_archives.py --stock-supplement \
  --spec research/cijene-archive-plan-01.json --output /tmp/cijene-stock.json \
  /private/2026-11-20.zip /private/2026-12-23.zip
```
Compare each output to its corresponding section in
`research/cijene-archive-feasibility-01.json`. Five unit tests cover valid
and invalid identifiers, title units, owner collapse, stock, conflicting
title sizes, store pinning and ambiguity. Two implementations of the
selected-row CSV scan produced identical coverage results; the final
version sorts category ties deterministically.

The next evidence route should target **direct online** merchant-designated
machine-readable price lists, not more dates from the same grocery screen.
Examples verified from merchant documentation: [Digishop](https://digishop.hr/cjenik/),
[Bukal webshop](https://bukal.hr/cjenik/),
[Mobia webshop](https://www.mobia.hr/cjenik),
[Fibar](https://fibar-informatika.hr/cjenici/),
and [Cybershop](https://cybershop.hr/index.php?route=extension/module/digital_pricelist/page).
Cybershop explicitly advertises barcode and availability in its files.
Check disclosures for current condition, stock, delivery basis and
publication dates, and verify separate owners and identifier-level product
references. These are declared price-list endpoints, not a grant to crawl
all product pages. Never equate a public posting requirement with a
blanket permanent redistribution license.

A bounded direct plan attempted only the documented Digishop stable CSV
URL, which returned HTTP 302 and zero bytes. Stopped without following the
redirect per plan; the other two planned requests were not made. This is
not a 401/403/429 refusal. See `research/cijene-webshop-read-01.json`.
Do not re-query that URL unchanged; if pursuing Digishop, use only a
separately documented dated archive link after review. No credentials,
new live Shopify searches, or policy scores. Maintain the original
question and keep all current exploratory records out of confirmation.
Do not replace the estimand with posted brick-and-mortar prices without
author approval. The next complete source must support fresh held-out
product identity, availability and anonymous reviewer reproduction.
