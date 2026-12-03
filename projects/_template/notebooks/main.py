# Databricks notebook source
# MAGIC %md
# MAGIC # Main Notebook
# MAGIC Entry-point notebook for the template project.

# COMMAND ----------
# noqa: F821 – `spark` and `display` are Databricks notebook globals injected at runtime.
from project_pkg.transform import run_transform  # noqa: E402

result = run_transform(spark)  # type: ignore[name-defined]  # noqa: F821
display(result)  # type: ignore[name-defined]  # noqa: F821
