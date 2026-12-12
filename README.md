# Mermicorn Mega Boot

**Cherry-specific bootstrap runtime** — one command that scaffolds a compliant Mermicorn project.

## 1. What this project does
Generates project scaffolding, validation, templates, and setup so every new Mermicorn repository starts with the shared contract, folder structure, and quality gates.

## 2. Who it is for
Cherry and any operator building inside the Mermicorn Grove.

## 3. What exists today
An executable Python CLI validates the contract before filesystem writes, builds in a sibling staging directory and publishes a complete foundation only after validation. Generated projects contain their own working contract validator and fail-closed CI.

## 4. What is planned
Vertical-specific product templates and interactive setup are future work. A generated foundation is not a finished product.

## 5. What it does not claim
Does not replace domain judgment or production code. It only ensures structural compliance.

## 6. First proof artifact
A generated foundation that passes its real bundled validator; corrupting the contract causes a nonzero exit.

## 7. Shared Mermicorn services
This *is* the boot service. Consumed by every other repository.

## 8. Information that remains private
No secrets. Scaffold output never includes credentials.

---

## Full Constellation Library

### Identity & Command
| Repository | Link |
|------------|------|
| Profile | [cyber-lazer-mermicorn](https://github.com/cyber-lazer-mermicorn/cyber-lazer-mermicorn) |
| Grove | [mermicorn-grove](https://github.com/cyber-lazer-mermicorn/mermicorn-grove) |

### Shared AI Operating Core
| Repository | Link |
|------------|------|
| Mega Boot (this) | [mermicorn-mega-boot](https://github.com/cyber-lazer-mermicorn/mermicorn-mega-boot) |
| Memory | [mermicorn-memory](https://github.com/cyber-lazer-mermicorn/mermicorn-memory) |
| Token Saver | [mermicorn-token-saver](https://github.com/cyber-lazer-mermicorn/mermicorn-token-saver) |
| Graphic AI | [mermicorn-graphic-ai](https://github.com/cyber-lazer-mermicorn/mermicorn-graphic-ai) |
| Commerce AI | [mermicorn-commerce-ai](https://github.com/cyber-lazer-mermicorn/mermicorn-commerce-ai) |
| Private Ops | [mermicorn-private-ops](https://github.com/cyber-lazer-mermicorn/mermicorn-private-ops) |

### Commerce Ventures
| Repository | Link |
|------------|------|
| Ravewear Studio | [cherry-ravewear-studio](https://github.com/cyber-lazer-mermicorn/cherry-ravewear-studio) |
| Travel Deal Lab | [cherry-travel-deal-lab](https://github.com/cyber-lazer-mermicorn/cherry-travel-deal-lab) |
| Numismatic Auction Lab | [cherry-numismatic-auction-lab](https://github.com/cyber-lazer-mermicorn/cherry-numismatic-auction-lab) |
| Auto Matchmaker | [cherry-auto-matchmaker](https://github.com/cyber-lazer-mermicorn/cherry-auto-matchmaker) |

### Gaming & Community
| Repository | Link |
|------------|------|
| Rift Lab | [cherry-rift-lab](https://github.com/cyber-lazer-mermicorn/cherry-rift-lab) |
| Chance Game Lab | [cherry-chance-game-lab](https://github.com/cyber-lazer-mermicorn/cherry-chance-game-lab) |

### Career
| Repository | Link |
|------------|------|
| Operator Apprenticeship | [cherry-operator-apprenticeship](https://github.com/cyber-lazer-mermicorn/cherry-operator-apprenticeship) |

---
*Proprietary — see LICENSE and RIGHTS.md. © Cherry.*

## Run the actual generator

```sh
python -m pip install -e ".[dev]"
mermicorn-boot create demo-project --lane ai-core --purpose "Demonstrate a validated project foundation." --first-proof working-demo
mermicorn-boot validate demo-project
python demo-project/scripts/validate_contract.py
python -m pytest tests/ -v
```

Canonical Grove lanes are supported alongside legacy lane values. Invalid contracts and unsafe target names are rejected before publication; existing nonempty directories are preserved. The bundled validator is a snapshot of the generator's own validation implementation, not a substitute product test. No GitHub repository or deployment is created by the local scaffold command.
