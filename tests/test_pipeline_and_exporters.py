import io

import pytest

pd = pytest.importorskip("pandas")
pytest.importorskip("fastavro")

from exporters import to_avro_bytes, to_csv_bytes, to_txt_bytes
from pipeline import TransformConfig, apply_math_operation, calculate_statistics, transform_dataframe
from validators import validate_required_columns


def test_transform_and_stats():
    df = pd.DataFrame({"a": [1, 2, 2], "b": [" x", "y ", "y "], "c": [1.0, None, 3.5]})
    cfg = TransformConfig(drop_duplicates=True, strip_whitespace=True, fill_numeric_na_with_zero=True)
    out = transform_dataframe(df, cfg)

    assert len(out) == 2
    assert out["b"].tolist() == ["x", "y"]
    assert out["c"].isna().sum() == 0

    stats = calculate_statistics(out)
    assert not stats["describe"].empty


def test_math_op_and_validations():
    df = pd.DataFrame({"value": [1, 2, 3], "name": ["a", "b", "c"]})
    out = apply_math_operation(df, "value", "multiplicar", 10)
    assert out["value"].tolist() == [10, 20, 30]

    result = validate_required_columns(out, ["value", "name"])
    assert result.passed is True


def test_exports():
    df = pd.DataFrame({"id": [1, 2], "name": ["uno", "dos"]})
    csv_bytes = to_csv_bytes(df)
    txt_bytes = to_txt_bytes(df)
    avro_bytes = to_avro_bytes(df)

    assert b"id,name" in csv_bytes
    assert b"id|name" in txt_bytes
    assert isinstance(avro_bytes, (bytes, bytearray))
    assert len(avro_bytes) > 10

    assert io.BytesIO(avro_bytes).read(4)
