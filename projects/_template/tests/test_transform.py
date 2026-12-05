"""Unit tests for project_pkg.transform.

Runs without a live Spark session by mocking SparkSession.
"""

from __future__ import annotations

import sys
import types
from pathlib import Path
from unittest.mock import MagicMock

# Make src/ importable when pytest is run from the project root
SRC = Path(__file__).parent.parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

# Stub pyspark so the import works without a Spark installation
pyspark_stub = types.ModuleType("pyspark")
pyspark_stub.sql = types.ModuleType("pyspark.sql")
sys.modules.setdefault("pyspark", pyspark_stub)
sys.modules.setdefault("pyspark.sql", pyspark_stub.sql)

from project_pkg.transform import run_transform  # noqa: E402


def test_run_transform_returns_dataframe() -> None:
    mock_spark = MagicMock()
    mock_df = MagicMock()
    mock_spark.createDataFrame.return_value = mock_df

    result = run_transform(mock_spark)

    mock_spark.createDataFrame.assert_called_once_with(
        [(1, "hello"), (2, "world")], ["id", "value"]
    )
    assert result is mock_df
