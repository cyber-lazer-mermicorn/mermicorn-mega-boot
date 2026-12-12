"""Regression proofs against the actual generator and its shipped validator."""
import subprocess
import sys

import pytest
import yaml

from click.testing import CliRunner
from mermicorn_boot.cli import main
from mermicorn_boot.scaffold import scaffold
from mermicorn_boot.validate import validate


def build(target, **overrides):
    options = dict(repo_id="sample-app", display_name="Sample: App #1",
                   lane="ai-core", visibility="private",
                   purpose_problem="Handle real inputs: preserve # punctuation.",
                   first_proof="working artifact")
    options.update(overrides)
    return scaffold(target, **options)


def test_canonical_lane_and_yaml_roundtrip(tmp_path):
    target = tmp_path / "sample-app"
    build(target)
    contract = yaml.safe_load((target / "mermicorn.repo.yaml").read_text())
    assert contract["display_name"] == "Sample: App #1"
    assert contract["purpose"]["problem"] == "Handle real inputs: preserve # punctuation."
    assert contract["lane"] == "ai-core"
    assert validate(target, expect_id="sample-app").ok


def test_invalid_contract_never_leaves_partial_project(tmp_path):
    target = tmp_path / "sample-app"
    with pytest.raises(ValueError):
        build(target, lane="not-a-lane", display_name="Example")
    assert not target.exists()


def test_cli_rejects_path_escape_without_writing(tmp_path):
    base = tmp_path / "allowed"
    base.mkdir()
    result = CliRunner().invoke(main, ["create", "../escaped", "--lane", "core",
        "--purpose", "A valid purpose statement", "--first-proof", "proof",
        "--path", str(base)])
    assert result.exit_code != 0
    assert not (tmp_path / "escaped").exists()
    assert not list(base.iterdir())


def test_generated_ci_runs_a_real_validator(tmp_path):
    target = tmp_path / "sample-app"
    build(target, lane="core", display_name="Sample App", purpose_problem="A valid purpose statement")
    runner = target / "scripts" / "validate_contract.py"
    assert runner.is_file()
    cmd = [sys.executable, str(runner)]
    assert subprocess.run(cmd, cwd=target).returncode == 0
    workflow = (target / ".github/workflows/mermicorn-validate.yml").read_text()
    assert "python scripts/validate_contract.py" in workflow
    assert "|| pip" not in workflow
    (target / "mermicorn.repo.yaml").write_text("id: sample-app\n")
    assert subprocess.run(cmd, cwd=target).returncode != 0


def test_existing_nonempty_directory_is_untouched(tmp_path):
    target = tmp_path / "sample-app"
    target.mkdir()
    existing = target / "keep.txt"
    existing.write_text("keep")
    with pytest.raises(FileExistsError):
        build(target, lane="core")
    assert list(target.iterdir()) == [existing]
    assert existing.read_text() == "keep"


def test_target_symlink_is_rejected(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    target = tmp_path / "sample-app"
    target.symlink_to(outside, target_is_directory=True)
    with pytest.raises((FileExistsError, ValueError)):
        build(target, lane="core", display_name="Sample", purpose_problem="A valid purpose statement")
    assert not list(outside.iterdir())
