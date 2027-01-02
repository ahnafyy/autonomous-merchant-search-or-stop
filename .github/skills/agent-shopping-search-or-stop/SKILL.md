---
name: agent-shopping-search-or-stop
description: "Use when an AI shopping agent must decide whether to inspect another merchant or stop with its best retained offer under explicit time, token, call, and money budgets."
---

# Agent Shopping: Search or Stop

Use this procedure after a host has revealed one or more offers for the same
product and can return to its best retained offer.

For live probability updates call live_decision in Python or liveDecision in
JavaScript after each seller response. Supply comparable completed historical
paths, the observed prefix, host permission and incremental cost. Never feed
the future prices of the current search into history. Return improvement odds,
conditional savings, expected net value and support. Explain a reversal after
removing the largest discount. Respect STOP. On ABSTAIN use the host's
predeclared fallback. Search permission never authorizes payment.

The decision tool below checks one additional inspection. To reproduce the
paper, use the separate `ucp_replay_action` or `ucpReplayAction` with its frozen
workload, seller count, inspection count, first price, best revealed price and
permission flag. For a separate fixed-depth comparison, use
`fixed_depth_action` or `fixedDepthAction` with an explicit cap and a host-verified
permit flag. Never let a comparison override a denied permit. The exploratory
two-seller result does not establish an optimal default for another workload.

## Required Host Inputs

Before making a decision, obtain:

- The best currently retained price in USD minor units.
- A same-product calibrated sample of plausible next-seller prices in USD minor
  units. Do not mix products, currencies, or unvalidated seller variants.
- The next inspection's declared resource use: `time_ms`, `tokens`, `api_calls`,
  and `api_cost_minor`.
- The remaining hard budget for those same resources and, when applicable,
  their shadow prices in USD minor units.

## Decision Procedure

1. Register the public `decide_recalled_search` tool schema from the Python or
   JavaScript runtime package.
2. Invoke the runtime with the required values. It returns `SEARCH` only when
   the inspection fits the hard budget and its expected retained-offer saving
   exceeds its declared inspection cost.
3. On `SEARCH`, reserve and enforce the actual tool permit before dispatching
   the next merchant tool. Reconcile recorded usage afterward.
4. On `STOP`, present the retained offer for a separate, user-authorized
   purchase decision.
5. Log the input, returned decision, and actual resource use so the host can
   audit the decision without treating it as a purchase authorization.

## Non-Negotiable Boundaries

- The model may request the decision tool but does not decide the formula,
  dispatch merchant tools, own credentials, or authorize a purchase.
- The host validates seller identity, same-product equivalence, currency,
  freshness, shipping, tax, and return terms.
- The frozen study evaluates replayed seller cards, not universal merchant
  coverage, checkout success, or deployment performance. Do not describe a
  runtime decision as a replicated empirical finding.
