import assert from "node:assert/strict";
import test from "node:test";
import {liveDecision} from "agentic-shopping-search-or-stop";
const input = {quotes:[10000,10000], history:[[10000,10000,7000],
  ...Array(99).fill([10000,10000,10000]), [10000,9000,9200]],costMinor:10,canInspect:true};
const run = changes => liveDecision({...input,...changes});
test("rare improvement, net value, sensitivity and variance",()=>{
  const d=run({});
  assert.equal(d.action,"SEARCH");
  assert.equal(d.probability,.01);
  assert.equal(d.conditional_saving_minor,3000);
  assert.equal(d.net_minor,20);\n  assert.equal(d.incremental_cost_minor,10);
  assert.equal(d.net_without_largest_minor,-10);
  assert.ok(Math.abs(d.variance_minor2-89100)<1e-6);
  assert.equal(run({costMinor:30}).action,"STOP");
  assert.equal(run({canInspect:false}).action,"STOP");
});
test("update on reveal, conditional support and hard limits",()=>{
  assert.equal(run({quotes:[5000,5000]}).expected_saving_minor,15);
  assert.equal(run({quotes:[10000,9000]}).action,"STOP");
  assert.equal(run({quotes:[10000,9000],minSamples:2}).action,"ABSTAIN");
  assert.equal(run({quotes:[10000,11000]}).probability,null);
  for(const quotes of [[],[true],[0],[100,-1],[1.1]]) assert.throws(()=>run({quotes}));
});
test("scaled ties stay ties even if the floating point ratio rounds down", () => {
  for (const scale of [1, 1e9]) {
    const a = 1029 * scale, b = 963 * scale;
    const d = run({quotes:[a,b], history:[[a,b,b]], costMinor:0});
    assert.equal(d.probability, 0);
    assert.equal(d.expected_saving_minor, 0);
  }
});
