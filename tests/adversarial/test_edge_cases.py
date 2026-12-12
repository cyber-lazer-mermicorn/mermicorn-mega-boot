"""Exercise actual filesystem transactions and schema serialization."""
from concurrent.futures import ThreadPoolExecutor

import pytest
import yaml

from mermicorn_boot.scaffold import scaffold
from mermicorn_boot.validate import validate


def create(target, purpose="A real and verifiable product purpose.", display="Project"):
    return scaffold(target, repo_id="project-test", display_name=display,
                    lane="ai-core", purpose_problem=purpose, first_proof="proof-artifact")


class TestAdversarial:
    def test_empty_input(self, tmp_path):
        target = tmp_path / "project-test"
        with pytest.raises(ValueError):
            create(target, purpose="")
        assert not target.exists()
        assert not list(tmp_path.iterdir())

    def test_large_input(self, tmp_path):
        target = tmp_path / "project-test"
        large = "x" * 1000000
        create(target, purpose=large)
        contract = yaml.safe_load((target / "mermicorn.repo.yaml").read_text())
        assert contract["purpose"]["problem"] == large
        assert validate(target).ok

    def test_unicode_input(self, tmp_path):
        target = tmp_path / "project-test"
        label = "こんにちは 🌸 ★ ♠"
        purpose = "Hawaiʻi: " + label + " # preserved"
        create(target, purpose=purpose, display=label)
        contract = yaml.safe_load((target / "mermicorn.repo.yaml").read_text())
        assert contract["display_name"] == label
        assert contract["purpose"]["problem"] == purpose
        assert validate(target).ok

    def test_concurrent_access(self, tmp_path):
        target = tmp_path / "project-test"

        def attempt(i):
            try:
                create(target, display=f"Concurrent project {i}")
                return "created"
            except (FileExistsError, OSError):
                return "exists"

        with ThreadPoolExecutor(max_workers=8) as pool:
            outcomes = list(pool.map(attempt, range(8)))
        assert outcomes.count("created") == 1
        assert outcomes.count("exists") == 7
        assert validate(target, expect_id="project-test").ok
        assert not list(tmp_path.glob(".mermicorn-stage-*"))
