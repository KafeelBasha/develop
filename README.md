# Monorepo — Databricks Asset Bundles + Streamlit

A production-ready monorepo blueprint that co-locates Databricks Asset Bundle (DAB) projects with their companion Streamlit applications. Pure-Python business logic lives in `src/` and `packages/`, making it testable locally and reusable by both runtimes.

## Repository layout

```
.
├── packages/
│   └── core_utils/          # Shared utility library (logging, helpers, etc.)
│       ├── core_utils/
│       ├── tests/
│       └── pyproject.toml
├── projects/
│   └── _template/           # Reusable starter – copy & rename for each new project
│       ├── databricks.yml   # DAB bundle config (dev + prod targets)
│       ├── resources/       # Additional job / pipeline YAML fragments
│       ├── notebooks/       # Databricks notebooks
│       ├── src/
│       │   └── project_pkg/ # Pure-Python logic (shared with Streamlit)
│       ├── app/
│       │   ├── streamlit_app.py
│       │   └── requirements.txt
│       └── tests/
├── .github/
│   └── workflows/
│       └── ci.yml
├── pyproject.toml           # Root ruff + pytest config
├── .env.example
└── CONTRIBUTING.md
```

## Branch strategy

| Branch    | Purpose                                  |
|-----------|------------------------------------------|
| `main`    | Production-ready code; triggers prod CI  |
| `develop` | Integration branch; triggers dev CI      |

New work **always** branches off `develop` as `feat/<scope>` and merges back via PR.  
See [CONTRIBUTING.md](CONTRIBUTING.md) for the full workflow.

## Quick start

```bash
# 1. Clone
git clone https://github.com/KafeelBasha/develop.git
cd develop

# 2. Create a virtual environment
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate  # macOS / Linux

# 3. Install shared packages in editable mode
pip install -e packages/core_utils

# 4. Install a project's dependencies
cd projects/_template
pip install -e src/           # project_pkg
pip install -r app/requirements.txt

# 5. Run tests
cd ../..
pytest

# 6. Lint
ruff check .
ruff format --check .
```

## Databricks deployment

```bash
# Validate against dev
databricks bundle validate -t dev

# Deploy to dev
databricks bundle deploy -t dev

# Run the main job in dev
databricks bundle run main_job -t dev
```

## Creating a new project

```bash
cp -r projects/_template projects/my_project
# Edit projects/my_project/databricks.yml – change `name: template_project`
# Rename src/project_pkg → src/my_project_pkg
```
