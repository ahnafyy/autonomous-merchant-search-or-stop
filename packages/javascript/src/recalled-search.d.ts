export {
  createRecalledSearchHook,
  decideRecalledSearch,
  recalledSearchToolSchema,
  runRecalledSearchTool,
} from "./index.js";

export type {
  RecalledSearchDecision,
  RecalledSearchDecisionInput,
  RecalledSearchHookInput,
  RecalledSearchResources,
  RecalledSearchToolSchema,
} from "./index.js";

/** Compare against an explicit cap after checking feasibility and permission. */
export declare function fixedDepthAction(input: {
  inspected: number;
  depth: number;
  canInspect: boolean;
}): "SEARCH" | "STOP";

/** Use the UCP calibration for a declared workload, with a host-checked permit. */
export declare function ucpReplayAction(input: {
  scenario: string;
  inspected: number;
  sellers: number;
  firstMinor: number;
  bestMinor: number;
  canInspect: boolean;
}): "SEARCH" | "STOP";

/** One-step conditional estimate. Amounts in minor units, variance in squared minor units. */
export function liveDecision(input: {
  quotes: readonly number[];
  history: readonly (readonly number[])[];
  costMinor: number;
  canInspect: boolean;
  minSamples?: number;
}): {
  action: "SEARCH" | "STOP" | "ABSTAIN";
  signal: "first" | "lower" | "tie" | "higher";
  samples: number;
  improvements: number;
  best_minor: number;
  probability: number | null;
  conditional_saving_minor: number | null;
  variance_minor2: number | null;
  expected_saving_minor: number | null;
  net_minor: number | null;\n  incremental_cost_minor: number;
  net_without_largest_minor: number | null;
};
