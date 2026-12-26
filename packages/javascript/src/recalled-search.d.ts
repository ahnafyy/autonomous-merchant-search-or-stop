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
