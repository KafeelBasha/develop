# Contributing Guide

## Branch model

| Branch | Purpose |
|---|---|
| `main` | Production. Streamlit Cloud deploys from here. Never commit directly. |
| `develop` | Integration. All feature PRs merge here. |
| `feat/<app>-<scope>` | Your working branch. Always cut from `develop`. |

---

## Starting new work

```bash
git checkout develop
git pull origin develop
git checkout -b feat/my-app-scope
```

Examples:
- `feat/sales-etl` — ETL logic for the sales app
- `feat/inventory-ui` — Streamlit UI for inventory
- `feat/core-logging` — update to shared core_utils

---

## Full lifecycle for a new application

### 1. Create the project

```bash
cp -r projects/_template projects/my_app
```

### 2. Rename internals

| What | From | To |
|---|---|---|
| Bundle name | `databricks.yml` → `name: template_project` | `name: my_app` |
| Package dir | `src/project_pkg/` | `src/my_app_pkg/` |
| Package name | `src/pyproject.toml` → `name = "project_pkg"` | `name = "my_app_pkg"` |
| Notebook import | `from project_pkg.` | `from my_app_pkg.` |

### 3. Add pytest testpaths

In root `pyproject.toml`, add your project's test path:

```toml
[tool.pytest.ini_options]
testpaths = [
  "projects/_template/tests",
  "projects/my_app/tests",       # ← add this
  "packages/core_utils/tests",
]
```

### 4. Register with Streamlit Cloud (one-time, after merge to main)

Go to **[share.streamlit.io](https://share.streamlit.io)** → New app:

| Field | Value |
|---|---|
| Repository | `KafeelBasha/develop` |
| Branch | `main` |
| Main file path | `projects/my_app/app/streamlit_app.py` |

Each project gets a separate URL. Existing apps are never affected.

---

## PR rules

- `feat/*` → `develop`: always via PR; requires CI green (lint + pytest + bundle-validate if secrets present)
- `develop` → `main`: always via PR; triggers Streamlit Cloud auto-deploy on merge
- Direct commits to `main` or `develop` are forbidden after initial setup

---

## CI requirements

Every PR must pass:

| Check | Tool | Failure blocks merge |
|---|---|---|
| Lint | `ruff check .` | Yes |
| Format | `ruff format --check .` | Yes |
| Tests | `pytest` | Yes |
| Bundle validate | `databricks bundle validate` | Only if `DATABRICKS_HOST` secret is set |

---

## Code quality standards

- **Line length**: 100 characters (ruff enforced)
- **Type hints**: required on all public functions
- **Docstrings**: Google-style for public APIs
- **Tests**: place in `projects/<app>/tests/`; aim for >80% coverage on `src/`
- **Imports**: absolute for cross-package references; relative within a package

---

## Shared packages

Changes to `packages/core_utils/` affect every project in the monorepo. Any change there must:
1. Include updated tests in `packages/core_utils/tests/`
2. Pass the full test suite (`pytest`) before pushing
3. Bump the version in `packages/core_utils/pyproject.toml` following semver

---

## Databricks notebooks

Notebooks in `projects/*/notebooks/` must import logic from `src/`, not define it inline:

```python
# ✅ correct
from my_app_pkg.transform import run_transform

result = run_transform(spark)


# ❌ avoid
def transform(df):  # logic defined in notebook cannot be unit-tested
    ...
```
