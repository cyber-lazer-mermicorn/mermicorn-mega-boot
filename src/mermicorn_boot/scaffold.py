"""Scaffold a compliant Mermicorn repository on disk."""

from __future__ import annotations

from pathlib import Path
import re
import tempfile

import yaml
from jsonschema import Draft202012Validator

from mermicorn_boot import templates
from mermicorn_boot.schema import REPO_SCHEMA, REQUIRED_DIRS
from mermicorn_boot.validate import validate


def scaffold(
    target: Path,
    *,
    repo_id: str,
    display_name: str,
    lane: str,
    visibility: str = "public",
    purpose_problem: str,
    first_proof: str,
) -> list[Path]:
    """Validate first, stage in a sibling directory, then publish the complete project."""
    if not re.fullmatch(REPO_SCHEMA["properties"]["id"]["pattern"], repo_id):
        raise ValueError("Invalid repository slug")
    contract = templates.repo_yaml(
        repo_id, display_name, lane, visibility, purpose_problem, first_proof
    )
    errors = list(Draft202012Validator(REPO_SCHEMA).iter_errors(yaml.safe_load(contract)))
    if errors:
        raise ValueError("; ".join(error.message for error in errors))
    if target.is_symlink():
        raise ValueError("Target must not be a symlink")
    target = target.resolve()
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        raise FileExistsError(f"Target is not an empty directory: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".mermicorn-stage-", dir=target.parent) as tmp:
        stage = Path(tmp) / repo_id
        stage.mkdir()
        written = _write_project(
            stage, repo_id=repo_id, display_name=display_name, lane=lane,
            visibility=visibility, purpose_problem=purpose_problem, first_proof=first_proof,
        )
        result = validate(stage, expect_id=repo_id)
        if not result.ok:
            raise ValueError("; ".join(result.errors))
        if target.is_symlink() or (target.exists() and
                                   (not target.is_dir() or any(target.iterdir()))):
            raise FileExistsError(f"Target changed during scaffold: {target}")
        # Same-filesystem publication: the OS refuses to replace a nonempty directory.
        stage.rename(target)
        return [target / path.relative_to(stage) for path in written]


def _write_project(
    target: Path,
    *,
    repo_id: str,
    display_name: str,
    lane: str,
    visibility: str,
    purpose_problem: str,
    first_proof: str,
) -> list[Path]:
    written: list[Path] = []

    files: dict[str, str] = {
        "README.md": templates.readme(display_name, purpose_problem, first_proof, lane),
        "STATUS.md": templates.status(),
        "ROADMAP.md": templates.roadmap(first_proof),
        "ARCHITECTURE.md": templates.architecture(),
        "SECURITY.md": templates.security(),
        "CONTRIBUTING.md": templates.contributing(),
        "CHANGELOG.md": templates.changelog(),
        "agents.md": templates.agents(),
        "goals.md": templates.goals(first_proof),
        "quality.md": templates.quality(),
        "strategy.md": templates.strategy(),
        "RIGHTS.md": templates.rights(),
        "LICENSE": templates.proprietary_license_notice(),
        "mermicorn.repo.yaml": templates.repo_yaml(
            repo_id, display_name, lane, visibility, purpose_problem, first_proof
        ),
        ".gitignore": templates.gitignore(),
    }

    for name, content in files.items():
        path = target / name
        path.write_text(content, encoding="utf-8")
        written.append(path)

    for dirname in REQUIRED_DIRS:
        d = target / dirname
        d.mkdir(parents=True, exist_ok=True)
        keep = d / ".gitkeep"
        keep.write_text("", encoding="utf-8")
        written.append(keep)

    # Ship the same executable validator and schema with each project so CI
    # cannot fall back to parsing YAML without verifying its contract.
    scripts = target / "scripts"
    package = scripts / "mermicorn_boot"
    package.mkdir(parents=True)
    for name in ("__init__.py", "schema.py", "validate.py"):
        output = package / name
        output.write_bytes(Path(__file__).with_name(name).read_bytes())
        written.append(output)
    runner = scripts / "validate_contract.py"
    runner.write_text(_validator_entrypoint(), encoding="utf-8")
    written.append(runner)

    workflows = target / ".github" / "workflows"
    workflows.mkdir(parents=True, exist_ok=True)
    wf = workflows / "mermicorn-validate.yml"
    wf.write_text(_validate_workflow(), encoding="utf-8")
    written.append(wf)

    issue_dir = target / ".github" / "ISSUE_TEMPLATE"
    issue_dir.mkdir(parents=True, exist_ok=True)
    issue = issue_dir / "task.md"
    issue.write_text(
        "---\nname: Task\nabout: Track work in this Mermicorn repository\n---\n\n## Goal\n\n## Definition of done\n\n",
        encoding="utf-8",
    )
    written.append(issue)

    return written


def _validator_entrypoint() -> str:
    return """from pathlib import Path
import sys

from mermicorn_boot.validate import validate

if __name__ == "__main__":
    result = validate(Path(__file__).resolve().parents[1])
    for warning in result.warnings:
        print(f"warning: {warning}", file=sys.stderr)
    for error in result.errors:
        print(f"error: {error}", file=sys.stderr)
    if result.ok:
        print("Validation: OK")
    raise SystemExit(0 if result.ok else 1)
"""


def _validate_workflow() -> str:
    return """name: mermicorn-validate

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install validator dependencies
        run: python -m pip install PyYAML==6.0.2 jsonschema==4.23.0
      - name: Validate contract
        run: python scripts/validate_contract.py
"""
