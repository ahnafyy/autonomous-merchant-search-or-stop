import assert from "node:assert/strict";
import test from "node:test";
import { fixedDepthAction, ucpReplayAction } from "agentic-shopping-search-or-stop";

test("the cap never overrides a denied inspection", () => {
  for (const [inspected, canInspect, action] of [
    [0, true, "SEARCH"], [1, true, "SEARCH"], [2, true, "STOP"],
    [3, true, "STOP"], [1, false, "STOP"],
  ]) assert.equal(fixedDepthAction({ inspected, depth: 2, canInspect }), action);
});

test("invalid inputs cannot enable an inspection", () => {
  for (const [inspected, depth, canInspect] of [
    [-1, 2, true], [true, 2, true], [1, 0, true], [1, 2, 1], [1, 2 ** 53, true],
  ]) assert.throws(() => fixedDepthAction({ inspected, depth, canInspect }));
});

test("the replay uses the selected workload and honors a denied permit", () => {
  const state = { inspected: 2, sellers: 5, firstMinor: 10000, bestMinor: 10000 };
  for (const [scenario, canInspect, expected] of [
    ["catalog_expansion", true, "SEARCH"],
    ["long_horizon_research_5m", true, "STOP"],
    ["catalog_expansion", false, "STOP"],
  ]) assert.equal(ucpReplayAction({ ...state, scenario, canInspect }), expected);
  assert.throws(() => ucpReplayAction({ ...state, scenario: "unknown", canInspect: true }));
});
