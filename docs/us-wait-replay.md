# When is a third price worth the wait?

December 30, 2026 · Historical USD sensitivity analysis

The original 30-second scenario assigned $5 per minute to waiting. That input
alone accounted for $2.50 of $2.52275 per reveal. It was an assumption without
shopper evidence. It materially changes the conclusion. In the historical
USD panel, the adaptive rule stopped early in 75.28% of searches at that fee.
Retaining the old token counts, search fee and duration, substituting $25.81 per
hour and adding orchestration compute reduced this share to 0.82%.

This audit uses the original ten September dates. No Croatian offer enters the
training or evaluation. The [December 27 source audit](track-a-status.md#december-27--anonymous-longitudinal-price-list-feasibility)
looked for dated, machine-readable offers with product identifiers when the
[Shopify Catalog guidelines](https://shopify.dev/docs/agents/catalog#usage-guidelines)
limited systematic collection and retention. The [Croatian publication rule](https://narodne-novine.nn.hr/clanci/sluzbeni/2026_11_132_1584.html)
made that a useful feasibility check. The [251-product EUR exercise](three-seller-replay.md)
remains a separate exploratory study. USD denomination alone does not verify
seller geography. These results do not qualify as prospective evidence.

## What to spend on the next seller

After two quotes, their costs are sunk. With one remaining seller and free recall,
search if the conditional expected reduction in the best price exceeds the
additional search API, token and application compute charges plus the value
of incremental user-visible delay. A caller that already dispatched a request
can save only the charges still avoidable. With multiple sellers left, continuing
also buys the option of using the reply to decide what to do next.

The original model tracks the best price relative to the first. It cannot tell
a tie from a worse second quote. We explored a separate dollar rule that
distinguishes equal from different quotes. We used the historical identical-title
screen and dates with exactly three seller domains, averaging all six orders
per date and giving every code equal weight. Among 94 calibration codes, the
third seller's estimated gross value was **1.988 cents after equal prices**
and **31 cents after different prices**. Four codes contributed gains in the
first case and just one in the second. The split was chosen during exploration.
The values are unstable and should be tested on a fresh sample.

| Scenario | Third call, cents | After equal prices | After different prices |
| --- | ---: | --- | --- |
| Direct structured endpoint, pilot timing proxy | 0.277 | Search | Search |
| Paid, 2 seconds in background | 0.517 | Search | Search |
| Paid, 2 seconds visible at $19/hour | 1.573 | Search | Search |
| Paid, 2 seconds visible at $25.81/hour | 1.951 | Search | Search |
| Same, 2,000 extra input tokens each call | 2.101 | Stop | Search |
| Paid, 8 seconds visible at $25.81/hour | 6.255 | Stop | Search |
| Paid, 32 seconds visible at $25.81/hour | 23.472 | Stop | Search |
| Original flat fee | 252.275 | Stop | Stop |

At two seconds, the compact third request adds 0.5 cents for search,
0.01635 cents for tokens, 0.000853 cents for application compute and
1.43389 cents for waiting. The estimated tie boundary is about 2.05 seconds.
The 0.037-cent margin is too small to justify a precise production cutoff.

In the 46 held-out three-seller codes, 45 could generate a tie and none of
those ties hid a cheaper third price. Seven could generate different prices.
Only one code yielded any improvement, and it drove the entire gross gain.
At eight seconds, searching only after different prices saved 5.58 cents per
code versus always taking three and 28.31 cents versus always taking two.
Removing the most influential code reversed the latter result to a loss of
0.56 cents. The rule remains a hypothesis. The groups overlap because
different orders of one code can generate both histories.

## Original policy refitted under each schedule

We reproduced the original three dollar means to the cent with the old
schedule. We retained 2,072 calibration codes, 1,381 held-out codes, 32 seeded
orders per product-day and 83,040 held-out paths. The original backward
recursion uses relative price bins and trajectory weights. Both that fit and
the fixed depth selected on calibration minimize normalized loss. The table
shows dollar totals averaged equally over codes, plus the fraction that
stopped before exhaustion, averaging within code first. A cap above the
seller count searches all available sellers.

| Workload | Early stop | Tuned cap | Adaptive USD | Cap USD | All USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 75.28% | 2 | 406.9367 | 409.0413 | 401.5451 |
| Original workload with revised time and compute | 0.82% | 5 | 394.0487 | 394.0372 | 394.0359 |
| Structured direct | 0.33% | 8 | 393.2674 | 393.2632 | 393.2629 |
| Paid, background | 0.41% | 8 | 393.2752 | 393.2710 | 393.2708 |
| Paid, 2 seconds | 0.41% | 7 | 393.3226 | 393.3182 | 393.3179 |
| Paid, 8 seconds | 0.43% | 6 | 393.4656 | 393.4604 | 393.4594 |
| Paid, 32 seconds | 0.82% | 5 | 394.0381 | 394.0266 | 394.0252 |

At two seconds the adaptive policy cost 0.47 cents more per code than all
serially. The normalized cap-minus-adaptive interval includes zero. With
independent requests launched together, all cost $393.2851, saving 3.28 cents
versus all serially. Parallel requests pay all per-call charges, each with
a standalone prompt. Overlapping four seconds of other work instead makes
the first two serial calls free of exposed waiting and charges the third
two seconds. Neither scheduling scenario was observed in production.

The [historical title check](../paper/generated/diagnostics.tex) flagged 950
codes with at least one pair of titles sharing no words. Even the 47 codes
with identical normalized titles can have different variants or parent-level
minima. On these 47 codes the original adaptive rule searched all sellers at
two seconds. All beat a two-seller cap by 34.17 cents on average, with a
paired 95% range from −1.95 to +99.55 cents. This includes one code beyond
the three-seller subset and uses the original sampled orders. The aggregate
file reports pointwise 2,000-draw paired code bootstrap ranges conditional
on the fitted policies, shared sellers and dates. No claim of realized
savings, independent merchants or nationally representative behavior follows.

## Evidence and modeling choices

The [FTC analysis, pp. 139–140](https://www.ftc.gov/system/files/ftc_gov/pdf/r311003consumerreviewstestimonialsfinalrulefrn.pdf)
uses $25.81/hour to value time reading online reviews. [Goldszmidt et al.](https://www.nber.org/papers/w28208)
estimate about $19/hour from randomized rideshare offers. Neither measures
agent latency. [Online shopping experiments](https://doi.org/10.1109/TPC.2008.2000340)
vary inventory feedback from 2 to 32 seconds and show shopping behavior
changes. [Cook and Randriamaro](https://www.sciencedirect.com/science/article/pii/S0167268122001639)
find that the ability to occupy oneself changes waiting compensation.
We use nominal benchmarks and illustrative durations, with zero delay cost
when no attention or deadline is displaced. We do not estimate abandonment.

For the direct case, 77 historical book searches averaged 386.66 ms
(median 300.16 ms), excluding discovery, pacing and model work. We price
the mean duration, and use the expected maximum of independent empirical
draws for concurrent calls. Zero incremental tool and model charges assume
a structured integration. Billing was unobserved. For paid examples the
assumed end-to-end latency includes retrieval and inference.

We model one [Brave Search](https://brave.com/search/api/) request at $5 per
thousand per seller, then local extraction and one [GPT-5.4 mini](https://developers.openai.com/api/docs/models/gpt-5.4-mini)
pass at $0.75/$4.50 per million uncached input/output tokens. The illustrative
JSON payload grows from 83 to 292 input tokens, with 17 output tokens.
These are local counts of synthetic content. Wrappers, reasoning, retries,
additional fetches and cache discounts are excluded. The larger case adds
2,000 input tokens per request. [AWS Lambda](https://aws.amazon.com/lambda/pricing/)
uses US x86 first-tier rates after allowances, $0.20 per million requests
and $0.0000166667 per GB-second, 256 MB held throughout each call, rounded
up to milliseconds. Model compute is already included in token prices.
The original workload comparison retains its declared $0.01 tool and
$0.01275 model cost. No external paid calls were placed.

## Reproduce

With the existing historical inputs, Python 3.11+ and tiktoken 0.14.0,
run the following from the repository root. The tokenizer may download
its public vocabulary on first use. No merchant data is sent to a model.

```sh
PYTHONPATH=packages/python/src:. python -m scripts.us_wait_replay > /tmp/us-wait.json
cmp /tmp/us-wait.json research/us-wait-replay.json
PYTHONPATH=packages/python/src:. python -m pytest tests/test_us_wait_replay.py
```

[Aggregate results](../research/us-wait-replay.json) · [Replay code](../scripts/us_wait_replay.py)
