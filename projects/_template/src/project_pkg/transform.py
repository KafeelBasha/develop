"""Core transformation logic.

Databricks jobs import this via the installed wheel;
Streamlit imports it directly from the monorepo source.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pyspark.sql import DataFrame, SparkSession


def run_transform(spark: SparkSession) -> DataFrame:
    """Return a trivial DataFrame – replace with real logic."""
    return spark.createDataFrame([(1, "hello"), (2, "world")], ["id", "value"])
