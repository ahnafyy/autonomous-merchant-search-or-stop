# How much does the next quote buy?

December 30, 2026 · exploratory Croatian personal care replay

At a modeled €0.05 per quote, the adaptive rule saved 5.21 euro cents per
candidate on average against a fixed search depth trained on the same brands
and using the same seller order. The advantage fell to 2.12 cents at €0.10
and reversed at €0.25. All three resampling ranges include zero. The result
motivates a fresh test of cost sensitivity. It cannot establish a general
advantage for adaptive search.

## What happened after a tie?

For the 124 product codes where Prima and Salus quoted the same amount,
Mandis quoted less on five, the same on five and more on 114. With free
recall, a buyer keeps the lower previous quote. The five improvements added
up to €2.74 across the 124 decisions. Thus the average gross saving was
€0.0221. At five cents per additional quote the net cost of always checking
Mandis after that tie was €3.46 across 124 decisions. The two other pairs
each tied on only six products. This result is specific to the pair.

Under a uniformly random order, the third seller improved on the first two
in 262 of 1,506 orderings (17.4%). The 251 products carry equal weight.
For prices a ≤ b ≤ c, any two sellers give mean retained price (2a + b)/3.
The final reveal therefore saves (b − a)/3 on average before fees, including
ties. Averaging that quantity gives **6.54 euro cents**. That is the break-even
fee for always checking three instead of two under random order on this day.
It is not a threshold for every product or seller pair.

## Separating search order from the stopping decision

The [source screen](croatian-webshop-audit.md#december-30--personal-care-and-price-dependence)
identified 251 candidate codes with matching brand and volume, positive posted
prices and availability labels from all three stores. We reproduced the
committed audit exactly from the three dated files and verified their SHA-256
digests. This follow-up reanalysis uses those observations once. There are
no new product-days. All remain excluded from confirmation.

Each of five folds leaves an entire brand out of training, predicts that
brand and weights each product equally. We fit the repository's scale-aware
stopping rule on the other four brands. The fixed comparator chooses a
single depth of one, two or three from the same training data by minimizing
mean cost, breaking ties toward fewer requests. Both retain the best observed
price and pay for every inspection, including the first. All fees are
hypothetical and were chosen for exploration. A constant denominator of
100 in the loss function converts euro cents to euros. The secondary
normalized fit instead divides by the product median during training only.

We first evaluated all six orderings per product. After seeing the first
comparison we added a seller-aware check. In each training fold greedily
choose the next seller that minimizes the mean retained training price at
that depth. Resolve ties by source index. Both ranked rules get that same
order before seeing the test quotes. Only the adaptive rule can change its
depth after seeing prices. This distinction follows the partially adaptive
search formulation in [Chawla et al.](https://arxiv.org/abs/1911.01632).
Our empirical fit carries no approximation guarantee.

Mean modeled cost in EUR, including lookup fees. Lower is better.

| Fee | Random two | Random adaptive | Ranked first | Ranked two | All | Ranked fixed | Ranked adaptive | Mean ranked adaptive calls |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | 26.7992 | 26.7338 | 26.8336 | 26.8120 | 26.7337 | 26.7337 | 26.7393 | 2.725 |
| 0.01 | 26.8192 | 26.7637 | 26.8436 | 26.8320 | 26.7637 | 26.7637 | 26.7724 | 2.219 |
| 0.05 | 26.8992 | 26.8753 | 26.8836 | 26.9120 | 26.8837 | 26.9024 | 26.8503 | 1.295 |
| 0.10 | 26.9992 | 26.9974 | 26.9336 | 27.0120 | 27.0337 | 26.9525 | 26.9313 | 1.120 |
| 0.25 | 27.2992 | 27.3158 | 27.0836 | 27.3120 | 27.4837 | 27.0836 | 27.0992 | 1.120 |
| 0.50 | 27.7992 | 27.5809 | 27.3336 | 27.8120 | 28.2337 | 27.3336 | 27.3631 | 1.088 |
| 1.00 | 28.7992 | 28.0386 | 27.8336 | 28.8120 | 29.7337 | 27.8336 | 27.8336 | 1.000 |
| 2.00 | 30.7992 | 29.0386 | 28.8336 | 30.8120 | 32.7337 | 28.8336 | 28.8336 | 1.000 |
| 5.00 | 36.7992 | 32.0386 | 31.8336 | 36.8120 | 41.7337 | 31.8336 | 31.8336 | 1.000 |

At five cents, ranked adaptive cost less on 176 products, tied on 45 and
cost more on 30 compared with ranked fixed. Mean savings were positive
in every held-out brand. A simpler rule that only asks the highest-ranked
seller came within 3.33 cents of ranked adaptive at this fee and within
0.24 cents at ten cents. At zero fee, exhaustion weakly dominates by
construction. The learned rule can stop early when training reveals no
expected gain or a state is unseen.

## How sensitive is the result?

Savings below are ranked fixed cost minus ranked adaptive cost, in euro
cents per candidate. Positive values favor adaptation. The family check
holds out all three L’Oréal brands together, plus separate Eucerin and
Bioderma folds.

| Modeled fee in cents | By brand | 2.5th to 97.5th bootstrap percentiles | By family |
|---:|---:|---:|---:|
| 5 | 5.21 | −0.73 to 8.44 | 5.59 |
| 10 | 2.12 | −1.35 to 11.12 | 5.13 |
| 25 | −1.56 | −3.19 to 5.58 | −1.56 |

For these three selected fees, 1,000 paired resamples per fee draw products
with replacement within brand, keeping all three quotes together, and refit
seller ordering, depth and stopping rules on every draw. Seed 20261230.
These pointwise ranges condition on this date, seller trio and brand mix.
They cannot quantify dependence across suppliers or generalization to
unseen stores and dates. The choice of examples follows inspection of
the fee sweep. No confirmatory significance claim is warranted.

Prices exclude shipping. Listed stock may differ from checkout availability.
Product code, brand and volume may still hide different formulation, shade
or bundle. The ordering result may depend on these particular stores.
Before testing a new set, freeze fees, seller order, sample, exclusions and
evaluation dates. Keep seller choice and stopping as separate comparisons.

## Reproduce

Use the three hash-matched files named mandis.csv, prima.csv and salus.csv
from the [receipts](../research/croatian-webshop-read-07.json). The original
archives may expire. We retained a private copy for internal verification.
Independent long-term access remains unresolved. No raw rows are in this PR.

With the repository Python package installed, run from the repository root

```sh
python -m scripts.explore_three_sellers "$PRIVATE_DIR" > /tmp/three-seller-replay.json
cmp /tmp/three-seller-replay.json research/three-seller-replay.json
python -m pytest tests/test_explore_three_sellers.py tests/test_prospective.py
```

The [full output](../research/three-seller-replay.json) includes all fees,
fold choices, the ratio baseline, normalized fit, best training subset of
sellers and unseen-state frequencies. Metrics named cents include fees.
The historical US claims, confirmatory runner and study lock are unchanged.
