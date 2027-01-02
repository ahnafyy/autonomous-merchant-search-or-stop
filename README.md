# Agentic Shopping: Search or Stop

## Should the agent check another seller?

A buyer can keep the best quote. In this fictional example, only one of 100
comparable searches found a better third offer. That offer saved $30. The
expected saving is 30 cents. A ten-cent lookup leaves 20 cents of net value.
Remove the single discount and the decision reverses.

The live function is available in this source revision. Build locally until
a registry release includes it.

```python
from agentic_shopping_search_or_stop import live_decision

history = [[10000, 10000, 7000]] + [[10000, 10000, 10000]] * 99
decision = live_decision(quotes=[10000, 10000], history=history,
                         cost_minor=10, can_inspect=True, min_samples=20)
assert decision["action"] == "SEARCH"
assert decision["net_minor"] == 20
assert decision["incremental_cost_minor"] == 10
```

```js
import { liveDecision } from "agentic-shopping-search-or-stop";

const history = [[10000, 10000, 7000], ...Array(99).fill([10000, 10000, 10000])];
const decision = liveDecision({
  quotes: [10000, 10000], history, costMinor: 10, canInspect: true, minSamples: 20
});
console.log(decision.action, decision.net_minor, decision.incremental_cost_minor); // SEARCH 20 10
```

See the [Python](packages/python/README.md) and [JavaScript](packages/javascript/README.md)
guides for input contracts, abstention and cost units.

### What the live rule did

In the exploratory 30-code replay the rule searched in 174 of 180 orders.
At a modeled two-second lookup it saved 82.46 cents per product over
stopping at two, but only 0.065 cents over always checking three. Deleting
one product can reverse that last result. At this fee the calibrated cap always
selects three, and the live probability forecast has higher Brier error
than a simple holdout-trained constant forecast. The study cannot establish
realized buyer savings. See the [experiment, checks and release checklist](docs/live-decision.md)
and [machine-readable results](research/live-replay.json).

## Historical benchmarks and other APIs

**Make "one more seller?" a deterministic, auditable decision.**

`agentic-shopping-search-or-stop` helps shopping agents decide whether another
merchant inspection is worth its time, tokens, API calls, and money. The one-step calculator returns
`SEARCH` only when the next inspection fits the remaining budget and its expected
saving exceeds its declared cost. Otherwise, it returns `STOP` with a complete
decision breakdown.

The runtimes are local decision utilities. They make no network calls, hold no
credentials, and never authorize a purchase.

Both packages expose the paper's **fitted UCP policy**, a **fixed-depth cap**
and a **one-step calculator**. The fitted policy uses the observed price history
and remaining sellers. The calculator estimates the saving from one more
inspection using your price samples. All three return a search decision.
A stop decision leaves purchase approval with the host.

<!-- ucp-results:start -->
## What the replay found

**Exploratory historical results.** Some merchant codes join unrelated products.
A parent listing minimum could also stand in for an individual variant price.
These comparisons cannot establish realized savings on an identical purchase.

On 1,381 held-out UCP SKUs, the learned policy beat
exhaustive search on normalized cost across all three modeled workloads.
Calibration chose a two-seller cap each time. Every paired 95% interval
for the normalized difference against that cap included zero.

| Fee per inspection | Adaptive | Fixed cap | Search all |
| ---: | ---: | ---: | ---: |
| $2.52 | $406.94 | $409.04 | $401.55 |
| $10.21 | $424.78 | $424.42 | $426.81 |
| $25.55 | $460.61 | $455.11 | $477.24 |

The table shows mean modeled dollars per SKU, including inspection fees.
Normalized cost divides each total by its deck median before averaging.
At the lowest fee, exhaustive search costs less in dollars. The fixed-cap
comparison is exploratory. The intervals leave the advantage of adapting
to observed prices unresolved.

At the modeled $10.21 fee, the fixed cap costs less than exhaustion.
The all-pairs ranking can flip by dropping 170
whole codes, or 208 when only flagged codes
are eligible for removal. Removing every flagged code preserves the ranking.

Six development runs made 77 live catalog searches. Among 52 variants
in the last four runs, none had both recognized new condition and single-pack
evidence. All live runs are excluded from policy scoring.

[Methods and paired intervals](https://ahnafyy.github.io/autonomous-merchant-search-or-stop/paper/#results)
<!-- ucp-results:end -->

## Install

Choose the integration that fits your agent host:

### Python

```bash
pip install agentic-shopping-search-or-stop
```

See the [Python package guide](packages/python/README.md).

### JavaScript

```bash
npm install agentic-shopping-search-or-stop
```

See the [JavaScript package guide](packages/javascript/README.md).

### Agent Skill

```bash
npx skills add ahnafyy/autonomous-merchant-search-or-stop
```

The Skill gives compatible agents a safe procedure for calling either runtime.

## What it provides

- **Hard budget gate:** time, token, call, and API-spend limits are checked before
	another merchant inspection.
- **Economic comparison:** expected retained-offer savings are compared with the full
	declared inspection cost, including resource shadow prices.
- **Decision breakdown:** every result includes feasibility, expected saving, cost
	components, net value, and reservation price.
- **Tool-ready contract:** both runtimes expose the same narrow JSON decision schema;
	the host adapts the provider-specific outer envelope.
- **Host control:** merchant access, credentials, validation, and purchase approval
	remain outside the model and outside this package.

## One-step decision rule

```text
SEARCH iff the next inspection fits the remaining budget
			 and expected retained-offer saving > inspection cost
```

The host supplies same-product price samples, the best retained price, expected
resource use for the next inspection, and remaining budgets. The runtime returns the
decision; the host remains responsible for dispatching tools and reconciling actual
usage.

## Public integrations

- Python: `RecalledSearchHook`, `pandora_decision`, `ucp_replay_action`, `fixed_depth_action`,
	`recalled_search_tool_schema`, and `run_recalled_search_tool`
- JavaScript: `createRecalledSearchHook`, `decideRecalledSearch`, `ucpReplayAction`, `fixedDepthAction`,
	`recalledSearchToolSchema`, and `runRecalledSearchTool`
- Agent Skill: `agent-shopping-search-or-stop`

## Reproduce the results

Run `make build` after installation, then `python scripts/export_ucp_policy.py`
and `python scripts/sync_readmes.py` to refresh both package models and the four README
tables. Run `python scripts/check_replay_packages.py` to verify both implementations
against every held-out path. Run `make paper` and `make site` to rebuild the manuscript
and site from the same artifacts. See the [study design](research/question.md).

## Development

```bash
make install
.venv/bin/python -m pytest
.venv/bin/python -m ruff check .
npm test --prefix packages/javascript
npm run pack:check --prefix packages/javascript
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full validation workflow.

## Additional evidence

The following comparisons use total cost divided by the deck median price.

- In the held-out UCP replay, adaptive stopping beats costed search-all across all
	three declared real-dollar scenarios over 1,381 SKU clusters
	(`UCP-PANDORA-REPLAY-001`).
- At zero inspection cost, search-all wins. At one-hundredth and one-tenth of the
	registered workload, the comparison is inconclusive. At the registered workload
	and ten times it, adaptive stopping wins (`UCP-MARKET-RATE-SENSITIVITY-001`).
- The smaller Shopify replay is exploratory because identity matching changed after
	collection. Only its highest-cost scenario favors adaptive stopping
	(`PANDORA-ADVANTAGE-001`).

Read the [paper source](paper/) and [executable claim ledger](research/claims.yml)
for intervals, methods, and scope. The package itself is tested against shared
conformance vectors.

## License

Code is available under the [MIT License](LICENSE).
