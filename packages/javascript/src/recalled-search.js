import model from "./policy.json" with { type: "json" };

export {
  createRecalledSearchHook,
  decideRecalledSearch,
  recalledSearchToolSchema,
  runRecalledSearchTool,
} from "./index.js";

/** The host verifies that a permitted seller remains and the next call fits. */
export function fixedDepthAction({ inspected, depth, canInspect }) {
  if (!Number.isSafeInteger(inspected) || inspected < 0) {
    throw new RangeError("inspected must be a nonnegative safe integer");
  }
  if (!Number.isSafeInteger(depth) || depth < 1) {
    throw new RangeError("depth must be a positive safe integer");
  }
  if (typeof canInspect !== "boolean") throw new TypeError("canInspect must be boolean");
  return canInspect && inspected < depth ? "SEARCH" : "STOP";
}

const policies = new Map(Object.entries(model.scenarios).map(([id, rows]) =>
  [id, new Set(rows.map((row) => row.join(",")))],
));

/** Replay one frozen UCP decision from revealed prices only. */
export function ucpReplayAction({ scenario, inspected, sellers, firstMinor, bestMinor, canInspect }) {
  const states = policies.get(scenario);
  if (!states) throw new RangeError("unknown UCP scenario");
  for (const n of [inspected, sellers, firstMinor, bestMinor]) {
    if (!Number.isSafeInteger(n) || n < 1) throw new RangeError("positive safe integers required");
  }
  const depth = Math.min(sellers, model.limit);
  if (inspected > depth || bestMinor > firstMinor || (inspected === 1 && bestMinor !== firstMinor)) {
    throw new RangeError("inconsistent inspection history");
  }
  if (fixedDepthAction({ inspected, depth, canInspect }) === "STOP") return "STOP";
  const ratio = Number(BigInt(bestMinor) * 10000n / BigInt(firstMinor));
  const bucket = Math.floor(ratio / model.width) * model.width;
  const key = [inspected, sellers - inspected, depth - inspected, bucket].join(",");
  return states.has(key) ? "SEARCH" : "STOP";
}
export { liveDecision } from "./live.js";
