# agentic-shopping-search-or-stop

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

Add a deterministic, budget-aware `SEARCH` or `STOP` decision to a Python shopping
agent. The runtime decides whether another seller inspection is worth its expected
saving and remaining resource budget.

The host owns LLM calls, merchant tools, credentials, and purchase execution. This
package makes the decision and checks declared budget feasibility; it never contacts a
merchant.

```bash
pip install agentic-shopping-search-or-stop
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

```python
from agentic_shopping_search_or_stop import ucp_replay_action

assert ucp_replay_action(
    scenario="catalog_expansion", inspected=2, sellers=5,
    first_minor=10000, best_minor=10000, can_inspect=True,
) == "SEARCH"
```

Select `catalog_expansion`, `agentic_review_2m` or `long_horizon_research_5m`.
Use only observed prices in cents. The caller verifies that the next inspection
is permitted and affordable. An unseen state or exhausted horizon returns
`STOP`. These are frozen research policies calibrated for the study workloads.

## One-step calculator

Use `RecalledSearchHook` after each seller tool result when the agent can retain its
best observed offer. The hook applies this one-step rule.

```text
SEARCH iff the next inspection fits the remaining budget
     and E[max(best retained offer - next price, 0)] > inspection cost
```

Prices and API spend are integer USD minor units. Resource shadow prices may be exact
fractions: `time_ms` is a millisecond quantity whose shadow price is minor units per
second, and `tokens` is charged in minor units per thousand tokens. The host supplies
calibrated samples for the next seller, then owns tool dispatch, actual-usage charging,
credentials, and purchase execution.

```python
from agentic_shopping_search_or_stop import RecalledSearchHook

after_offer = RecalledSearchHook(
  price_samples_minor=[8_900, 9_400, 10_200, 11_100],
  shadow_prices={"time_ms": 8, "api_calls": 2},
)

decision = after_offer(
  current_best_minor=10_000,
  next_inspection_resources={"time_ms": 12_000, "api_calls": 1, "api_cost_minor": 18},
  remaining_budget={"time_ms": 45_000, "api_calls": 3, "api_cost_minor": 100},
)
print(decision["action"])  # SEARCH
```

`decision` contains the `expected_saving_minor`, each cost component,
`inspection_cost_minor`, `net_value_minor`, feasibility, and reservation price for
logging or an LLM tool response. Do not use seller observations from one product as
the calibrated price sample for another product.

## Fixed-depth comparison

The source version includes this helper. Use a local install from this checkout
until your registry version exports it. Set the permit flag only when another
eligible seller is available, the budget fits and the host allows the call.
Choose the cap from calibration data for your workload.

```python
from agentic_shopping_search_or_stop import fixed_depth_action

assert fixed_depth_action(inspected=1, depth=2, can_inspect=True) == "SEARCH"
assert fixed_depth_action(inspected=2, depth=2, can_inspect=True) == "STOP"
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

`recalled_search_tool_schema()` returns a vendor-neutral name, description, and JSON
input schema. `run_recalled_search_tool()` executes exactly that payload. Adapt only
the outer tool envelope at the SDK boundary; no provider SDK is required.

```python
from agentic_shopping_search_or_stop import (
  recalled_search_tool_schema,
  run_recalled_search_tool,
)

schema = recalled_search_tool_schema()

# OpenAI Chat Completions-style registration:
openai_tool = {
  "type": "function",
  "function": {
    "name": schema["name"],
    "description": schema["description"],
    "parameters": schema["input_schema"],
    "strict": True,
  },
}

# Anthropic Messages-style registration:
claude_tool = schema

# When either model emits decide_recalled_search arguments:
decision = run_recalled_search_tool(model_tool_arguments)
```

Treat the model as a caller, not as the decision implementation. Validate seller
identity and a calibrated same-product price sample before calling the tool, enforce
the actual tool permit separately, and never let model output authorize a purchase.

## Agent Skill

For a cross-agent procedure that registers and calls this runtime safely, install
`agent-shopping-search-or-stop` from this repository with:

```bash
npx skills add ahnafyy/autonomous-merchant-search-or-stop
```

The skill complements this package; this package remains the deterministic decision
implementation.

## Public API

- `ucp_replay_action` replays a fitted workload policy.

- `fixed_depth_action` compares the inspected count with an explicit cap.

- `RecalledSearchHook` - bind calibration samples and shadow prices once for a
  seller-tool loop.
- `pandora_decision` - calculate a decision directly from explicit inputs.
- `recalled_search_tool_schema` / `run_recalled_search_tool` - register and execute
  the portable `decide_recalled_search` model-tool contract.

## Operational boundaries

The fitted policy ships with state keys and no seller records. Your host must supply trustworthy
same-product calibration samples, enforce actual resource budgets, validate offers,
and remain the sole authority for merchant tools, credentials, and purchases.
