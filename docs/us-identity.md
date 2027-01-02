# What the historical title flags mean

December 31 · development audit on the original September USD data

The unit behind a flag is a seller code across its observed dates. The flag
requires at least one same-day pair of unambiguous, nonempty reference titles
with zero shared lowercase English alphanumeric tokens. A flag alone does
not identify the wrong seller. Missing titles cannot trigger this test.
Reference titles come from September 2 and can describe a parent listing.

| Among 1,381 held-out codes | Disjoint pair | No disjoint pair |
| --- | ---: | ---: |
| Total | 950 | 431 |
| Numeric code of at most five digits | 852 | 20 |
| At least one missing, ambiguous or tokenless reference | 77 | 103 |
| Two equal normalized titles plus a disjoint title on one day | 286 | 0 |
| Standard GTIN length and valid check digit, excluding constant strings | 1 | 19 |

Rows overlap. A short code is a warning about possible local reuse. A check
digit cannot verify that a merchant assigned the code correctly. A disjoint
pair can be a translation, and shared words can conceal a different product.
For example, one code spans apparel, a fruit tree and a flowering shrub.
Another has a journal described using several different titles.

## Price-blind review queue

Require the same code. Retain the original generic-service exclusions.
Normalize case, selected units and punctuation, including one encoding
artifact for a trademark symbol. For nonidentical token sequences require
matching multisets of numbers and the listed variant indicators, then
at least three meaningful common words and 75% token-set overlap. For
checksum-shaped codes also allow containment with two meaningful common
words. Require every pair to pass. Never join through a chain of partial
matches. These are exploratory heuristics chosen after inspecting examples.
The variant list is incomplete, and model punctuation or token order can
matter. Do not promote the queue to a verified sample.

| Mutually exclusive outcome | Codes |
| --- | ---: |
| Original normalized title match retained | 47 |
| Additional candidates across all observed sellers and days | 42 |
| Additional candidates with a compatible same-day triple only | 6 |
| Unresolved | 1,286 |

All 48 additions came from the 431 codes without a disjoint pair. None
of the 950 produced a qualifying triple under these rules. The search
checks subsets only within a date. A compatible triple authorizes no
inference about the other sellers. Never use a whole code to select prices
for subset candidates. Preserve matching pairs separately from tests of
whether to request a third quote.

The historical split has now been inspected. For any future evaluation,
freeze matching on separate development records, check manufacturer model
and exact variant, pack, condition, seller ownership and price provenance
without looking at savings. Audit both accepted and rejected records.
This audit leaves all earlier price comparisons unchanged.

Run `python -m scripts.us_identity` and compare with
[the aggregate output](../research/us-identity.json). The script uses
prices only to reproduce the existing positive-price inclusion filter.
Run `python -m pytest tests/test_us_identity.py` for the synthetic checks.
