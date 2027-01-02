// Comparable, previously completed paths only. The host owns the budget and all I/O.
function prices(xs) {
  if (!Array.isArray(xs) || !xs.length) throw new RangeError("empty price sequence");
  for (const x of xs) {
    if (!Number.isSafeInteger(x) || x <= 0) throw new RangeError("invalid price");
  }
}
function signalAt(xs, n) {
  if (n === 1) return "first";
  let prior = xs[0];
  for (let i = 1; i < n - 1; i++) prior = Math.min(prior, xs[i]);
  return xs[n - 1] < prior ? "lower" : xs[n - 1] === prior ? "tie" : "higher";
}

export function liveDecision({ quotes, history, costMinor, canInspect, minSamples = 1 }) {
  prices(quotes);
  if (typeof canInspect !== "boolean" || !Number.isSafeInteger(minSamples) || minSamples < 1)
    throw new RangeError("invalid permit or minimum support");
  if (!Number.isFinite(costMinor) || costMinor < 0 || costMinor > Number.MAX_SAFE_INTEGER)
    throw new RangeError("invalid incremental cost");
  if (!Array.isArray(history)) throw new TypeError("expected historical paths");
  const n = quotes.length, signal = signalAt(quotes, n);
  const best = quotes.reduce((a, b) => Math.min(a, b));
  let samples = 0, improvements = 0, total = 0, largest = 0, mean = 0, m2 = 0;
  for (const path of history) {
    prices(path);
    if (path.length <= n || signalAt(path, n) !== signal) continue;
    const price = quotes[0] * (path[n] / path[0]);
    const delta = price - mean;
    mean += delta / ++samples;
    m2 += delta * (price - mean);
    // Cross multiply to prevent a rounded ratio from turning a tie into a win.
    const left = best * path[0], right = quotes[0] * path[n];
    const diff = Number.isSafeInteger(left) && Number.isSafeInteger(right)
      ? left - right
      : Number(BigInt(best) * BigInt(path[0]) - BigInt(quotes[0]) * BigInt(path[n]));
    const gain = Math.max(0, diff) / path[0];
    if (gain > 0) improvements++;
    total += gain;
    largest = Math.max(largest, gain);
  }
  const expected = samples ? total / samples : null;
  const net = samples ? expected - costMinor : null;
  let action = "STOP";
  if (canInspect) {
    if (samples < minSamples) action = "ABSTAIN";
    else if (net > 1e-12 * Math.max(1, best, costMinor)) action = "SEARCH";
  }
  return {
    action, signal, samples, improvements, best_minor: best,
    probability: samples ? improvements / samples : null,
    conditional_saving_minor: improvements ? total / improvements : null,
    variance_minor2: samples ? Math.max(0, m2 / samples) : null,
    expected_saving_minor: expected, net_minor: net, incremental_cost_minor: costMinor,
    net_without_largest_minor: samples > 1 ? (total - largest) / (samples - 1) - costMinor : null,
  };
}
