"""Tests of the installed command and actual contract validation."""
from importlib.metadata import version

import yaml
from click.testing import CliRunner

from mermicorn_boot import __version__
from mermicorn_boot.cli import main
from mermicorn_boot.validate import validate


class TestCore:
    def test_import(self):
        result = CliRunner().invoke(main, ["--version"])
        assert result.exit_code == 0, result.output
        assert __version__ == version("mermicorn-boot")
        assert __version__ in result.output

    def test_basic_functionality(self, tmp_path):
        result = CliRunner().invoke(main, [
            "create", "real-project", "--lane", "commerce",
            "--display-name", "Real Project", "--visibility", "private",
            "--purpose", "Generate a real complete repository.",
            "--first-proof", "real-proof", "--path", str(tmp_path),
        ])
        assert result.exit_code == 0, result.output
        root = tmp_path / "real-project"
        contract = yaml.safe_load((root / "mermicorn.repo.yaml").read_text())
        assert contract["visibility"] == "private"
        assert contract["id"] == "real-project"
        assert validate(root, expect_id="real-project").ok
        result = CliRunner().invoke(main, ["validate", str(root)])
        assert result.exit_code == 0, result.output
        assert "Validation: OK" in result.output

    def test_empty_state(self, tmp_path):
        result = validate(tmp_path)
        assert not result.ok
        assert any("mermicorn.repo.yaml" in error for error in result.errors)
        result = CliRunner().invoke(main, ["validate", str(tmp_path)])
        assert result.exit_code != 0
        assert "Validation: OK" not in result.output
