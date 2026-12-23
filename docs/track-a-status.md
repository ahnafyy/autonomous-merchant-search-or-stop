# Track A research log

The working manuscript builds on the open fixed-depth study. Preserve the original
SKU replay for audit only. Do not fit or score confirmatory models on the pilots.
The target is [Decision Sciences, Agentic Era, Track A](https://onlinelibrary.wiley.com/page/journal/15405915/homepage/call-for-papers/agentic-era-decisions).
Use the rolling route if the data need more time.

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
