# agentic-shopping-search-or-stop

## Should the agent check another seller?

A buyer can keep the best quote. In this fictional example, only one of 100
comparable searches found a better third offer. That offer saved $30. The
expected saving is 30 cents. A ten-cent lookup leaves 20 cents of net value.
Remove the single discount and the decision reverses.

The live function is available in this source revision. Build locally until
a registry release includes it.

```js
import { liveDecision } from "agentic-shopping-search-or-stop";

const history = [[10000, 10000, 7000], ...Array(99).fill([10000, 10000, 10000])];
const decision = liveDecision({
  quotes: [10000, 10000], history, costMinor: 10, canInspect: true, minSamples: 20
});
console.log(decision.action, decision.net_minor, decision.incremental_cost_minor); // SEARCH 20 10
```

Append each new comparable quote and call again. Use positive integer
minor units in one currency. History contains completed reference paths in
offer order, excluding this product and any future quotes from this session.
Choose comparable categories, price ranges, condition, shipping basis and seller
order before fitting. The runtime filters on depth and whether the latest quote
tied, improved on or exceeded the previous minimum. It scales each historical
next price by the ratio of opening prices. It performs no network requests.

Pass the incremental cost in the same minor units, including API, input and
output tokens, application compute and only additional exposed waiting.
The host must check availability, permissions, time and budgets on each call.
A denied permit returns STOP. With permission and insufficient history,
ABSTAIN means use the host's declared fallback. The support default is one
matching path. Twenty in the example illustrates host configuration. Paths
from one product can be dependent.

The output includes probability, conditional_saving_minor, expected_saving_minor,
variance_minor2, incremental_cost_minor, net_minor, net_without_largest_minor, samples and improvements.
Undefined estimates are null (None in Python). Dispersion alone cannot
identify a bargain. The deletion check removes one path, not an entire
product. The rule looks one step ahead and is exact for the empirical
distribution at the last opportunity. It is a heuristic earlier in a search.

## Existing runtime and controls

Add a deterministic, budget-aware `SEARCH` or `STOP` decision to a JavaScript
shopping agent. The package is dependency-free, browser-safe, and makes no network
calls.

The host owns LLM calls, merchant tools, credentials, and purchase execution. This
package makes deterministic decisions; it never contacts a merchant.

```bash
npm install agentic-shopping-search-or-stop
```

Both packages expose the paper's **fitted UCP policy**, a **fixed-depth cap**
and a **one-step calculator**. The fitted policy uses the observed price history
and remaining sellers. The calculator estimates the saving from one more
inspection using your price samples. All three return a search decision.
A stop decision leaves purchase approval with the host.

## Replay the fitted policy

Use a local installation from this checkout for the replay and fixed-depth APIs
until your registry version includes them. Five sellers are available in this
example. The first two quoted $100 each. The learned rule continues under the
catalog-expansion workload. A fixed cap of two stops.

```js
import { ucpReplayAction } from "agentic-shopping-search-or-stop";

console.log(ucpReplayAction({
  scenario: "catalog_expansion", inspected: 2, sellers: 5,
  firstMinor: 10000, bestMinor: 10000, canInspect: true,
})); // SEARCH
```

Select `catalog_expansion`, `agentic_review_2m` or `long_horizon_research_5m`.
Use only observed prices in cents. The caller verifies that the next inspection
is permitted and affordable. An unseen state or exhausted horizon returns
`STOP`. These are frozen research policies calibrated for the study workloads.

## One-step calculator

Call `createRecalledSearchHook` after every seller reveal when the agent can retain
the best offer it has already seen. The hook implements:

```text
SEARCH iff feasible and E[max(best retained offer - next price, 0)] > inspection cost
```

Prices and API spend are integer USD minor units. Resource shadow prices may be
fractional numbers: `time_ms` is a duration in milliseconds whose shadow price is
minor units per second, and `tokens` is charged in minor units per thousand tokens.
The host calibrates next-price samples and remains responsible for dispatching tools,
enforcing actual budgets, and executing purchases.

```js
import { createRecalledSearchHook } from "agentic-shopping-search-or-stop";

const afterOffer = createRecalledSearchHook({
  priceSamplesMinor: [8900, 9400, 10200, 11100],
  shadowPrices: { time_ms: 8, api_calls: 2 },
});

const decision = afterOffer({
  currentBestMinor: 10000,
  nextInspectionResources: { time_ms: 12000, api_calls: 1, api_cost_minor: 18 },
  remainingBudget: { time_ms: 45000, api_calls: 3, api_cost_minor: 100 },
});

console.log(decision.action); // SEARCH
```

`decideRecalledSearch` exposes the same calculation without closing over the calibrated
samples. Both return feasibility, expected saving, the full inspection-cost breakdown,
net value, and reservation price so an LLM host can log or render its decision.

## Fixed-depth comparison

The source version includes this helper. Use a local install from this checkout
until your registry version exports it. Set the permit flag only when another
eligible seller is available, the budget fits and the host allows the call.
Choose the cap from calibration data for your workload.

```js
import { fixedDepthAction } from "agentic-shopping-search-or-stop";

console.log(fixedDepthAction({ inspected: 1, depth: 2, canInspect: true })); // SEARCH
console.log(fixedDepthAction({ inspected: 2, depth: 2, canInspect: true })); // STOP
```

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

## LLM tool registration

`recalledSearchToolSchema()` returns a portable `{ name, description, input_schema }`
object, and `runRecalledSearchTool()` executes that payload. Adapt only the outer tool
envelope for the chosen provider.

```js
import {
  recalledSearchToolSchema,
  runRecalledSearchTool,
} from "agentic-shopping-search-or-stop";

const schema = recalledSearchToolSchema();

// OpenAI Chat Completions-style registration:
const openaiTool = {
  type: "function",
  function: {
    name: schema.name,
    description: schema.description,
    parameters: schema.input_schema,
    strict: true,
  },
};

// Anthropic Messages-style registration:
const claudeTool = schema;

// When either model emits decide_recalled_search arguments:
const decision = runRecalledSearchTool(modelToolArguments);
```

The model is a caller, not the decision authority. Validate seller identity and the
same-product calibration sample before calling the tool, enforce actual tool permits
separately, and keep purchase authorization outside the model-tool loop.

## Agent Skill

For a cross-agent procedure that registers and calls this runtime safely, install
`agent-shopping-search-or-stop` from this repository with:

```bash
npx skills add ahnafyy/autonomous-merchant-search-or-stop
```

The skill complements this package; this package remains the deterministic decision
implementation.

## Public API

- `ucpReplayAction` replays a fitted workload policy.

- `fixedDepthAction` compares the inspected count with an explicit cap.

- `decideRecalledSearch` — decide `SEARCH` or `STOP` after a retained-offer reveal
  using calibrated next-price samples and declared costs.
- `createRecalledSearchHook` — bind calibration samples and shadow prices once for a
  seller-tool loop.
- `recalledSearchToolSchema` / `runRecalledSearchTool` — register and execute the
  portable `decide_recalled_search` model-tool contract.

## Operational boundaries

The public runtime surface is `ucpReplayAction`, `fixedDepthAction`, `decideRecalledSearch`, `createRecalledSearchHook`,
`recalledSearchToolSchema`, and `runRecalledSearchTool`. The package contains no
merchant clients, provider SDKs, credentials, or network calls. Your host must provide
trustworthy same-product calibration samples, enforce actual resource budgets, validate
offers, and remain the sole authority for external tool calls and purchases.
