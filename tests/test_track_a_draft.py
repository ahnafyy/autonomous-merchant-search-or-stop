import json
from pathlib import Path

import pytest

from scripts import track_a_draft as draft


def test_disclosure_and_identity_checks():
    draft.screen("Anonymous manuscript for Decision Sciences, Track A")
    for value in ["author@example.org", "https://github.com/example/repo", "file:///Users/test"]:
        with pytest.raises(ValueError):
            draft.screen(value)


def test_staging_rejects_overwrites(tmp_path):
    with pytest.raises(FileExistsError):
        draft.stage(tmp_path)


def test_configuration_separates_exploration_and_proposed_study():
    c = json.loads(Path("research/track-a.json").read_text())
    assert c["prospective"]["status"] == "unfrozen"
    assert len(c["questions"]) == 5
    assert c["execution"]["prompts"] is None
    assert c["pilot"]["run_count"] == 6
    assert len(c["pilot"]["inputs"]) == 6
    assert len(Path("docs/track-a-artifact-note.md").read_text().split()) in range(300, 501)


def test_missing_author_year_labels_fail(tmp_path, monkeypatch):
    for path in ("artifacts/tables", "paper/generated"):
        (tmp_path / path).mkdir(parents=True, exist_ok=True)
        (tmp_path / path / "references.bib").write_text("@misc{x,\n  title = {T}\n}\n")
    monkeypatch.setattr(
        draft,
        "render_bibliography",
        lambda _: (tmp_path / "artifacts/tables/references.bib").read_text(),
    )
    (tmp_path / "paper/anonymous.aux").write_text("\\citation{x}\n")
    (tmp_path / "paper/anonymous.bbl").write_text("\\bibitem[x()]{x}\n")
    with pytest.raises(ValueError, match="incomplete citation"):
        draft.check_references(tmp_path)


def test_one_remaining_estimation_error_identity():
    from itertools import product

    # Equal-probability histories. Use sums in cents to avoid roundoff.
    for values in product((-5, 0, 5), repeat=3):
        gross = min(sum(max(x, 0) for x in values), sum(max(-x, 0) for x in values))
        for estimates in product((-7, 0, 2), repeat=3):
            pairs = list(zip(values, estimates, strict=True))
            gain = sum(x for x, y in pairs if y > 0) - max(sum(values), 0)
            regret = sum(abs(x) for x, y in pairs if (x > 0) != (y > 0))
            assert gain == gross - regret
            assert regret <= sum(abs(x - y) for x, y in pairs)


def test_anonymous_length_and_ai_disclosure(monkeypatch):
    from types import SimpleNamespace

    info = "Pages:         40\n"
    body = "Decision Sciences, Track A\nAI assistance\nChatGPT and Codex"

    def extract(args, **kwargs):
        return SimpleNamespace(stdout=body if args[0] == "pdftotext" else info)

    monkeypatch.setattr(draft.subprocess, "run", extract)
    draft.paper_check("anonymous.pdf")
    info = "Pages: 41\n"
    with pytest.raises(ValueError, match="40-page"):
        draft.paper_check("anonymous.pdf")
    info = "Pages: 15\n"
    body = "Decision Sciences, Track A"
    with pytest.raises(ValueError, match="AI assistance"):
        draft.paper_check("anonymous.pdf")
