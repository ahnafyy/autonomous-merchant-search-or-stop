# arXiv v0.1 Preparation Record

## Scope

The draft of *When Should a Shopping Agent Stop Searching?* reports the UCP
replay on 1,381 held-out SKU clusters. Adaptive search improves normalized cost
over exhaustive search under the three declared workloads. The lowest workload
reverses that ranking in mean dollars. All normalized intervals against the
calibrated two-seller cap include zero. The cap comparison is exploratory.

The Shopify replay has 16 held-out title clusters after a revised match rule.
Only the highest-cost normalized interval favors adaptive stopping over exhaustive
search. Keep the sources separate. Neither establishes checkout savings.
See the [four executable claims](../research/claims.yml) and
[generated comparison table](../paper/generated/controls.tex).

This is a preparation record. Submission and acceptance remain unconfirmed.

## Release Checks

Choose and record a collection cutoff before creating the arXiv source archive. Run
these from the repository root against that frozen, validated working tree:

```bash
.venv/bin/python -m paperkit.cli build
.venv/bin/python scripts/sync_readmes.py --check
.venv/bin/python -m paperkit.cli validate --release
.venv/bin/python -m paperkit.cli build-paper
```

The resulting PDF is `dist/paper.pdf`. The source archive must include the manuscript
sources, generated `paper/generated/` inputs, and the generated bibliography, but not
local virtual environments, output PDFs, credentials, or live collection outputs that
are still running. Raw ongoing collection data remains in the repository unless it is
deliberately evaluated and registered for a later release.

## Manual arXiv Submission

1. Create the source archive from the validated working tree.
2. Upload it through the author's arXiv account under the category recorded in
   `project.yml`.
3. Confirm that arXiv's compilation preview matches `dist/paper.pdf` and that all
   citations and tables render.
4. Record the arXiv identifier and submission date in a follow-up release commit only
   after arXiv assigns them.

## Future Conference Revisions

Before revising for a conference, regenerate and evaluate the accumulated daily panel
series. Add only analyses with registered claims and executable evaluators; do not
retrofit results into the v0.1 preprint.