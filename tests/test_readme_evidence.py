import subprocess
import sys
from pathlib import Path


def test_documented_results_match_generated_evidence():
    root = Path(__file__).resolve().parents[1]
    subprocess.run([sys.executable, "scripts/sync_readmes.py", "--check"], cwd=root, check=True)


def test_packaged_models_match():
    root = Path(__file__).resolve().parents[1]
    python = root / "packages/python/src/agentic_shopping_search_or_stop/policy.json"
    javascript = root / "packages/javascript/src/policy.json"
    assert python.read_bytes() == javascript.read_bytes()
