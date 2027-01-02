"""Stage an internal Track A draft using an explicit file list. No uploads or live calls."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

from paperkit.publication import render_bibliography
from scripts.verify_historical import derived_bytes

ROOT = Path(__file__).resolve().parents[1]


def read(root, name):
    return json.loads((root / name).read_text(encoding="utf-8"))


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def configuration(root=ROOT):
    spec = read(root, "research/track-a.json")
    settings = read(root, spec["audit"]["source"])
    manifest = read(root, "artifacts/manifest.json")
    checks = read(root, "artifacts/claim-results.json")["claims"]
    if (
        not manifest["all_executable_claims_passed"]
        or not checks
        or not all(row["passed"] is True for row in checks)
    ):
        raise ValueError("unresolved executable claims")
    if [r["id"] for r in checks] != manifest["claims"]:
        raise ValueError("claim list differs from manifest")
    for key in [
        "claim-results.json",
        "results.json",
        "tables/diagnostics.tex",
        "tables/references.bib",
    ]:
        if sha(root / "artifacts" / key) != manifest["files"][key]:
            raise ValueError("stale evidence")
    data = read(root, "artifacts/results.json")
    panel = data["ucp_direct_panels"]["pandora_replay"]
    if panel["observation_dates"] != settings["ucp_pandora_observation_dates"]:
        raise ValueError("replay dates differ")
    if panel["random_seed"] != settings["random_seed"]:
        raise ValueError("wrong order seed")
    if panel["held_out_product_count"] != data["identity_audit"]["screens"]["all"]["n"]:
        raise ValueError("audit and replay cohorts differ")
    sources = [
        "data/ucp/" + spec["audit"]["metadata"],
        "data/ucp/global-catalog-study-2026-09-18-deep.json",
        "data/ucp/panel-observation-quality.json",
        *[f"data/ucp/panel-observations-{day}.jsonl.gz" for day in panel["observation_dates"]],
        *[
            f"{folder}/{filename}"
            for folder, filenames in zip(
                spec["pilot"]["inputs"], spec["pilot"]["record_files"], strict=True
            )
            for filename in filenames
        ],
        *[f"{folder}/summary.json" for folder in spec["pilot"]["inputs"]],
    ]
    # Inline the parameters and replace internal cross-file pointers by logical keys.
    spec["audit"]["source"] = "historical_settings"
    settings["cost_rate_card"] = read(root, settings["cost_rate_card"])
    spec["historical_settings"] = settings
    spec["input_sha256"] = {p: sha(root / p) for p in sources}
    spec["reconstruction_checks"] = {
        "claims": [row["id"] for row in checks],
        "identity_audit": data["identity_audit"],
        "historical_calibration_groups": panel["calibration_product_count"],
        "historical_held_out_groups": panel["held_out_product_count"],
        "controls": panel["controls"],
        "continue_counts": [r["adaptive_continue_state_count"] for r in panel["cost_results"]],
    }
    return spec


def screen(text, root=ROOT):
    project = yaml.safe_load((root / "project.yml").read_text(encoding="utf-8"))
    forbidden = [a["name"] for a in project["authors"]]
    forbidden += [p for p in project["links"].values() if p]
    owner = project["links"]["repository"].split("github.com/", 1)[-1].split("/", 1)[0]
    forbidden += [owner, "github.com/", "/workspace/", "/Users/", "/home/", "file://"]
    lower = " ".join(text.lower().split())
    if any(x.lower() in lower for x in forbidden if x):
        raise ValueError("potential identifying text")
    if re.search(r"[\w.+-]+@[\w.-]+\.[a-z]{2,}", lower):
        raise ValueError("email in review materials")


def paper_check(path, root=ROOT):
    # Check text, common PDF metadata and embedded links. Visual review remains necessary.
    def extract(*args):
        return subprocess.run(args, check=True, text=True, capture_output=True).stdout

    info = extract("pdfinfo", str(path))
    if re.search(r"(?m)^Author:[ \t]*\S", info):
        raise ValueError("PDF author set")
    pages = re.search(r"(?m)^Pages:[ \t]*([0-9]+)[ \t]*$", info)
    if not pages or not 1 <= int(pages[1]) <= 40:
        raise ValueError("verify manuscript length against the 40-page limit")
    body = extract("pdftotext", str(path), "-")
    normalized = " ".join(body.split())
    if not all(term in normalized for term in ("AI assistance", "ChatGPT", "Codex")):
        raise ValueError("AI assistance statement missing or incomplete")
    if "Decision Sciences, Track A" not in body:
        raise ValueError("Track A marker missing")
    if "??" in body:
        raise ValueError("unresolved cross-reference")
    for part in [
        info,
        body,
        extract("pdfinfo", "-url", str(path)),
        extract("pdfinfo", "-meta", str(path)),
    ]:
        screen(part, root)


def check_references(root=ROOT):
    """Catch an old generated BibTeX file, empty authors and unresolved author-year labels."""
    bib = render_bibliography(root / "research/literature.yml")
    for path in ["artifacts/tables/references.bib", "paper/generated/references.bib"]:
        if (root / path).read_text() != bib:
            raise ValueError("stale reference file")
    aux = (root / "paper/anonymous.aux").read_text()
    bbl = (root / "paper/anonymous.bbl").read_text()
    keys = {key for line in re.findall(r"\\citation\{([^}]+)\}", aux) for key in line.split(",")}
    if not keys:
        raise ValueError("no citations in manuscript")
    for key in keys:
        entry = re.search(r"@\w+\{" + re.escape(key) + r",\n(.*?)\n\}", bib, re.S)
        if not entry or not all(
            re.search(r"^\s*" + field + r"\s*=\s*\{[^}]+", entry[1], re.M)
            for field in ("author", "title", "year", "pages")
        ):
            raise ValueError("incomplete citation " + key)
        label = re.search(r"\\bibitem\[([^\]]*)\]\{" + re.escape(key) + r"\}", bbl)
        if not label or not re.search(r"\(\d{4}[a-z]?\)", label[1]):
            raise ValueError("missing author-year label " + key)
    return bib


def stage(folder, root=ROOT):
    if folder.exists():
        raise FileExistsError("supply a new private staging directory")
    spec = configuration(root)
    reasoning = read(root, "research/track-a-reasoning.json")
    bib = check_references(root)
    if any("{" + ref["source"] + "," not in bib for ref in reasoning["intellectual_context"]):
        raise ValueError("positioning source absent from bibliography")
    note = (root / "docs/track-a-artifact-note.md").read_text()
    if r"\n" in note:
        raise ValueError("escaped line break in artifact note")
    if not 300 <= len(note.split()) <= 500:
        raise ValueError("artifact note outside 300-500 words")
    pdf = root / "paper/anonymous.pdf"
    paper_check(pdf, root)
    derived = derived_bytes(spec, root)
    spec["historical_replication"]["derived_check"]["sha256"] = hashlib.sha256(derived).hexdigest()
    # Keep the supplementary decision rows in the private staging area only.
    # Import directly from the checkout in the manuscript job.
    sys.path.insert(0, str(root / "packages/python/src"))
    from scripts.live_replay import historical, observations

    decisions = [
        [d["signal"], d["probability"], d["expected_saving_minor"], gain]
        for _, d, gain in observations(historical()["ucp_reference_checked"])
    ]
    paid = read(root, "research/us-wait-replay.json")["scenarios"]["paid2"]
    bundle = {
        "quote_check.py": (root / "scripts/quote_check.py").read_text(),
        "quote_counts.json": (root / "scripts/quote_counts.json").read_text(),
        "verify_quote_comparison.py": (
            root / "scripts/verify_quote_comparison.py"
        ).read_text(),
        "quote-comparison.json": (root / "research/quote-comparison.json").read_text(),
        "schedule.json": json.dumps({
            "serial": paid["incremental_cents"][:3],
            "parallel": paid["parallel_total_cents"][3],
        }),
        "decisions.json": json.dumps(decisions),
        "live-replay.json": (root / "research/live-replay.json").read_text(),
        "live-forecast-audit.json": (root / "research/live-forecast-audit.json").read_text(),
        "model-cost-replay.csv": (root / "research/model-cost-replay.csv").read_text(),
        "verify_live.py": (root / "scripts/verify_live.py").read_text(),
        "live.py": (
            root / "packages/python/src/agentic_shopping_search_or_stop/live.py"
        ).read_text(),
        "derived.json": derived.decode("ascii"),
        "study.json": json.dumps(spec, indent=2, sort_keys=True) + "\n",
        "reasoning.json": json.dumps(reasoning, indent=2, sort_keys=True) + "\n",
        "artifact-note.md": note,
        "verify_historical.py": (root / "scripts/verify_historical.py").read_text("utf-8"),
    }
    for item in bundle.values():
        screen(item, root)
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    for filename, content in bundle.items():
        (folder / filename).write_text(content, encoding="utf-8")
    (folder / "manuscript.pdf").write_bytes(pdf.read_bytes())
    # Exercise the same files a reviewer would receive, outside the source tree.
    subprocess.run(
        [sys.executable, "-I", "verify_historical.py", "study.json"],
        cwd=folder,
        check=True,
    )
    subprocess.run([sys.executable, "-I", "verify_live.py"], cwd=folder, check=True)
    subprocess.run([sys.executable, "-I", "quote_check.py"], cwd=folder, check=True)
    subprocess.run(
        [
            sys.executable,
            "-I",
            "verify_quote_comparison.py",
            "--expected",
            "quote-comparison.json",
            "--runner",
            "quote_check.py",
        ],
        cwd=folder,
        check=True,
    )
    return {p.name: sha(p) for p in sorted(folder.iterdir())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    print(json.dumps(stage(parser.parse_args().out), indent=2))
    print("Internal draft only. Rights, data access, visual anonymity and author approval pending.")
