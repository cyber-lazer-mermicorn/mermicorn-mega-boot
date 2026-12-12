# Status

**State:** BUILDING — executable foundation generator  
**Last updated:** 2026-12-12

## Working behavior

- CLI create and validate commands; real schema validation, safe YAML serialization, preflight and staged publication.
- Canonical Grove lane/status values plus compatible legacy values.
- Each scaffold includes the actual contract validation implementation and a CI workflow that fails on invalid contracts.
- Regression coverage for unsafe targets, invalid contract rollback, punctuation, Unicode, large inputs and concurrent creation; no literal-only placeholder tests.
- Proprietary rights posture unchanged.

## Remaining work

- Vertical-specific templates, interactive setup and live integration with shared services.
- Product behavior and deployment verification are separate from structural validation.

## Quality gate

Run `python -m pytest tests/ -v`; verify generated projects with `python scripts/validate_contract.py` inside their root. Existing repositories require their own runtime and capability audits.
