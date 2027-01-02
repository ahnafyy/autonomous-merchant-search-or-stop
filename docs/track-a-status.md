# Track A research log

The working manuscript builds on the open fixed-depth study. Preserve the original
SKU replay for audit only. Do not fit or score confirmatory models on the pilots.
The target is [Decision Sciences, Agentic Era, Track A](https://onlinelibrary.wiley.com/page/journal/15405915/homepage/call-for-papers/agentic-era-decisions).
Use the rolling route if the data need more time.

## December 26, 2026 · live catalog research on hold

**This supersedes all earlier pilot instructions and storefront counts.**
Do not start or repeat a live research run on Shopify Catalog. This applies
to older scripts, branches, scheduled jobs and both catalog interfaces.
The 137 remaining storefronts pass an offline inventory screen only.
Every pin uses a Shopify Storefront Catalog MCP endpoint. No source in
that frame currently has documented approval for this research use.

The platform's [Catalog usage guidelines](https://shopify.dev/docs/agents/catalog#usage-guidelines)
cover Storefront and Global Catalog, limit use to shopping experiences,
restrict retention of prices and availability to ten minutes, and prohibit
systematic collection and redistribution of results. The
[API terms](https://www.shopify.com/legal/api-terms) include MCP servers
and restrict systematic data collection under API Restrictions, item 14.
A public endpoint or a low request rate does not resolve these restrictions.
No separate permission covering collection, analysis, retention and access
by reviewers and future agents was established. This is a prospective hold,
not an HTTP refusal or a conclusion about rights at earlier collection dates.

Both Track A pilot commands reject live mode before opening a plan.
The shared transport also stops before discovery. Mocked tests, offline
inventory inspection and reproduction of historical results remain available.
Do not upload the private draft or expand the historical data release.
Keep all six pilots out of confirmation. Do not change the question to an
offline price replay without author approval. Pending a decision, the next
step is to map each submission claim to inputs with documented reuse rights.
Require independent access before treating any empirical result as ready.

## December 23, 2026

| Evidence | Observation | Use |
|---|---|---|
| September replay | Local codes collide and parent minima can misprice individual variants | Diagnostic sensitivity only |
| [Title pilot](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/51456107816) | 6 calls, 58 variants, zero explicit barcode fields recognized | Retrieval feasibility |
| [Edition pilot](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/51456515213) | 20 calls, 17 returned variants, 16 candidates, 4 explicit binding matches | Retrieval feasibility |

The pilot inputs are in research/pilots. The recorded summaries and numeric
measurements in data/pilots are the derived workflow outputs. Run IDs identify
the exact collectors. Both recorded zero refusals. The first summary digest
covers measurements.json and the second covers editions.json. The data contain
no customer records, credentials or unfiltered merchant responses. The observed
latencies measure a search request, excluding capability discovery, pacing and
model reasoning. Zero catalog results are observable outcomes. Unknown spend
must stay null. A fingerprint is a binding to metadata, not proof of equivalence.

## Next work

1. Check open branches, CI and the previous pilot artifacts before a new batch.
   Record newly refused hosts and associated storefronts permanently in the denylist.
   Respect the existing eligibility inventory, recheck declarations and use small
   separate, immutable plans. Never trigger a new batch by editing a completed plan.
2. Obtain independent edition or manufacturer evidence, explicit pack, condition,
   option and corporate identity checks. Blind to price and split. Require a stable
   adjudication record per fingerprint. Keep conflicting and missing signals out.
   Confirm rights to release the derived records before treating them as Track A inputs.
3. Run a development cohort across price ranges, including products with more than
   three sellers. Measure unrelated service charges separately from requests.
   Collect new products rather than padding the sample with permutations and dates.
4. Use the development cohort to choose a minimum relevant effect and simulate
   the required number of products. Freeze design, split IDs, sequential and
   batched costs, decision criterion, dependencies, random seeds and stopping
   rule before releasing outcomes for independent assessment. No formal
   preregistration or confirmatory scoring has occurred.
5. Rebuild the claim ledger, paper, anonymous artifact and displays. The anonymous
   PDF target hides the byline only. Check all metadata and supplementary files.
   Never upload the repository itself as a blinded supplement. Review the AI
   disclosure and licensing language before any submission.

## Reproduction

Use the dependency installation in CI. Run `paperkit validate`, `paperkit build`,
`paperkit build-paper`, then `cd paper && latexmk -pdf anonymous.tex`. The audit
resamples whole product codes. The exact pair diagnostic uses each unordered
pair once. The secondary bootstrap uses Python random.choices and the fixed
seed in research/track-a.json, so its endpoints can differ slightly from
earlier independent runs. The active decision model and its JavaScript
counterpart still encode the historical policy.

## Development replay, PR after the first Track A draft

The Python module `autonomous_shopping_optimizer.prospective` is exercised with
synthetic prices in `tests/test_prospective.py`. No development or confirmatory
effect estimate exists yet. To exercise it, run `python -m pytest tests/test_prospective.py`.

Feed each day's reviewed outputs of `build_reviewed_decks` to `compare_reviewed`
as lists of calibration and evaluation decks, together with a seed, order count
and reveal limit as in the tests. Evaluation requires different products observed
after all calibration dates. Enforce the external split manifest and all
exclusions before calling this function. No one should relabel pilot observations
as reviewed inputs.

A Schedule charges cents per call and cents per round. Width one is serial.
Larger widths model equal-duration calls, all paid for at launch. Batch decisions
observe the whole returned batch. Any fixed cap may end with a smaller batch.
The adaptive arms learn by backward comparison with realized continuation loss,
with equal total weight for each calibration product. Both have a 5% relative
price grid. The richer arm adds base-two bins of incumbent cents and incremental
charge divided by incumbent price. An unseen state stops. Report its frequency.
Refit for each objective. Only the original serial comparator retains its
historical normalized training rule. Its descriptive point estimate is separate.

The paired 95% interval resamples whole products independently on the two sides,
refitting the adaptive policies and choosing the cap again. It targets only the
scale-aware versus fixed contrast and conditions on merchant coverage. Use
`company_influence` to omit one owner at a time, reapply the three-seller minimum,
regenerate orders and refit. A missing result indicates too few surviving groups.
This diagnostic cannot establish merchant-independent sampling. The planning
simulator estimates conditional precision only. Before locking a sample size,
include calibration variability and owner dependence in the design simulation.

## Third pilot, held out of policy scoring

[Run 51459777103](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/51459777103)
completed 25 searches for five new editions at five sellers on December 23.
It returned 25 candidates. Ten identified the expected binding in title or
option text and 20 supplied a same-store listing link retained by the filter.
The median catalog request took 272.47 ms. No refusal was recorded.
No quote is authorized for scoring. Neither an explicit new condition nor an
explicit single-pack field was recognized. The identity and quote files in
data/pilots/books-03 are separate to facilitate screening. Both are public
development data. Separation alone does not establish independent blinding.

The ISBN Agency [distinguishes edition and product form](https://www.isbn-international.org/index.php/node/10).
A SKU matching the publisher's ISBN is still a merchant-local field. Two example
listings for Educated, [Past Forward](https://pastforward.org/products/educated-a-memoir-9780399590528)
and [WR Book House](https://www.whiterainbookhouse.com/products/educated-tara-westover-9780399590528),
show the paperback and ISBN on a product page. These spot checks do not verify
pack, condition or owner independence. No third seller has been adjudicated.
The next stage must record evidence separately for each listing and seller.

The first three pilots checked scalar variant identifiers. The third also
checked plain string descriptions. These historical counts measure parser
coverage. They cannot exclude signals in arrays or nested fields, as in
the [catalog specification](https://ucp.dev/2026-04-08/specification/catalog/).
The raw responses were discarded. Preserve these outputs and use new products
for the updated parser. Do not add this development run to the two original
manuscript pilots without updating the claim ledger and build together.

## Fourth pilot and current handoff

[Run 51460898196](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/51460898196)
used structured descriptions and typed barcodes, with three new editions and
four storefronts. The 12 requests produced 12 candidates and zero refusals.
All records contained descriptions and an author match in metadata. Six titles
or options and three other descriptions mentioned the expected binding.
Each edition thus had a binding signal at three domains. Six descriptions
also included the ISBN. There were no explicit variant barcodes detected.
No structured condition or single-pack signal was captured. No offers are
admitted to the policy comparison. None of these results identifies the effect
of changing the parser because query and merchant composition also changed.

For a price-free task list, run the following from the repository root with
the local Python package installed.

```python
import json
from pathlib import Path
from scripts.review_packets import review_queue

records = json.loads(Path("data/pilots/books-04/identities.json").read_text())
queue = review_queue(records)
```

The initial four pilots comprise 63 search requests. The development data
are publicly linked so independent blinding cannot be assumed. Keep all 12
queried editions out of confirmation. Retain every new refusal even if no
products are returned. Use the existing store whitelist and denylist.

Before increasing volume, obtain product-page or independently corroborated
evidence for condition, pack quantity, edition, selected option and company.
A request for one unit does not establish how many items it contains. Do not
convert missing labels to new. A content fingerprint is distinct from a
reviewer decision. Keep the raw identity fields needed for later adjudication
only where permitted, with a release-safe identifier and citation trail.
The current price-free queue is a screen. It does not create reviewed decks.
Record each decision with a stable review ID, the matching canonical key,
the company's canonical ID and separate listing, ownership, option, condition
and pack references. Validate the handoff from adjudication to analysis on
development products before freezing any study. Include owner dependence and
pilot attrition in sample planning. Seek non-book comparators only among
eligible merchants. Stop repeating feasibility pulls that cannot resolve
these deficiencies. The current manuscript reports all five runs as retrieval checks only.

## Internal review package

The [call for papers](https://onlinelibrary.wiley.com/page/journal/15405915/homepage/call-for-papers/agentic-era-decisions)
allows rolling Track A submissions. The January 15, 2027 fast-track date
does not justify shortening the evidence plan.

After rebuilding the evidence and both PDFs, run
`python -m scripts.track_a_draft --out ../review-draft`
from the repository root, using a new directory. The checker uses Poppler's
pdfinfo and pdftotext. It verifies the archived checks, split, digests,
bibliography keys, note length and common identifying strings. It stages
the anonymous PDF, a structured study file with historical parameters,
a reasoning file, the note and an offline historical checker. The output is an internal draft. It does not
ship the raw data, release code or a signed public-deposit commitment.

Revisit the references and visual rendering, supply a permitted anonymous
input-access path and test the reproduction independently before submission.
The global catalog layer currently loads an archived report. Its upstream
collection has not been regenerated. Keep the draft cover letter and disclosure
worksheet outside the anonymous supplement. Confirm all author attestations
and the permitted license before using the cover letter.

## Future development batches

All five batches remain ineligible for policy evaluation. In particular,
the split archives from books-03 and books-04 lack the option and model
comparison fields required for a reviewed replay. Do not retrofit those files.
The pilot collector now adds equality checks for normalized brand, model,
selected options and sale basis, along with identifier checks and a per-store
variant token. Hashes can be linkable and must still pass a release review.

The next high-value step is to establish independent evidence of seller
ownership and of a single new copy for the same edition before expanding
the sample. A check of general store descriptions did not resolve either
condition or quantity for the fourth pilot. Missing evidence remains unresolved.
An access problem in a search index does not establish a merchant refusal.
Keep the declared-catalog access limits in data/ucp/README.md.

For a new development run, save the exact SHA-256 of summary.json outside the
batch when it is collected. Give the reviewer only identities.json and the
references. Freeze one decision per packet ID, including exclusions. Each
entry must give the original fingerprint, a unique review_id and a decision
of match, exclude or unresolved. For a match, record the key as isbn13:
followed immediately by the 13 digits. Supply company_id, condition new,
integer pack 1, and all eight verifiable references. These are evidence
for the listing, company_evidence, identifier_evidence, author_evidence,
binding_evidence, condition_evidence, pack_evidence and option_evidence.
The separate companies map must link each domain to its canonical owner.
Independently verify the sources. A nonempty reference alone proves nothing.

After freezing these inputs, load both halves together with
`scripts.review_handoff.development_decks(folder, summary_sha256=pin, decisions=decisions, companies=companies)`.
The loader validates the batch, quote times, review bindings and public
comparison attributes. It reports exclusions and drops duplicate owners
and conflicting groups. It labels its outputs as development only. The
prospective evaluation rejects these identifiers. A separate, independently
locked evaluation is still required.

Run `python -m pytest tests/test_review_handoff.py` offline. The synthetic
test compares the derived observations with the raw variant pipeline and
exercises rejection paths. It contributes no market observations.

## Targeted condition pilot

The fifth pilot covers one previously unqueried paperback and four eligible
catalogs. [The publisher](https://www.penguinrandomhouse.com/books/330912/the-48-laws-of-power-by-robert-greene/9780140280197/)
identifies ISBN 9780140280197. [Past Forward](https://pastforward.org/collections/recommended/products/the-48-laws-of-power-9780140280197)
lists that ISBN and binding. [Ergodebooks](https://ergodebooks.com/products/the-48-laws-of-power-new)
labels a listing new. [An AbeBooks listing by Massive Bookshop](https://www.abebooks.com/48-Laws-Power-Greene-Robert-Elffers/32274508663/bd)
labels the edition new on that marketplace. These observations inform where to
look. The marketplace condition alone does not establish the condition of a UCP
offer for the same title. The run checks for explicit variant-level fields and
whether a seller's condition label is detectable without retaining the title.
The four queries are development work for the new archive and stay out of
confirmation. The retrieval table includes this run.

Stationery remains a candidate for a new category. Tombow identifies its silver
round MONO Zero as model 57305. The Analog Stationer provides a matching model
code. St. Louis Art Supply and Tokyo Pen Shop both list the product family but
are on the existing denylist. No new requests were sent to them. This candidate
does not yet have three eligible independently owned sellers.

[Run 51488422675](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/51488422675)
finished on December 23 Central time (December 24 UTC). All four catalog
requests succeeded and returned one variant apiece. Three passed the
initial edition screen. Median catalog search latency was 304.745 ms.
The archived summary's SHA-256 is
`a80e0896f374c98f481fca636a8052f52dea1e4f3b6890904d183e7a504e88f8`.
No refusal was recorded. Billing remains unknown.

The Ergodebooks result had a new-condition suffix in its title but its
merchant-local SKU did not match the target ISBN and no supported barcode
was detected. It failed the initial edition screen. The other three
passed the screen using the ISBN-shaped SKU and title match. Two also
repeated the ISBN in the description. No offer had structured new
condition or pack quantity. No independent reviewer accepted a match.
Keep every edition from books-01 through books-05 out of confirmation.

Before the next catalog batch, secure listing-specific condition, single
unit, option and legal seller evidence at enough eligible sellers for a
new development product. A legal name or address can help distinguish
storefronts. A shared supplier or feed can still correlate prices. If the
catalog does not carry the necessary fields, prioritize independent
product-page sources with the exact variant identity rather than repeating
the same query pattern. Estimate both the raw count of attempted products
and the reviewed count when choosing the sample. Rebuild the study only
after the development protocol can produce verified groups.

## Sample planning under shared sellers

`scripts.plan_reviewed_precision.simulate` accepts one reviewed development
deck per canonical product, candidate counts for calibration and evaluation,
an objective and cost schedule, and explicit scenario inputs for eligibility,
owner outages and log-price shifts. Set the scenario assumptions before
examining held-out prices. In each simulated study, product templates are
resampled independently in the two waves. Each owner has a persistent price
shift and a separate wave shift and availability draw shared across that
wave's products. Quotes are rounded to cents with a one-cent floor. Products
that lose the required three owners are excluded. Each feasible repetition
refits the stopping rule and retunes the fixed cap before scoring the next
wave. Use the feasibility rate and conditional spread of simulated outcomes
over a sensitivity grid. This is a design diagnostic. It does not substitute
for a locked minimum relevant effect, a design calibrated on verified
development products, a sampling interval for the observed contrast, or an
independent holdout.

The scenario treats product eligibility and owner outages as independent
draws. For the field plan, test scenarios with and without owner shifts,
calibrate plausible ranges using only development data where available and
report any unsupported assumptions. Include enough owners to distinguish
shared-owner dependence from a single volatile catalog. The synthetic test
exercises successful refits and coverage loss. No market-based sample count
can be recommended from the five feasibility pulls.

## Locked primary analysis

The primary analysis entry point is `scripts.locked_reviewed_analysis.run_locked`.
The lock is a separate JSON file to be committed and pinned before evaluation
collection starts, with `version: 3` and `phase: "locked"`. No lock has been
issued for this project. The test fixture's dates, prices, costs and sample
counts are synthetic. A lock should accompany the written inclusion and
exclusion rubric, objective definitions, data access plan and collection
manifest in the same commit.

| Lock fields | What to freeze |
|---|---|
| `frozen_at`, `evaluation_window` | UTC freeze timestamp and two UTC midnight boundaries. The end is exclusive. Scoring waits until the window closes. Put the calibration product-days before the freeze date. |
| `calibration_sha256`, `calibration_products` | Digest of the reviewed calibration deck file and its canonical product list. |
| `evaluation_attempted_products`, `minimum_verified_products` | All products intended for the independent evaluation and the minimum verified count from the design simulation. |
| `product_dates`, `minimum_observed_dates` | Map every attempted product to its planned UTC dates (YYYY-MM-DD). Freeze a minimum number of distinct retained dates justified by design simulation. |
| `pilot_plan_sha256` | Map every archived books pilot plan filename to its SHA-256, including all six baseline plans. Pin any later plans in the same lock. |
| `exploratory_exclusions` | Additional canonical products used during development. The runner also reads the explicit ISBNs in the earlier pilot plans. Include title-based and other exploratory offers that lack a code in those plans. |
| `primary_objective`, `minimum_relevant_difference` | USD or deck-median-normalized loss, with the smallest relevant difference in those units. |
| `primary_schedule`, `maximum_reveals`, `permutations`, `seed`, `refits` | Per-call and per-round cents, batch width, reveal cap, seller-order randomization and product bootstrap settings. |
| `secondary_comparisons` | Named objectives and schedules. Each entry has `objective` and `schedule` with the same fields used in `primary_schedule`. Register normalized loss and parallel alternatives here. |

Use `review:isbn13:<digits>` or `review:gtin14:<digits>` as canonical product
keys. Export reviewed SellerDeck objects as JSON and give the evaluation
bundle `decks`, `accepted_products` and an `exclusions` map with a documented
reason for each omitted product. Include a `missing_product_days` list with
one record for each scheduled slot without a reviewed deck. Include missed
days for retained products and all days for excluded products. Each record
has `product_id`, `date` and one primary `reason` from `MISSING_REASONS` in
the runner. Record any refusal in the permanent source denylist independently
of this accounting. Preserve the per-seller evidence in the private log.
Provide the expected lock digest from the
pre-collection commit and retain the GitHub commit and workflow references.
The helper checks digests, accounting, canonical overlap including ISBN/GTIN
aliases, chronological separation, minimum observed coverage and the frozen
schedule. It returns the primary comparison, owner omission diagnostics and
each declared secondary fit. The recorded calendar duration and the number of
distinct observed evaluation days are separate quantities. The runner also returns secondary-minus-primary adaptive loss when the
two schedules use the same objective. Each refit uses the same calibration
and holdout product resamples and the same seller orders for those schedules.
Different objectives have different units. All intervals are pointwise and
do not adjust for shared owners. Finish the inclusion protocol and independent eligibility review
before issuing a lock.

## December 24, 2026 · sensitivity and retrieval reconciliation

The manuscript and claim tests now cover all five runs above (67 searches).
The last three supplied 41 variant records. Of these, 40 passed the initial
screen and none supplied both recognized new condition and single-copy
quantity. Run 51488422675 completed successfully with no refusals. No repeat
requests were made for this analysis. Keep all five runs out of confirmation.
The [catalog specification](https://ucp.dev/latest/specification/shopping/catalog/)
allows the sale unit to describe a sellable pack. A sale unit alone cannot
establish the number of copies inside it.

For the September diagnostic, the minimum whole-code exclusions that reverse
the two-offer cap versus exhaustive ranking at the modeled $10.21 fee are
170 of 1,381, or 208 if restricted to the 950 title flags. This is an adversarial
subset calculation, unrelated to the probability of an identity error.
Excluding every flagged code still favors the cap at this fee. Fixed prices
and actions make the exact calculation possible. It does not bound the
effect of correcting retained offers or refitting the policy. See the related
[deletion sensitivity literature](https://doi.org/10.1098/rsta.2025.0001).

Local verification included a full historical rebuild, seven claim checks,
69 tests outside the pipeline suite, both PDF builds and the internal draft
bundle. The deletion test covers 10,000 small enumeration cases.

Next, screen explicit variant evidence for condition and pack size, including
conflicts. Identify a distinct declared source or product set with evidence
for at least three independent sellers before another bounded pilot. Retain
the refusal register and avoid repeating the same experiments. Development
data, prospective precision calculations, the signed-off freeze, fresh
observation window and data-access review remain open.

## December 24, 2026 · collector follow-up

The historical manuscript and five-pilot update is on commit
800cb29e5648694e5f5c7bc7964c8c7a6edcb6f6. Its CI runs are
[51533258928](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/51533258928)
(push) and [51533275247](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/51533275247)
(pull request). Neither run requests merchant data.

The prospective collector now checks product and variant fields, mapped
metadata and selected variant options for condition and pack evidence.
Only a literal new label and an unambiguous positive integer count of one
support these two signals. The names of the fields are bound to the review
record. A variation in evidence source invalidates a previous approval.
Mixed condition, conflicting quantity and incompatible sale units prevent
eligibility. Independent evidence and review are still required. No archived
record was reinterpreted with the new parser.

Preflight now propagates a recorded refusal to aliases sharing a pinned
transport. It reads partial progress as well as complete archives. Preserve
both when a job is interrupted. Explicit refusal messages in catalog error
responses are recorded without saving their text. Future runs must check
for any unarchived refusals in the last push job before sending a request.

Local checks passed for 86 tests outside the pipeline suite, lint, offline
edition plan validation and the anonymous staging command. CI also checks
the anonymous PDF and stages the draft in a temporary directory without
uploading that bundle. No new catalog calls, rights determination, lock or
evaluation. Prioritize distinct offers with corroborable condition and pack
evidence. Continue to treat unresolved fields as missing.

## December 24, 2026 · offline historical reconstruction

The collector update at 9be9ec4234a65dd4cd0a60fc41bab21d74f65544 has
[push CI 51533888009](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/51533888009)
and [PR CI 51533899529](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/51533899529).
Both are offline. The new manuscript CI step runs a second implementation
from the temporary draft using the Python standard library in isolated mode.

From the staged directory run
`python -I verify_historical.py study.json INPUT_ROOT`
where INPUT_ROOT contains a permitted copy of the data directory. The checker
validates the 26 input file digests, reproduces the code split and screens,
regenerates randomized seller orders and the 2,000 paired resamples per
screen, and independently calculates offer-pair means by rank multiplicity.
It derives the three fees from the declared workload components and checks
the costs and minimum deletion counts. It uses no project imports or live
requests. The study file now specifies the deck identifier and bootstrap
index conventions needed for exact reconstruction.

An isolated local run reproduced the three all-pair thresholds within
the declared dollar tolerance and all six deletion outcomes exactly.
It checked 1,381 original groups, 431 after removing disjoint titles
and 47 in the strict screen. The note contains 481 whitespace-delimited
words. The checker neither refits learned policies nor validates upstream
merchant assertions. This is an alternative implementation by the same
project, not an external replication.

The [journal call](https://onlinelibrary.wiley.com/page/journal/15405915/homepage/call-for-papers/agentic-era-decisions)
requires future access to the data and anonymity during review. A successful
local run does not demonstrate either permission to share the inputs or a
working anonymous access channel. Audit source-by-source provenance and
access before any submission. The first fresh development cohort, owner
verification, precision planning, design freeze and held-out observations
remain outstanding. Do not substitute additional dates from the archived pilots.

## December 24, 2026 · frozen comparison inputs

The replication work at 934614b5c39db70e2160737c2f2af8257aa29758 passed
[push CI 51534497272](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/51534497272)
and [PR CI 51534511192](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/51534511192).
The new scoring checks require all five initial pilot plans and matching
hashes for the complete frozen archive. Commit any additional pilot plans
before the freeze and canonical exclusions for exploratory products that
were absent from those plans. A synthetic test shows how a serial dollar
primary analysis can be accompanied by a separate normalized fit and a
two-call parallel schedule. It checks the paired parallel-minus-serial
estimate with varying product prices on synthetic data. The runner reports actual observed days in
addition to the elapsed window. There is no empirical lock or result.

Checked the five feasibility jobs' logs and artifact metadata on December
24, including push run 51488422675. All finished with empty refusal lists.
The archived observations remain unchanged. Exact-edition searches in
indexed listings found mismatched bindings, different editions or missing
condition and pack evidence for the new book leads. Publisher and retail
pages can identify different sellable variants of the same title. This
pass did not obtain enough eligible independent sellers to start a live
batch. Use listing-specific evidence and disjoint product codes to design
the next pilot. Keep the seven historical claim checks within their existing
scope.

## Input access audit

The working archive contains 26 pinned input files. The standalone checker
can read all of them from the existing checkout. A new reader needs the
files as well as their hashes. Keep the internal bundle separate from the
public author-identified repository when evaluating reviewer access.

| Inputs | Provenance and access to resolve |
|---|---|
| 10 September daily observation files | Project collection records with seller domain, local code, price and presence. Identify source terms at collection, and assess whether the specific derived price and presence records can be deposited. |
| September 2 expanded catalog | Merchant-derived titles link domains and codes to the screen. Review rights and disclosure separately for the titles. A derived flag alone can rerun deletion logic but cannot reproduce the title screen. |
| Observation quality log | Project-produced date and pipeline evidence. Inspect for identifiers and references before sharing. |
| Archived global-catalog report | Project-produced report from a recovered query prefix. Its retained summaries can be verified as inputs. The original external responses cannot currently be reconstructed. |
| 13 files across five pilots | Original project metrics, edition/search observations and split packets. Verify permitted use of listing-specific URLs and identifier evidence. Document which observations may be redistributed and preserve the disjoint pilot status. |

The repository's code and manuscript licenses do not establish rights to
archive merchant-derived data. The next milestone is an author-independent
read test of a permitted anonymous archive, including confirmation that a
reader can obtain every file required by the stated scope. The journal
[requires data accessibility for Track A](https://onlinelibrary.wiley.com/page/journal/15405915/homepage/call-for-papers/agentic-era-decisions).
Record each source decision and its supporting terms before finalizing the
artifact or attesting to public deposit.

[Open Prices](https://huggingface.co/datasets/openfoodfacts/open-prices) is a
documented open-data lead for a separate retail-price benchmark. Its dataset
card specifies ODbL for price data and a distinct license for proof images.
It supplies barcode, unit, currency, store location, date and proof type.
Receipt and shelf-tag observations cannot establish a live online quote or
availability at a particular time. Coverage across independent US sellers
and same-day products has not been measured. A future bounded feasibility
check would need to screen discounts, packaged units, same-day overlap and
independent ownership. Avoid copying receipt images, contributor identifiers
or location fields unnecessary to the study. This lead has not been added to
the locked design or collected in this pass.

## December 24, 2026 · recovery at the listing level

The [title inspection](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/pull/19)
compared two samples of 100 historical codes. The strict title rule counts
agreement in wording. It cannot bound the number of comparable products.
Review individual listings, keep compatible pairs for discovery and remove
unrelated listings before counting sellers. Retain historical observations
only for exploratory work.

Checked the previous five push jobs, logs, artifacts and recorded refusal lists.
No refusals were reported. With this checkout, `python -m scripts.listing_recovery`
uses the same inventory, transport pins and exclusions as the collector.
Across 37,750 September codes, 36,827 have no eligible historical transport,
802 have one and 121 have two. None has three. This is an offline intersection.
It does not establish current availability or common ownership. After excluding
planned ISBNs through books-06, 58 pairs have checksum-valid ISBN-shaped codes
and a shared title word under the discovery rule. Eleven have differing wording.
These pairs require separate edition and ownership checks.

[Push job 51706692937](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/51706692937)
at 07e21df0766acd3302a3c3e6dc57da2c6a99b2e9 tested two new hardcover
targets in books-06 with two historical storefronts and three additional
booksellers. The [recipe binder](https://www.penguinrandomhouse.com/books/667764/around-our-table-by-korie-herold/)
and [memory journal](https://www.penguinrandomhouse.com/books/717217/moms-story-by-korie-herold/hardcover/)
had different historical wording. The collector checked declarations and
distinct transport pins and made ten successful searches. There were no
refusals. Search latency ranged from 182.98 to 906.75 ms with median
304.24 ms. Charges are unknown. Four and five storefronts respectively
passed the candidate screen. Of eleven variant records, one was unavailable
and another failed the identifier screen. None reported explicit
new condition or an explicit single-copy field. Neither edition has a
verified group of independent sellers.

Both workflow ZIP hashes and the original summary digest matched. The
temporary workflow artifacts are 17816474174 and 17817691620. To check
the reduction while originals are accessible, place their extracted files
together in a directory named books-06 and run
`python -m scripts.reduce_recovery SOURCE/books-06 NEW/books-06`.
The public measurements omit amounts, listing URLs and merchant text.
Store ordinals can be linked to the public plan. Reduced keys bind the
derived flags only. They cannot support a reviewed deck or price replay.
The artifact now checks 29 inputs. The first five runs retain their
original archive formats. All six plans are mandatory exclusions.

Next, seek independent seller and condition evidence for the remaining
pairs before spending requests. Prioritize a different publisher and
merchant combination. Do not query these two editions again. The
[journal call](https://onlinelibrary.wiley.com/page/journal/15405915/homepage/call-for-papers/agentic-era-decisions)
still allows rolling Track A and requires agent-accessible inputs.
Anonymous access and rights remain unresolved. The first eligible development
cohort, precision calculation, prospective freeze and fresh observation
window remain outstanding. No policy was scored on the retrieval runs.

## December 25, 2026 · paired alternatives and evidence review

Starting from f5d875d, checked PRs 4 through 20, including the title
inspection on 19. Push [51707749625](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/51707749625)
and PR [51707760018](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/51707760018)
passed. Reconciled the six collector push runs 51456107816, 51456515213,
51459777103, 51460898196, 51488422675 and 51706692937 with job logs and
artifact listings. All reported empty refusal lists. No repeat calls.

The discovery screen retains 58 unattempted pairs. Two more publisher
records are now pinned in `research/edition-references.json`. The pins
bind URL, print ISBN, author, title and format. They grant no collection
rights. Neither entry is an executed plan or an eligible observation.

| Reference | Historical leads | Unresolved |
|---|---|---|
| [Chronicle Books](https://www.chroniclebooks.com/products/welcome-to-the-rabbit-residence), 9781797236483 | Massive Bookshop and MOCA Store | An older collection page is insufficient to establish the current variant. Check a third owner and documented single-copy condition. |
| [Reaktion Books](https://reaktionbooks.co.uk/work/the-scythians), 9781836391937 | Sons and Daughters Books and VYSN | Exclude ebook 9781836392347. Confirm current print listings, distinct sellers and units before querying this group. |

Indexed sources did not resolve three comparable listings for either
edition. Search-index gaps are neither merchant refusals nor stock reports.
The [UCP catalog specification](https://ucp.dev/latest/specification/shopping/catalog/)
defines how a sale is denominated. Selling by item does not establish how
many copies a package contains. The [storefront extension](https://shopify.dev/docs/agents/catalog/storefront-catalog-extension)
does not establish that every response supplies condition and pack fields.
Prioritize a source with explicit unit and condition evidence over another
round of similar ISBN searches. Retain all existing denylist entries.

The prospective runner reports paired scale-aware loss differences against
the original serial rule, the ratio-only refit, the calibrated cap, first,
two and all. The original serial rule keeps its normalized deck-level fit.
Cache exact stopping sums and transition counts by calibration product.
Multiplying them by bootstrap multiplicities reproduces refitting on the
expanded sample. The tests compare decisions for 81 synthetic fits with
repeats, uneven date coverage and different fees and horizons. Evaluation
products and orders stay paired across arms. Report each interval as
pointwise. Only the prespecified primary comparison supports primary inference.

Calendar and market diagnostics use the same fitted primary rule and depth.
For each omitted date or owner-count stratum, average remaining days within
products before averaging products. Report counts and null for empty sets.
The owner-deletion check separately refits on the changed market. A product
bootstrap alone cannot establish independence across dates or owners.
The runner rejects windows shorter than 30 days and noncanonical date aliases.
Elapsed duration alone does not prove observation coverage.

No empirical lock was issued. Continue the independent input-access review. The
[journal call](https://onlinelibrary.wiley.com/page/journal/15405915/homepage/call-for-papers/agentic-era-decisions)
permits rolling Track A. The January 15, 2027 fast-track date falls inside
even a 30-day window starting today. No deployment or submission is authorized.

### Calendar audit and disclosure checks

A synthetic case exposed a loophole. The prior lock accepted one observed
day inside a closed 31-day window. Version 3 requires the retained dates
to span at least 30 calendar days inclusive and to meet the separate
frozen date minimum. Two endpoints alone do not demonstrate typical demand.
Stagger disjoint fresh products across dates. Repeated quotes never count
as independent products. Schedule only supported requests and do not
retry missed or refused slots to meet a target. Apply the same blinded
eligibility rubric on every date. Include every qualifying day and every
product with at least one qualifying day. Estimate loss conditional on
observability. Report separate attrition totals by reason and by date, including dates with
no retained observations. If coverage fails, keep the result descriptive
and do not unlock scoring or replace products.

Next, use verified development data to simulate joint coverage loss from
shared owner outages and date effects. Choose the date minimum and sample
size prospectively. Audit reasons against original logs independently.
The software checks completeness, not the truth of each recorded reason.

The [author instructions](https://onlinelibrary.wiley.com/page/journal/15405915/homepage/forauthors.html)
inform the 40-page check on the double-spaced PDF and the AI disclosure.
Staging checks for the heading and tool names. The author must verify
completeness, prior dissemination and related manuscript overlap before
submission. The cover letter remains an internal draft.

### A common operator behind distinct storefronts

On December 25 the terms of sale for [Island Records](https://www.islandrecords.com/policies/terms-of-sale),
[uDiscover Music](https://shop.udiscovermusic.com/policies/terms-of-sale),
[the Sabrina Carpenter store](https://store.sabrinacarpenter.com/policies/terms-of-sale)
and [the Olivia Rodrigo store](https://store.oliviarodrigo.com/policies/terms-of-sale)
all identified UMG Commercial Services, Inc. as the contracting entity in
the first two clauses. Treat these storefronts as one operator for the
prospective independence screen. This is a conservative exclusion. The
terms do not establish that all prices are centrally set or that historical
ownership was identical. Keep the September replay unchanged.

Run `python -m scripts.listing_recovery` offline. Of the 121 historical
codes with two eligible transports, 54 connect two of those storefronts
(28 Island and uDiscover, 23 Island and Sabrina Carpenter, three uDiscover
and Olivia Rodrigo). That leaves at most 67 possible two-operator leads.
The matching titles can be correct while the independent seller count is
still too low. The 58 unattempted ISBN leads are unaffected. No pilot was
repeated and no new refusal was observed.

The preflight check now blocks a second known storefront from the same
operator and propagates recorded refusals across linked operators and
transports. The matching and prospective checks reject conflicting company
labels and prevent treating known aliases as separate owners. A domain
outside the veto list still requires ownership evidence. Continue with
independent verification of the non-book leads, particularly package sizes
and store control for the five food codes. Do not infer equivalent offers
from check digits or the same title.

## December 25, 2026 · private replication without a checkout

Continue on the cumulative PR #21 only. Baseline 1b3cb8d passed push
51797846476 and PR 51797849244. Checked the push workflows, logs and
artifact inventories for 51456107816, 51456515213, 51459777103,
51460898196, 51488422675 and 51706692937. All six reported empty refusal
lists. No catalog call or scoring of those pilots was repeated.

The [Track A call](https://onlinelibrary.wiley.com/page/journal/15405915/homepage/call-for-papers/agentic-era-decisions)
requires access to all data used. A manifest of 29 hashes does not give
an anonymous reader the inputs. The internal staging command now derives
one numeric record per held-out historical code and one timing/count pair
per successful pilot request. It writes them only inside the private staging
directory. CI runs the check there and does not upload that directory.
Do not commit it or distribute it pending a license and linkage review.

Test with only `study.json`, `derived.json` and `verify_historical.py` in a
clean folder. Run `python -I -S verify_historical.py study.json`. This uses
the standard library and no checkout, network, credentials or live services.
The generator verifies the source hashes and checks the historical calculations
before writing. The reader checks the derived digest, then recomputes the
three screen sizes, sampled and integrated fee boundaries, product bootstrap
intervals, three deletion contrasts and six timing summaries. All 1,381
code rows retain split order to match the bootstrap draws. The 77 call
records retain durations and variant counts, without storefront labels.
No merchant strings, code labels, raw prices or listing URLs are written to
the derived file. The file still contains potentially linkable differences.

The reader must trust the supplied gaps and masks. The source mode with
INPUT_ROOT remains necessary for title classification, order generation,
absolute price verification and packet linkage. Neither mode establishes
rights or repeats the original adaptive fit. This is a partial reproduction
test. It does not meet the full access requirement on its own. Next, identify
which adaptive results can be reconstructed from permitted inputs, check
the underlying terms and keep claims without reproducible inputs out of
the submission version. Retain historical materials for audit.

### Non-book screening

The remaining stationery codes illustrate different risks. In the September
title file, 51513 joins a three-pen set and a drawing pencil. Exclude the
pair. WW-WOODLAND links a named workbook to a generic workbook title.
The [studio](https://shop.emilylex.com/products/woodland-watercolor-workbook-1)
describes the woodland version and [Magnolia](https://magnolia.com/products/woodland-watercolor-workbook)
lists a corresponding title. Neither proves the option selected at the other
historical store. The studio is outside the current transport pins. No third
eligible seller was established. The five food leads remain on hold as
described in the PR. Keep looking for variant-level evidence before making
live calls. No eligibility decision follows from an absent search result.

### December 25 evening · access review superseding the earlier lead counts

The old August inventory alone is insufficient for deciding whom to query.
Before this review, 148 of 240 storefronts cleared the offline preflight,
75 others matched an existing exclusion by storefront or pinned host, and
17 lacked a usable transport pin. The inventory labels all 240 rate limits
as assumed. Preserve the rate cap and require current capability checks.
Keep the historical snapshots, all six completed plans and their results
unchanged. No live request was made to test the following restrictions.

| Source | Evidence and treatment |
|---|---|
| [Sons and Daughters](https://sonsanddaughtersbooks.com/password) | The store reports permanent closure and shows a password page. Retire both the storefront and its pinned transport permanently. |
| [American Bookworm](https://americanbookworm.com/policies/terms-of-service) and [Lowplex](https://www.lowplexbooks.com/policies/terms-of-service) | Both require prior written consent for automated extraction. Neither had an eligible transport pin. Keep both excluded. |
| [Magnolia](https://magnolia.com/policies/terms-of-service) | The site restricts automated data extraction. No research exception was established. |
| [Past Forward](https://pastforward.org/policies/terms-of-service) | The site lists Heritage Future as operator and prohibits crawling and scraping. Its [participation page](https://pastforward.org/pages/participate) identifies Ingram as a supplier. Supplier relationships can also induce dependence between distinct retailers. |
| [Netrition](https://netrition.com/policies/terms-of-service) and [VYSN](https://vysn.com/terms) | The terms restrict automated extraction or copying outside permitted uses. Conservatively exclude both given unresolved permission for research extraction and reuse. VYSN dates its terms December 8, 2026. |

These are prospective source decisions, not recorded HTTP refusals or
conclusions about historical collection. Site terms and a declared catalog
interface answer different questions. Do not infer a right to reproduce
merchant data from a service declaration. Do not retry excluded hosts.
An inaccessible terms page in a search index does not imply consent or an
HTTP refusal. Keep unexplained cases out of new plans pending evidence.

A concrete discovery example is the [Bloomsbury seven-volume paperback
set](https://www.bloomsbury.com/uk/harry-potter-box-set-the-complete-collection-childrens-paperback-9781408856772/).
The indexed [American Bookworm](https://americanbookworm.com/collections/best-sellers/products/j-k-rowling-harry-potter-complete-collection-box-set-paperback)
barcode and the [Lowplex](https://www.lowplexbooks.com/collections/bestseller/products/harry-potter-full-7-books-box-set-collection-by-j-k-rowling-purple-box)
and [Universal Reads](https://universalreads.com/products/harry-potter-complete-collection-box-set-7-books)
listings all pointed to 9781408856772. But the first two sources are
excluded, Lowplex showed sterling and Universal Reads presented multiple
bindings. No corresponding transport is pinned for any of the three.
Exclude this exploratory ISBN from future confirmation, including its
GTIN alias. No price or availability was collected for scoring.

After exclusions, `python -m scripts.listing_recovery` finds 143 pinned
storefronts and 57 two-transport codes. Of those, 54 share an operator,
51513 is a title conflict and just two ISBN leads survive. They are
9780500027776 (two UK museum shops, check currency before planning)
and 9781797236483 (two historical stores, one additional owner still
needed). There is no three-transport code in this particular intersection.
This is a limitation of the historical frame and current restrictions.
It says nothing about the proportion of genuine matching SKUs in general.

Next, look outside the September code intersection for products with a
manufacturer identifier, an unambiguous sale unit and three or more
documented independent sellers among the remaining eligible sources.
Screen terms and evidence of condition before planning requests. A future
lock must include all manually investigated editions in exploratory
exclusions. Do not count extra dates, permutations or supplier aliases
toward the required number of independent products.

### December 26 · source eligibility and independent replay

PR #21 at `c5762e2` passed push 51882119480 and PR 51882123820.
Rechecked the six push runs 51456107816, 51456515213, 51459777103,
51460898196, 51488422675 and 51706692937. All six succeeded, ten
artifacts were listed and no pilot refusal was recorded. Preserve prior
refusals from other runs. No new catalog requests, live quotes or tests
of merchant restrictions were needed for this screen.

The [Courtauld Shop](https://shop.courtauld.ac.uk/policies/terms-of-service),
[MOCA Store](https://mocastore.org/policies/terms-of-service),
[Santa Barbara Museum of Art shop](https://sbmastore.net/policies/terms-of-service),
[The Analog Stationer](https://theanalogstationer.com/policies/terms-of-service)
and [BIGiDESIGN](https://bigidesign.com/policies/terms-of-service)
restrict crawling and scraping. The SBMA page redirects to sbmashop.net.
[Royal Museums Greenwich](https://shop.rmg.co.uk/pages/terms-and-conditions)
limits website material to personal use and restricts redistribution.
We have no separate evidence covering research extraction and reuse through
these catalog interfaces. Exclude the six storefronts, aliases and pinned
transports from future plans. These are conservative access decisions,
separate from HTTP refusals. Preserve the historical replay unchanged.

After those exclusions, `python -m scripts.listing_recovery` finds 137
pinned storefronts. Of the historical codes, 37,011 have no remaining
transport, 685 have one and 54 have two. All 54 pairs share an operator.
No pair in this intersection remains a candidate for adding a third owner.
This describes access to one archived inventory and cannot estimate how
often titles or SKUs match in a wider catalog.

Outside that intersection, [WR Book House](https://www.whiterainbookhouse.com/products/the-let-them-theory-mel-robbins-9781401971366)
identifies the hardcover by ISBN 9781401971366. The [Surprise Castle
collection](https://surprisecastle.com/collections/non-fiction-books)
contains a similar title. The collection alone cannot establish an identical
edition, condition or unit. Keep this ISBN and its GTIN alias exploratory.
Also keep the screened Catan sixth edition and Ticket to Ride USA base
games and the Abolition title searches out of a prospective sample.
An unavailable terms page in a search index is neither permission nor
a recorded refusal.

#### What an isolated reader can now verify

This supersedes the earlier limitation on adaptive refitting. In a private
directory with only the checker, study file and derived data, run
`python -I -S verify_historical.py study.json`. Calibration uses 2,072
historical codes. The checker fits the adaptive rule from state totals
and transitions using rational arithmetic and tunes the fixed cap over
depths 1–14. Across the three workloads it selects two each time and
continues in 261, 49 and 27 states respectively. It uses full observed
prefixes to prevent stopped paths from restarting. On 1,381 held-out
codes it checks means for four rules, then pairs adaptive with the fitted
cap and exhaustion on common draws. All six comparisons reproduce the
archived normalized and dollar intervals with 2,000 code resamples each.
The dollar outcomes evaluate normalized fits. The normalized intervals
against the tuned cap all include zero. This cannot establish equivalence
or a benefit on independently matched products.

With the 29 permitted inputs available, append INPUT_ROOT to reconstruct
the aggregates from the sources. The three-file test alone assumes the
order draws, masks and path summaries. Neither mode checks every comparator,
the other catalog studies or the original merchant responses. Sparse
prefixes and reciprocal medians can disclose price information. Keep the
derived file private. No distribution permission or anonymous external
access follows from an isolated local run.

Next, screen independently operated sellers outside the September overlap
for affirmative evidence of permitted machine access and reviewable data
before selecting a new product family. Do not revisit the archived pairs.
The [Track A call](https://onlinelibrary.wiley.com/page/journal/15405915/homepage/call-for-papers/agentic-era-decisions)
requires accessible inputs. Separate claims that lack that access from any
submission version while keeping the full historical record reproducible.
The prospective design remains unfrozen. Lock exclusions, objectives,
comparators, precision and sampling before collecting a fresh holdout over
at least 30 days. No pilot or discovery item qualifies for confirmation.

#### Platform review and offline alias cross-check

The hold at the top of this log supersedes the planned merchant search above.
Push 51958702520 and PR 51958703915 tested the intermediate `e6d9c7f`.
See PR #21 for the final head and CI outcomes. No pilot job was dispatched.

As an offline check, restrict both the August GTIN sample and September
panel to stores passing historical preflight. Canonicalize sample strings
and panel SKUs with the existing GTIN check and union by identifier.
This gives 462 distinct keys. Of these, 408 have one pinned transport and
54 have two with a shared operator. Three apparent cross-domain overlaps
in the August sample alone link johnnie-o.com with checkout.johnnie-o.com.
They use the same transport and cannot count twice. Grouping the September
titles using the edition pilot's title normalization instead yields 517
distinct normalized titles, each confined to one operator key. Neither
check tests fuzzy matches or verifies current products. Do not reinterpret
these counts as a failure of matching in the full historical sample.

### December 26 evening · full open archive feasibility

The intervening head `81f01aa` added a Shopify public dataset screen and a
permission request draft. Push 51974437984 and PR 51974444514 passed. Preserve
that work; the request was not sent. Rechecked all six original pilot push
jobs and their ten artifact entries. No repeat requests.

The [full archive audit](shopify-public-data-audit.md#full-november-archive-check-december-26-evening)
downloaded all 29 USD-partition gzip files of the November Pricelists.org
release anonymously and verified their checksums and row counts. The offer
partition includes 1,306,667 non-USD rows; the screen uses only actual positive
USD offers explicitly marked in stock. It finds 5,951 checksum-valid canonical
GTINs with 3+ distinct merchant labels on a recorded UTC day, including 297
with 4+. A partial independently documented ownership collapse reduces these
upper bounds to 4,925 and 127. Four manufacturer and retail reference checks
support plausible matched products across personal care, grocery, electronics
and games. They lack complete offer-level condition, unit and market evidence.
No sample qualifies for confirmation. The candidate dates span August 9–21
only, and at most two product-days per canonical GTIN survive the 3+ screen.
The archive does not establish a 30-day panel. No policy score was generated.

The audit is repeatable using `scripts/audit_pricelists_release.py` and
`research/pricelists-2026-11.2-feasibility.json`. The local aggregate output
matched on two independent runs against the same immutable source files.
Do not upload the private downloaded archive or its SQLite database. Retain
source-specific attribution and the manifest license, and check any additional
rights required for a final study. The November release is development only.
Next verify a separately licensed longitudinal panel and genuine common
market/variant coverage, or await a later immutable release with distinct
products and a sufficient date span. Do not repeat unchanged archives.

PriceLens v1 public metadata was accessible but its advertised CHECKS.md
download returned HTTP 403 and the folder-list request returned 404.
No source file or price row was obtained. Do not retry the refused file or
seek an alternate route to it. This is distinct from the historical catalog
denylist. The source remains ineligible for the review bundle.

A four-call feasibility check of the separately documented Pricelists.org
public read-only product API succeeded (all HTTP 200, zero refusals, no
authentication or purchases). The four returned EANs matched the archive
product records and 55 offers were returned, including 33 originally USD
and explicitly in stock. No offer had a nonnull condition, destination
country, shipping or last-seen field. Only four of these 33 had a last
change since December 1. This is successful current retrieval of catalog
records, with no evidence that all quotes were freshly observed. Merchant
IDs permit duplicate detection but do not establish separate owners.
Report actual provider request latency separately from hypothetical per-seller
cost. See `research/pricelists-public-read-01.json` for the bounded plan,
timestamps and receipt digests. Do not repeat the four exploratory products.

### December 27 · anonymous longitudinal price-list feasibility

The [Croatian archive audit](cijene-public-price-audit.md) advances the
permitted-source search beyond Shopify and the November Pricelists
release. Scientific use and anonymous archive downloads are explicitly
documented by the publisher. The manifest lists 592 daily files. Two
preselected dates 33 days apart returned 200, matching advertised sizes;
the reproducible audit pins their exact hashes. With eight chain labels,
one fixed Zagreb location per chain and a conservative owner collapse,
2,807 canonical GTINs show concordant title-visible sizes across at least
three documented groups on both dates; 1,537 across four or more. Eighty
have at least three exact normalized titles on both dates. Prices span
food, beverages, cosmetics, cleaning and household labels and several
EUR bands. These are **posted-price candidates**, not verified online
variants or a complete 30-day panel. They are not confirmatory data.

No three-owner deck has explicit availability in the main screen.
An expanded offline stock screen of four chains finds 215 GTINs reaching
three chain labels on both dates, but zero after shared procurement/group
collapse. No result implies an absence of stocks in the wider market.
No policy score or fee estimate was calculated. The two public archive
files can be downloaded without credentials as of this audit; unchanged
future access and permission to deposit the exact material are not
established. Preserve the aggregate receipts/analysis, not the source
files or individual prices, in the PR.

The newest promising online evidence path is retailer-designated Croatian
webshop CSV/XML: the official November rule and ministry guidance provide
for machine comparison, and some sources explicitly publish availability.
A bounded three-source check stopped at the first documented stable URL
(HTTP 302, zero bytes, no redirect followed; two requests unattempted).
This is not an explicit refusal. Record it before further work and use
separately declared direct archive paths only, not retries of unchanged
URLs. See the audit for source links and exact measures. Prior Shopify
hold and permanent refusal list remain unchanged. Next examine
documented stock-bearing direct webshop export sources, verify at least
three independent owners and exact variant references, and assess
anonymous reproducibility before starting new prospectively locked data.

### December 27 evening · actual dated online offer archives

Verified the preceding head `205f28c`: push 52120942846 and PR 52120947457
both passed (227 Python, 71 JavaScript, four browser tests; 17-page
anonymous manuscript; 29 input digests). No pilot jobs rerun.

The [direct Croatian online price-list audit](croatian-webshop-audit.md)
is a successful bounded read of six date-pinned webshop/catalog archive
sources for the preselected December 23 day. All six metadata and six CSV
GETs returned 200; archived CSVs total 13,486,045 bytes. Among 80,234
parsed records there are 33,003 retained nonpromotional positive EUR
source-label GTIN candidates. 979 canonical GTINs have posted prices
at three or more labels and 61 at four or more. Exclude the unattributed
marketplace and the counts become 87 and zero. All ten GTINs with three
availability labels received a manual multilingual title check. Nine had
compatible model cues and one HP model had inconsistent rated yield; some
manufacturer/distributor references confirm exact identifiers or models.
The stock-on-request label and unattributed marketplace leave zero
three-label nonconflicting stock decks. These are meaningful matches,
not independently verified available offers, and all remain exploratory.
No policy effect or billing estimate is calculated. December 23 is one
publisher date, not a new prospectively observed 30-day panel.

Exact receipt and output hashes, source mapping, strict exclusions,
coverage counts, manufacturer references and limits are persisted. Ten
synthetic tests and Ruff passed; duplicate offline runs produced
byte-identical aggregate JSON. No private CSVs, titles or per-offer
prices are deposited. Actual measured archive transfer latency is
reported separately from hypothetical search cost. An explicit
non-retryable robots.txt block for Protis during source discovery is
recorded in the permanent denylist (no direct attempt). No known refusals
were retried. No new Shopify catalog collection.

Next prioritize ADM, Links and HGSPOT's declared archives only where
online store, stock field, independent owner, and public access can be
established. Excetra is a separate stock-bearing appliance lead.
Do not repeat the six unchanged files. Establish actual three-owner stock
coverage and durable anonymous reviewer availability before collecting
a new prospectively locked product/time sample. A Croatia EUR listed
price experiment would require its own market/estimand and pre-score
lock, not silently replace the USD online study. Maintain PR #21 in draft.

#### Same-evening follow-up · three separately registered webshop operators

Additional bounded reads of ADM, Centar Tehnike and Računala.hr's
preselected December 23 webshop archives all returned 200 (six new
metadata/CSV GETs, 9,762,472 CSV bytes). No repeat of the prior six CSVs.
The expanded nine-label audit contains 165,523 parsed rows, 77,829
retained source-label price candidates, 3,522 distinct GTINs at three+
labels and 1,090 at four+ (2,203 and 468 without KomKom).
**130 GTINs have positive nonconflicting availability labels and posted
prices in all three of Bukal, ADM and Centar Tehnike's online files.**
FINA registry member and representative entries do not overlap between
those distinct legal entities; no beneficial ownership or shared-supply
independence is inferred. There are no four-label nonconflicting
stock intersections after excluding KomKom.

Inspected all 390 titles in those 130 decks. Titles often specify
equivalent manufacturer models despite differing language/wording; a
blank Bukal brand field explains failed three-way brand agreement.
Seven have identical normalized titles at all three, 94 at Bukal and
Centar. SBOX/White Shark account for 85 of the 130 products and are
listed together by a distributor. Several precise title/spec disputes
(JBL wired vs Bluetooth, IP rating, Mercusys model suffix and mount
range) require exclusion or resolution. This is an actual positive
stock-label coverage result, not checkout proof or a validated
confirmatory cohort. Price ranges and category examples, source
references, exact receipts, and remaining uncertainty are in the
[expanded webshop audit](croatian-webshop-audit.md#supplementary-direct-reads--december-27-evening).
Eleven focused synthetic tests, Ruff and same-byte reproduction pass;
the prior six-source output is unchanged. No raw data in public changes.
Next: fourth stock-bearing operator, diverse unrelated fresh GTINs,
anonymous durable access and prospective lock; do not repeat the
development cohort or score it. Scope/currency must not change silently.

### December 28 · fresh publisher date and a specific matching improvement

Verified prior head `5bd3356`: push 52208702985 and PR 52208708833
passed (238 Python tests; checked previous jobs and four push artifacts).
No pilot collection was repeated. PR #21 remains the sole cumulative draft.

The [new read ledger](../research/croatian-webshop-read-04.json) and
[expanded audit](croatian-webshop-audit.md#december-28--fresh-publisher-day-a-barcode-field-diagnosis)
record eight bounded metadata GETs and four dated December 28 webshop
CSV GETs; ten HTTP 200s, one 503, one 403. Permanently excluded Harvey
Norman Croatia's refused price-list host and storefront aliases. No
Shopify Catalog calls, redirects or retries. No December 23 files
re-downloaded. The four online files have 21,015 parsed records and
11,512 strictly retained source-label price candidates. 47 shared
canonical GTINs, all Elipso/Chipoteka, have paired posted prices; both
exports omit stock. Zentro contributes 487 positive stock-label
candidate GTINs but no overlap with the other new sources. Neither
Futura's all-outlet list nor Links' HTML index justified another read.

Chipoteka's mislabeled EAN field contains apparent manufacturer-model
strings: a diagnostic that relaxes only non-GTIN-shaped secondary
fields yields **798 paired leads versus 47 strictly**, not verified
decks. A second plausible GTIN is never ignored. Inspected all 94
strict-pair titles and 60 seeded additional-pair titles, finding many
compatible models and concrete option/spec discrepancies. No new
three-owner stock deck or policy estimate was obtained. The earlier
130 triple-stock leads remain developmental; no dilution with repeated
dates or a stock-less file.

The updated [Croatian rule](https://narodne-novine.nn.hr/clanci/sluzbeni/2026_11_132_1584.html)
does not require availability and requires archive availability for
15 days after replacement; this explains structural missingness and
why successful reads alone do not guarantee anonymous durable inputs.
Price.download's keyed API and price-change history do not establish
anonymous timed seller-stock evidence. No account or query made.
The Dec 23 raw source files were not in this run's scratch workspace;
do not claim that digests suffice to recreate them. A private
exclusion-only witness of 18,529 canonical identifier digests from the
four Dec 28 sources is retained in the owner's Library (exact file name
and digest in audit). No price or title data retained in that witness or
public PR. Before locking, verify all prior exclusions, not only this
checkpoint. Thirteen focused synthetic tests, Ruff and same-byte
aggregate reproduction passed.

**Next concrete decision gate:** seek a verifiably stock-bearing
independent fourth operator with a comparable product family or a new
immutable, reusable, genuinely longitudinal offer archive. Do not
accumulate further non-stock price-only files or repeat unchanged
sources just to increase counts. Establish sustained anonymous
access/release rights and complete disjoint exclusions before the
prospective sample lock. No silent currency/market or estimand change;
the rolling Track A route is preferable to an unsupported January
submission. No claim of final readiness.

### December 28 evening · Wiz and Alpha M fourth-seller check

**Four-seller coverage remains unobserved.** The [three request receipts
and exact Alpha M header](../research/croatian-webshop-read-05.json)
record a December 28 Croatian publication date and December 29 UTC
retrieval. The [Wiz price index](https://www.wiz.hr/index.php?route=extension%2Ffeed%2Fwiz_prices)
declares online EUR prices including VAT. Its GET returned HTTP 503
after 8.11 seconds with an upstream connection failure before headers.
No dated Wiz file was obtained. Leave its stock schema unknown.
This transport failure supplied no evidence of a merchant refusal.

The [Alpha M index](https://alpha-m.hr/ecijene/) returned 200 and
identified OIB 65930132685 and an Internet-trgovina file for P01.
The December 28 21:09 CSV (sequence 43) returned 200, 144,102 bytes
in 4.52 seconds. Its 13 fields include retail price, discount status,
barcode and EAN but no availability. The last field is a prior 30-day
minimum price. It cannot supply daily stock. Stopped at the header.
No redirect, retry, Digishop read or comparison-archive download.
These durations measure file requests. Per-seller query latency and
billing remain unknown. Do not repeat these unchanged sources.

**What the identity check resolved.** [Wiz's black GH-2444](https://www.wiz.hr/white-shark-peacock-2-gh-2444-crne-gaming-slusalice-rgb)
and [Šmit's black PEACOCK-2](https://smit-electronic.hr/en/white-shark-peacock-2-gaming-headset?c%5B194%5D=14367)
agree on EAN 3858894507436. The [white version](https://smit-electronic.hr/en/white-shark-peacock-2-gaming-headset?c%5B194%5D=14373)
has the same model with EAN 3858894507443. Bukal lists both
[black](https://bukal.hr/p/white-shark-headset-gh-2444-peacock-2-black/)
and [white](https://bukal.hr/p/white-shark-headset-gh-2444-peacock-2-white/).
Preserve color and the exact barcode in matching. A product page alone
cannot supply an archive-day stock observation.

For PLB-4269T-2, [SBOX](https://sbox.biz/en/wall-stand-sbox-plb-4269t-2)
specifies 43–100 inches, consistent with [Wiz](https://www.wiz.hr/za-tv-od-32-do-60/zidni-nosac-za-tv-od-43-do-100-sbox-plb-4269),
[ADM](https://www.adm.hr/sbox-zidni-nosac-nagibni-43-100-do-75kg-plb-4269t-2/87413/product/)
and [Centar](https://www.centar-tehnike.hr/zidni-stalak-sbox-plb-4269t-2-08-plb-4269t-2-proizvod-46424/).
ADM gives EAN 3858894507412. [Bukal's listing](https://bukal.hr/p/stalak-sbox-plb-4269t-2-50-100-75kg-900x600/)
itself gives a 50-inch minimum in the title and specification and 43
in the description. The contradiction is internal to a listing.
Keep the mount unresolved until the exact offer and revision are bound.
Both models and the color control remain exploratory.

The [Wiz register entry](https://infobiz.fina.hr/tvrtka/wiz-store-d-o-o/OIB-20584673149)
has a distinct OIB and no named founder/director overlap with the
three [previously screened operators](croatian-webshop-audit.md#supplementary-direct-reads--december-27-evening)
in the public records inspected. Registry timing varies. Ultimate
control remains unverified. [Wiz's terms](https://www.wiz.hr/uvjeti-kupovine)
give Zagreb or Kutina as dispatch origins. [Šmit](https://smit-electronic.hr/en/about-us)
has ties to Kutina and [lists both brands](https://smit-electronic.hr/en/downloads).
This motivates treating both brands as a single potential supply
cluster in sensitivity analysis. A common city cannot establish a
shared warehouse. Excluding the two brands would leave at most 45 of
the earlier 130 triple candidates before further validation.

Rechecked the six catalog pilot push jobs and ten artifact entries.
Their logs show empty refusal lists. Previous head cfa26aa passed
push 52312291486 and PR 52312303475. Local checks verified the new
receipt hashes, date, pacing and header, all three identifier checksums,
13 focused tests and Ruff. See PR #21 for this revision's CI runs.

Next require a newly documented dated stock export and same-day
variant evidence before reopening the intersection. Prioritize other
suppliers and archives with sustained anonymous access. [Track A](https://onlinelibrary.wiley.com/page/journal/15405915/homepage/call-for-papers/agentic-era-decisions)
requires future agents to have access to the data. The Alpha M page
promises only a minimum of 15 days after replacement. The holdout,
policy scores, manuscript claims and prospective design remain unchanged.

### December 29 · anonymous historical US electronics evidence

The [Datafiniti audit](datafiniti-access-audit.md) verifies a public,
versioned download without credentials and an isolated offline replay.
A 2018 archive yields 54 barcode candidates with at least three normalized
merchant labels on a day, including 18 with four or more. Among the
100 qualifying triple-or-larger product-days, 59 share one host, 39
use two and two use three. The last two both fall on June 19, 2018.
Checked the Onkyo and ASUS models against independent sources and traced
a JBL color collision to distinct listing URLs. Corporate independence,
dated stock at every listed time and variant equivalence remain unresolved.
No policy scoring. Exclude this entire historical source from confirmation.

The source is CC BY-NC-SA 4.0. Anonymous retrieval succeeded once.
License compatibility and future access still need separate verification.
Archive reads had no refusals. The previous six pilot push logs and ten
artifact entries were checked again. Prior push 52430291428 and PR
52430296731 passed. See PR #21 for current verification.

Do not redownload version 1 or repeat the prior fourth-seller checks.
Prioritize new, dated online sources with explicit variant stock and
separate seller and hosting identities. Preserve the marketplace channel
as a dependence variable. The holdout, prospective design and manuscript
claims remain unchanged.

### December 29 evening · four and five online sellers

**First four-label online stock intersection in this screen.** The
[dated audit](croatian-webshop-audit.md#december-29--four-and-five-online-sellers)
finds 88 GTINs at exactly three positive labels, seven at four and
one at five. The eight with at least four are all Epson ink. Checked
all 33 titles against model and color references. All eight already
occur in the December 28 exclusion checkpoint. No new holdout products.
The 96 and earlier 130 come from different panels and must not be added.

One manual sensitivity groups Bukal and Centar as a single potential
feed. This leaves 24 candidates at three or more clusters, one at four.
The five operators have distinct registry entries and no overlapping
listed members or representatives in the records checked. Neither that
screen nor the sensitivity resolves upstream dependence.

The ADM index returned an upstream 503 timeout. No retry or explicit
refusal. Do not repeat these reads. Preserve the price-free private
exclusion checkpoint and continue to exclude the full development frame.
Next seek a reusable, independently accessible dated source outside
these two ink families and validate unrelated supplier groups before
planning precision. Current archives do not guarantee long-term access.
No score, change to the protocol, or change to the manuscript claims.
Rolling Track A remains appropriate.

Rechecked six pilot push logs and ten artifact entries with empty
refusal lists. Previous push 52538482082 and PR 52538489720 passed.
The focused suite passed 18 tests and Ruff. Both the December 28 and
December 29 offline outputs reproduced byte for byte. See PR #21 for
current CI run IDs.

### December 30 · personal care outside the electronics panel

The [webshop audit](croatian-webshop-audit.md#december-30--personal-care-and-price-dependence)
adds 251 three-label candidates across five personal care brands with
matching GTIN and stated volume. None matched either of the December
28–29 webshop exclusion checkpoints. All are now development exclusions.
Three direct volume conflicts were kept out, including a shared price
with different package sizes. Only two sources show the same price
on nearly half the candidates. The other pairs tie on six each.
Common web development, unclear supply links and a discrepancy in one
operator's terms prevent treating the three labels as independent draws.

Nine successful anonymous GETs, no refusals. Do not repeat these files,
the stock-less Galešić schema, the older Kos listing or the prior failed
checks. Next prioritize a separately sourced stock archive with durable
reuse terms and coverage beyond a single seller trio. Do not extend
this panel by date alone. No change to the prospective plan or scoring.

Verified six pilot push logs and ten artifacts with no recorded refusals.
The previously pending push 52660250302 and PR 52660255285 both succeeded,
including both manuscript builds. Current runs are recorded on PR #21.
Rechecked the [Track A call](https://onlinelibrary.wiley.com/page/journal/15405915/homepage/call-for-papers/agentic-era-decisions).
Rolling submissions remain possible. Anonymous review and stable public
deposit still require a shareable input set.

### December 30 · precision and US source gate

At `4dcbe81` push 52812174669 and PR 52812184211 passed, including
the 17-page anonymous build. Rechecked the six pilot push logs and ten
artifact entries. Refusal arrays were empty. No catalog runs restarted.
The original December 30 exploratory output reproduced byte for byte
from the private checkpoint. [Paired order and stopping analysis](three-seller-replay.md#which-decision-contributed-to-the-difference)
keeps the decision to rank separate from the decision to stop. The
independent-product approximation materially understates the spread
seen on refitting at the five-cent scenario. Do not transfer euro
amounts or sample sizes to the US study.

**One bounded public US archive screen.** Credit [Pricify (pricify.ai)](https://pricify.ai),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We filtered,
aggregated and transformed its [2026-W52 processor release](https://github.com/pricify-ai/pc-hardware-prices/blob/9da85f23a3f9847f5141842992456ae1d9aedae0/data/2026/W52/json/cpu.live.json).
One static JSON file via GitHub, 293,903 bytes. No retries, refusal,
live shop calls or commercial feed. [Digest and results](../research/pricify-cpu-screen.json).
The repository and documentation are public. The connector verified
the Git blob, not a separate unauthenticated byte download or long-term
deposit. The aggregate license does not establish rights to a detailed feed.

The [method](https://github.com/pricify-ai/pc-hardware-prices/blob/9da85f23a3f9847f5141842992456ae1d9aedae0/METHODOLOGY.md)
counts first-party new stock, allows observations up to 72 hours old
and mixes online and physical offers. The [schema](https://github.com/pricify-ai/pc-hardware-prices/blob/9da85f23a3f9847f5141842992456ae1d9aedae0/SCHEMA.md)
supplies a daily minimum and store, counts and a Sunday median. It
omits the complete list of sellers and individual prices. On December
27 (Eastern), 63 of 100 products had at least three reported retailers.
Require a unique valid barcode, unique maker and part number, zero
physical shops, a named non-store minimum and consistent positive
summary prices. Twelve pass, seven at three, four at four and one at
five. No independently adjudicated seller decks result. These counts
are a source diagnostic, with popularity and publisher screening.

For exactly three complete retailer minima, the average saving from
the last uniform reveal equals (median − minimum)/3. Conditional on
completeness, the seven imply a mean of $60.44, median of $3.33
and three ties. One $1,054 gap accounts for 83% of the combined $1,269.33
gap. Removing it reduces the mean to $11.96. A missing retailer price
can invalidate this identity even when the count equals three. Do not
interpret these as observed agent savings, a fee recommendation or a
test of stopping. No reconstruction for larger counts. The manuscript
gives the general identity without using the pilot estimates.

Reuse the exact cached file for verification. A new replicator can
obtain it from the linked commit. All 100 products, including aliases,
are developmental exclusions. Reconcile UPC changes and merged IDs
against the publisher's correction ledger before any future sampling.
Do not expand to more weeks or categories with this summary schema.
[HappyEndpoint](https://huggingface.co/datasets/happyendpoint/us-retail-price-history-8-categories)
also reports daily winners only. [LjekoSignal](https://ljekosignal.hr/ai)
documents comparisons but did not establish durable deposit of a
versioned input panel. No repeat of its previous GTIN or pharmacy reads.

```sh
python -m scripts.pricify_screen "$CACHED_CPU_JSON" > /tmp/cpu-screen.json
cmp /tmp/cpu-screen.json research/pricify-cpu-screen.json
```

**Proposed gate for January 3, 2027. No freeze issued.** Preserve
the US item-price question. Require a versioned offer-level source
with documented collection, retention, anonymous review and future
access. Test a clean unauthenticated retrieval with pinned hashes and
an author-free package, including source attribution. Resolve owner
links separately from common upstream suppliers. A publisher's count
or a changing product page cannot satisfy this gate.

Before seeing evaluation prices, reconcile historical, pilot and
development IDs and aliases, quarantine ambiguous families, then split
the remaining frame by canonical product family into earlier calibration
and later evaluation. Within predeclared category and price strata use
a frozen seeded shuffle and assign distinct products to days, without
replacing failures. Verify exact variant, condition, pack, stock, positive
USD price and at least three distinct owners within the collection window.
Keep the four-plus stratum separate. Record all attempted slots and
exclusions. If the source cannot separate identity review from prices,
use a masked export before assignment.

Proposed primary contrast is equal-product mean USD cost, scale-aware
minus calibrated fixed, on the same seeded random orders. Separately
compare ranked versus random at one and two, then stopping within a
common order. Freeze the training-only ranker as a separate secondary
analysis before use. Include original adaptive, first, two, all,
normalized refits and parallel schedules. Charge every launch, model
waiting separately, and label scenarios when fees or latency are unknown.
Rerun planning with independent calibration and test waves on eligible US
development data, allowing joint owner and date shocks and missingness.
Specify the minimum relevant difference, target precision, costs, seeds,
refits, group and time splits, minimum dates and counts in the v3 lock
before scoring. Keep the signed comparison even if the ordering reverses.

Only a prior lock and adequate access permit January 4 through February 2
inclusive (UTC end February 3 exclusive), with February 9 a conditional
review target. Otherwise move the window forward intact. The [Track A call](https://onlinelibrary.wiley.com/page/journal/15405915/homepage/call-for-papers/agentic-era-decisions)
allows rolling submission and formal or simulation studies. A change to
an open agent experiment as the primary study requires author approval.
No confidential calibration inputs can be assumed shareable.

**A narrower question that the public summary could support.**
The manuscript proves that, given three complete retailer prices in
uniform order, a policy committing to two queries and conditioning its
last request only on the best quote and pre-search information has
identifiable expected cost from the minimum and median. An exhaustive
test compares the formula to all six orders on every sorted triple
over prices 1 through 6, including ties and stochastic choices. A
counterexample shows why a policy using the other observed price
cannot generally be evaluated this way.

This opens a potential secondary test using public data. It does not
recover individual prices, ownership, full adaptive paths or actual
billing. In particular, the source can count a retailer whose price is
unknown. Require a separate completeness check and precision analysis
before considering any prospective use. No policy was fitted to those
seven summaries. Keep the other categories untouched pending a design
decision. The expanded comparison and uncertainty for the private
panel are in the [replay](three-seller-replay.md). Runs 52883714016
and 52883720118 belong to the preceding analysis commit `9c440be`.
See PR #21 for final run outcomes.

### December 31 · provider-cost sensitivity (author request)

Reproduced the prior 30-product live USD replay byte for byte after checking
all eleven historical input Git blob hashes. No merchant source, score cohort,
policy runtime, or protocol changes. Added [485 model/time cost scenarios](model-pricing-sensitivity.md)
with current standard API rates, paired product uncertainty, refitted deletion
sensitivity, fixed two/three cap selection on other products and an idealized
parallel-all alternative. All workloads, delays and fees are assumptions, not
model telemetry. The heavy-cost apparent advantage is not robust to deletion.
The original input rights, product identity, anonymous source-access and
fresh holdout gaps remain. Next prioritize bounded new eligible US offers
and the January 4 review package. No new API or paid calls were made.

### December 31 · bounded US public-offer lead

Checked one new exact-model lead across three public merchant pages:
Logitech MX Master 3S black, model 910-006556, UPC 097855174819. The pages
showed $119.99, $131.98 and $134.88, each marked in stock. Two pages state
US delivery evidence; all three expose the exact model, and two expose the
UPC. This is a development screen only. Corporate independence, a shared
observation timestamp, destination-specific stock, shipping cost and a
reusable longitudinal feed were not established. Keep it out of policy
scoring and the prospective sample. The aggregate lead record is
[research/us-public-offer-leads.json](../research/us-public-offer-leads.json).
No API calls, paid services, retries or repeated prior-product reads were
used.

### December 31 · referee review and forecast comparator

Added an executable product-held-out constant probability comparison and
headline calibrated-cap audit (30 existing reference-screened codes; no
new catalog calls). The live Brier score is 0.074927 compared with 0.063469
for the unconditional forecast; gross predictions average 505.52 cents
against 84.34 cents observed. At the two-second fee the cap selects three
in every fold and live gains 0.065036 cents per product. Paired intervals
condition on cross-fitted decisions; deletion sensitivity remains separate.
Reconciled the current question, manuscript, Level 1 configuration, public
readmes, site text and artifact note. The [review assessment](track-a-referee-review.md)
records the remaining substantive blockers. No prospective freeze, source
rights determination or change to January 4 review timing.

### December 31 · schedule and rare-win audit

Push 53037341606 and PR 53037347060 passed at 8e681fb. Rechecked the
FTC time proxy, provider rate cards, Track A access rules and prior shopbot
work. The rescore of existing decisions found 12 price improvements across
six codes, ten above the paid2 fee. All six skipped calls had zero gross
saving. Even with hindsight the final action could save at most 1.832 cents
on average versus serial exhaustion. Under the compact paid2 schedule,
parallel exhaustion costs 2.806 cents less than the live policy. The private
checker now verifies those calculations from the same decisions and the
staged schedule. Equal-duration calls, unchanged offers and full exposure
to delay are assumptions. No source calls, cohort changes or new scoring
of held-out products. Next verify review access to the underlying inputs,
keep the new sample separate and report remaining gaps on January 4.

### December 31 · revised forecast and offline replication

Push 53040116284 and PR 53040123103 passed at d71f826. The exploratory
[comparison](../research/quote-comparison.json) improves mean calibration
on the 30 codes, but the constant probability still scores slightly better.
All 180 calls continue under paid2, tying the cap. The nested 37 and 94
screens are sensitivity checks. The [two-file check](live-decision.md#replicate-the-exploratory-correction-offline)
needs no private rows. Its inputs cannot verify the underlying offers.
No new observations, no default change and no prospective scoring.
Next verify independent US offer access and compare the original and
revised forecasts on disjoint products only after the design is frozen.


### January 1 · bounded EcoFlow exact-variant feasibility pass

A new exact-variant screen used the EcoFlow SKU `EFL-GeneratorChargingAdapter` across the manufacturer and three US retailer pages. All four pages identify the same adapter and matching 240V/30A, 1.6 ft specification. Availability does not support a comparison: EcoFlow and Wellbots explicitly show sold out, Automaxx contains contradictory in-stock and out-of-stock text, and only Off Grid Stores shows in stock. That leaves one positive third-party offer, not the required three independent owners. The pages do not provide a common observation timestamp, independently verified corporate ownership, complete condition fields or destination-specific stock. Record [the release-safe lead](../research/us-public-offer-leads-02.json) once, keep it developmental, and do not score or add it to the prospective frame. No retries, API calls, paid services or checkout actions were used.


### January 1 · bounded Tombow exact-variant feasibility pass

A new development screen used Tombow MONO Zero silver round, SKU `57305`, UPC `085014573054`. The manufacturer and four retailer pages identify the same single-unit, round 2.3 mm variant. The Yard Art Supplies, Analog Stationer and Merri Artist pages each show positive availability; Blick exposes the same UPC and silver-round description but no current price or positive-stock field in the opened content. This is promising identity coverage, but it is not a usable study deck: the pages have no shared observation timestamp or dated feed, destination-specific US availability is not established for the three positive pages, and ownership/upstream dependence remains unadjudicated. Record [the release-safe lead](../research/us-public-offer-leads-03.json) once, keep it developmental, and exclude it from policy scoring and the prospective frame. No retries, API calls, paid services or checkout actions were used.

### January 1 · bounded Breg exact-variant feasibility pass

A new development screen checked Breg part `09915` (Polar Care Cube/Glacier 4-foot extension tube) against the manufacturer and seven public retailer pages. Seven pages exposed the exact part number; four opened pages exposed an in-stock signal with a price, but no common current timestamp was available. Supply Physical Therapy and Supply Cold Therapy share contact/link evidence, My Cold Therapy identifies itself as a distributor, MedMart was stale in the opened content, DME-Direct had only a page-level stock statement, and SupremeMed exposed a conflicting UPC. This does not establish three independent owners, a shared timestamp, destination-specific US availability, or reusable anonymous access.

Record [the release-safe lead](../research/us-public-offer-leads-04.json) once, keep it developmental, and exclude it from policy scoring and the prospective frame. No retries, API calls, paid services or checkout actions were used.

### January 1 · bounded DJI Mavic 4 Pro battery feasibility pass

A new development screen checked DJI part `CP.MA.00000845.01` and UPC `190021135352` across six public retailer pages. All six exposed the same Mavic 4 Pro battery identity. B&H and Abt exposed immediate purchase/US delivery signals; DroneNerds exposed USA shipping with a 2–4 week reserve window; Volatus required contact to purchase; Adorama exposed identity without current price or stock; and LambdaTek used a VAT-inclusive price basis with US destination delivery unverified.

This is stronger cross-retailer identity coverage, but it still fails the study gate: no shared observation timestamp, independent corporate-owner/upstream adjudication, consistently structured condition/unit fields, or verified destination-specific stock across three independent owners. Record [the release-safe lead](../research/us-public-offer-leads-05.json) once, keep it developmental, and exclude it from policy scoring and the prospective frame. No retries, API calls, paid services or checkout actions were used.

### January 1 · final-inspection precision and review gate

The corrected DJI parent a592700 now has successful push and pull-request
CI (53234115539 and 53234119623); the delayed manuscript job completed.
Verified the four-file aggregate checker independently in a clean local
directory with isolated Python and no private inputs. The [January review
handoff](track-a-january-review.md) now records the exact three-seller
rare-win identity, illustrative product-level precision scenarios, the
source-admission funnel, a draft prospective final-inspection comparison,
and current Track A requirements. The new executable precision check is
development-only. It calculates illustrative win-rate precision, not
dollar-effect power or a study lock. No new catalog queries, prospective
scores, markets, or changes to runtime defaults. A durable permitted source,
verified product-level evidence, an economic margin and anonymous input
access remain required. Do not repeat the five recorded page screens;
complete the independent claim audit and author-review package by January 4.

### January 2 · cumulative CI and review handoff

The cumulative head `9390f13` remains the draft PR head and targets `main`. Push run [53248929700](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/53248929700) and pull-request run [53248936391](https://github.com/ahnafyy/autonomous-merchant-search-or-stop/actions/runs/53248936391) both passed evidence, packages, site, and manuscript jobs; the push log records lint and 311 Python tests. The independent aggregate replay and live-precision calculation remain conditional checks, not fresh product evidence. The unresolved review gates are independently verified fresh US offers, durable anonymous reviewer access, and author-approved economic precision. The anonymous PDF passed CI; local visual rebuild was not possible because the pinned TeX format and offline fallback bundle are absent. No new source requests, scores, or runtime defaults were added.
