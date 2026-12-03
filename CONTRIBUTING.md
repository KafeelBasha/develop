# Contributing Guide

## Branch model

- **`main`** — production-ready; PR merges trigger `prod` target validation.
- **`develop`** — integration branch; PR merges trigger `dev` target validation.

**All** new work starts from `develop`:

```bash
git checkout develop
git pull origin develop
git checkout -b feat/my-feature
# … make changes, commit …
git push -u origin feat/my-feature
```

Create a PR to merge `feat/my-feature` → `develop`. After approval and green CI, merge (squash or standard, as agreed).  
When a release is ready, open a PR from `develop` → `main`.

## CI requirements

Every PR must pass:
- `ruff check .` and `ruff format --check .` (zero warnings)
- `pytest` (all tests green)
- `databricks bundle validate` with the appropriate target:
  - PRs to `develop` → validate `-t dev`
  - PRs to `main` → validate `-t prod`

Commits directly to `main` or `develop` without a PR are **forbidden** in production environments. This local scaffolding commits directly to `develop` for initial setup only.

## Code quality

- **Line length**: 100 (enforced by ruff)
- **Imports**: Use absolute imports for cross-package references; relative imports within a package are fine.
- **Type hints**: Required for all public functions and class methods.
- **Docstrings**: One-line or Google-style for public APIs.
- **Tests**: Place in a sibling `tests/` directory; aim for >80% coverage on `src/`.

## Shared packages

Changes to `packages/core_utils/` or any other monorepo-wide library require tests and may affect multiple projects. Run the full test suite before pushing.

## Databricks notebooks

Notebooks in `projects/*/notebooks/` should import from the companion `src/` package. Avoid embedding heavy logic in notebook cells; call functions defined in `src/` so they remain testable.
