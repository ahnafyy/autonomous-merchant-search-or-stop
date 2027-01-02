# When is one more seller worth checking?

After each new offer, keep the cheapest executable offer. The runtime returns the probability of improvement, conditional saving, variance, incremental cost, and net gain together. Search when the chance of beating it times the mean saving given an improvement exceeds the incremental cost. This solves the last inspection under recall. With several sellers left, the rule is myopic. Information from an otherwise unprofitable inspection may make later searches worthwhile.

[Run either example](../README.md) with integer prices in the same currency and minor unit. A one percent chance of saving $30 covers a ten-cent check. A one percent chance of saving $3 does not. Equally large price increases contribute to variance but have zero value to a buyer who can keep the previous offer.

## Implementation checklist

| Deliverable | Check and evidence |
| --- | --- |
| Python and JavaScript | Built source and wheel distributions and npm archive. [Parity check](../scripts/check_live_parity.py) compares all fields on 180 histories at nine costs. |
| Paper | [Decision rule](../paper/sections/03_live.tex) and [results](../paper/sections/04_live.tex) in both complete manuscript builds. |
| Website | [Interactive example](../site/src/components/LiveQuote.astro) calls the same JavaScript implementation with fictional history. Desktop and mobile tests cover the built site. |
| Documentation | Root and package READMEs, agent instructions, paper page, cover letter, disclosures and artifact note updated. |
| Robustness | [Replay](../research/live-replay.json), product deletions with refitting, forecast diagnostics, single-win sensitivity and anonymous recomputation. |
| Before release | Review the uncertain variant prices, calibration, redistribution permissions and anonymous manuscript. Obtain author approval before submission or publication. |

## Host responsibilities

Supply completed historical paths with similar products, seller order, eligibility and price basis. Exclude the target and future observations. After each response append its quote and call the function again. The host supplies permission to inspect and pays only the extra cost of the next action. Set a minimum support threshold based on validation. The default of one is permissive. An abstention requires a host fallback. Repeated permutations do not create independent evidence.

For costs in cents, add incremental API fees, input and output tokens multiplied by their respective per-token rates, separately billed compute and blocked seconds times the buyer's dollar value per hour divided by 36. Avoid counting bundled fees twice. Background work can have zero blocked seconds. [Cost assumptions](us-wait-replay.md) are scenarios. Replace them with measured usage before deployment.

The rule groups paths by depth and the last quote's direction relative to the previous best. It multiplies each compatible next-to-opening price ratio by the current opening quote. It returns the fraction below the best, average improvement among wins, population variance of projected prices, average positive saving across all paths and net gain. Dropping the largest win tests dependence on one event. It does not give a confidence bound.

## Evidence and reproduction

The matching screen found 95 candidates, 37 passed the within-merchant uniqueness check and 30 had corroborating references. Historical variant prices and seller independence remain uncertain. All six orders of each first eligible three-seller day give 180 dependent paths. Each prediction excludes every order of its own product. This retrospective design cannot establish prospective calibration.

Only 12 third quotes improved the price. At 1.951 cents the rule checked 174 times. Per decision it gained 82.46 cents against stopping at two and 0.065 cents against checking all three. Deleting one product and refitting moved the latter difference from about −2.83 to +0.067 cents. At 6.255 cents the rule lost 2.31 cents against checking all three. After a drop it forecast 30.9% improvements and observed 3 in 29. Validate on future, fully observed searches by price band and category before relying on the forecasts.

From the repository root with the project and its Python package installed and Node available, run the following commands with the historical inputs present.

```sh
python -m scripts.live_replay > /tmp/live-replay.json
cmp research/live-replay.json /tmp/live-replay.json
python -m scripts.check_live_parity
python -m pytest tests/test_live.py
npm test --prefix packages/javascript
python scripts/sync_readmes.py --check
```

## Provider and time-value sensitivity

The [model pricing replay](model-pricing-sensitivity.md) varies API token prices,
workload, tool fees and visible delay on the same 30 development products.
It includes Astra, Sol, Opus, Fable, a no-model direct lookup, a calibrated
fixed cap and a parallel-all alternative. Pass the relevant marginal cost to
both runtimes; do not hard-code a provider or infer its performance from its rate.

## Replicate the exploratory correction offline

Copy [quote_check.py](../scripts/quote_check.py) and
[quote_counts.json](../scripts/quote_counts.json) into an empty directory.
Run `python -I quote_check.py` with Python 3.11 or later. No imports from the
project, service calls, accounts or individual quotes are required.

Sorted ranks 000, 001, 011 and 012 mean all equal, tied low, tied high and
all distinct. Each code contributes six labeled permutations. A unique low
price wins twice when it comes last. For the alternative estimate, average
the full training distribution of gross reductions with the distribution
conditional on the first two prices tying or differing. Omit the target
code throughout. Within each winning pattern the coefficients of the
winning gaps in the overall mean forecast are identical by symmetry.
The two aggregate winning means therefore suffice for that linear mean.
This shortcut cannot recover individual forecasts or nonlinear decisions
at arbitrary fees. The supplied conservative lower bound of 19 cents on
every pooled training mean guarantees that even the pooled half covers
the 1.951-cent fee. The program rejects fees outside this certificate.

Compare the output with the ucp_reference_checked row in
[the results](../research/quote-comparison.json). With historical inputs,
`python -m scripts.quote_comparison` rebuilds the aggregate inputs and
checks the count-based arithmetic against individual predictions on
three overlapping screens. Tests compare all reported values at six
decimal places. This diagnostic leaves both runtime defaults unchanged.
