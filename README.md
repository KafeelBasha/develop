# Monorepo — Databricks Asset Bundles + Streamlit

A production-ready monorepo for building **independent data applications**. Each app under `projects/` is a standalone Databricks Asset Bundle (DAB) paired with a Streamlit frontend, sharing tested Python logic and common utilities.

## Architecture principles

1. **One app = one project directory** — `projects/my_app/` contains DAB config, notebooks, shared `src/` logic, Streamlit UI, and tests.
2. **Shared foundation** — `packages/core_utils/` provides logging, helpers, and common patterns used by all projects.
3. **Databricks and Streamlit share code** — pure-Python business logic in `src/` is tested locally, packaged as a wheel, and imported by both Databricks jobs and the Streamlit app.
4. **Each app deploys independently** — separate Streamlit Cloud URLs, separate DAB bundle deployments, no coupling.

---

## Repository layout

```
.
├── packages/
│   └── core_utils/              # Monorepo-wide utilities (logging, config, etc.)
│       ├── core_utils/
│       ├── tests/
│       └── pyproject.toml
│
├── projects/
│   ├── _template/               # Blueprint for new apps (copy & rename this)
│   │   ├── databricks.yml       # DAB config (dev + prod targets)
│   │   ├── notebooks/           # Databricks notebooks
│   │   ├── src/
│   │   │   └── project_pkg/     # Pure-Python logic (testable, shared with Streamlit)
│   │   ├── app/
│   │   │   ├── .streamlit/config.toml
│   │   │   ├── streamlit_app.py
│   │   │   └── requirements.txt
│   │   └── tests/
│   │
│   ├── sales_dashboard/         # Example: a real app after copying _template
│   │   ├── databricks.yml       # name: sales_dashboard
│   │   ├── src/sales_pkg/
│   │   └── app/streamlit_app.py
│   │
│   └── inventory/               # Example: another independent app
│       └── ...
│
├── .github/workflows/
│   ├── ci.yml                   # Lint, test, bundle-validate on every PR
│   └── deploy.yml               # Auto-detects and validates apps on merge to main
│
├── pyproject.toml               # Root tool config (ruff, pytest)
├── .env.example
├── CONTRIBUTING.md
└── README.md
```

---

## Branch strategy

| Branch    | Purpose                                             |
|-----------|-----------------------------------------------------|
| `main`    | Production-ready; Streamlit Cloud deploys from here |
| `develop` | Integration branch; all feature PRs merge here      |

New work starts from `develop` as `feat/<app-name>-<scope>` (e.g. `feat/sales-etl`, `feat/inventory-ui`).

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full workflow.

---

## Quick start (local dev)

```bash
# 1. Clone and activate a virtual environment
git clone https://github.com/KafeelBasha/develop.git
cd develop
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate  # macOS / Linux

# 2. Install shared utilities
pip install -e packages/core_utils

# 3. Work on a specific project
cd projects/_template
pip install -e src/           # project_pkg (or your renamed package)
pip install -r app/requirements.txt

# 4. Run tests from monorepo root
cd ../..
pytest

# 5. Lint
ruff check .
ruff format --check .
```

---

## Creating a new application

Each new app is an independent copy of `_template/` with its own name, DAB config, and Streamlit Cloud deployment.

### Step 1 — Copy the template

```bash
git checkout develop
git pull origin develop
git checkout -b feat/my-app-setup

cp -r projects/_template projects/my_app
cd projects/my_app
```

### Step 2 — Rename everything

| File / directory | Action |
|---|---|
| `databricks.yml` | Change `name: template_project` → `name: my_app` |
| `src/project_pkg/` | Rename → `src/my_app_pkg/` |
| `src/pyproject.toml` | Change `name = "project_pkg"` → `name = "my_app_pkg"` |
| `notebooks/*.py` | Update `from project_pkg.transform import` → `from my_app_pkg.transform import` |

### Step 3 — Commit and merge

```bash
git add projects/my_app
git commit -m "feat: scaffold my_app project"
git push -u origin feat/my-app-setup
```

Open a PR to `develop`, merge after CI passes, then open a PR from `develop` → `main`.

### Step 4 — Register with Streamlit Cloud (one-time)

After merge to `main`, go to **[share.streamlit.io](https://share.streamlit.io)** → **New app**:

| Field | Value |
|---|---|
| Repository | `KafeelBasha/develop` |
| Branch | `main` |
| Main file path | `projects/my_app/app/streamlit_app.py` |

Streamlit Cloud auto-syncs from `main` — every future merge deploys automatically.

For `datawise_intern`, add `GOOGLE_API_KEY = "your-key"` under the app's **Settings → Secrets** in Streamlit Cloud. Google ADK expects `GOOGLE_API_KEY`; the app also accepts the older `GEMINI_API_KEY` secret name.

---

## Databricks deployment

```bash
cd projects/my_app

# Validate against dev
databricks bundle validate -t dev

# Deploy to dev
databricks bundle deploy -t dev

# Run the main job
databricks bundle run main_job -t dev
```

To enable CI validation, add GitHub secrets:
```
DATABRICKS_HOST    https://your-workspace.azuredatabricks.net
DATABRICKS_TOKEN   dapi...
```

The `bundle-validate` CI job activates automatically when both secrets exist.

---

## How CI/CD works

| Workflow | Trigger | Runs |
|---|---|---|
| `ci.yml` | Every PR to `develop` or `main` | ruff lint, pytest, `databricks bundle validate` (if secrets present) |
| `deploy.yml` | Push to `main` (after a merged PR) | Validates all `projects/*/app/streamlit_app.py` files install cleanly; Streamlit Cloud auto-deploys registered apps |

---

## Directory conventions

- **`packages/`** — shared libraries; install via `pip install -e packages/core_utils`
- **`projects/<app>/src/`** — app-specific business logic (testable, importable by notebooks and Streamlit)
- **`projects/<app>/app/`** — Streamlit UI; runs via `streamlit run app/streamlit_app.py`
- **`projects/<app>/notebooks/`** — Databricks notebooks; import from `src/<app>_pkg/`
- **`projects/<app>/tests/`** — pytest test cases for `src/`

Keep `src/` pure Python with no Databricks or Streamlit runtime dependencies so tests run locally without Spark or a web server.
