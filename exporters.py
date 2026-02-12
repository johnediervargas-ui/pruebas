from __future__ import annotations

import io

import fastavro
import pandas as pd


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def to_txt_bytes(df: pd.DataFrame, separator: str = "|") -> bytes:
    return df.to_csv(index=False, sep=separator).encode("utf-8")


def infer_avro_schema(df: pd.DataFrame, name: str = "Record") -> dict:
    fields = []
    for col, dtype in df.dtypes.items():
        if pd.api.types.is_integer_dtype(dtype):
            avro_type = ["null", "long"]
        elif pd.api.types.is_float_dtype(dtype):
            avro_type = ["null", "double"]
        elif pd.api.types.is_bool_dtype(dtype):
            avro_type = ["null", "boolean"]
        else:
            avro_type = ["null", "string"]
        fields.append({"name": col, "type": avro_type})

    return {"type": "record", "name": name, "fields": fields}


def to_avro_bytes(df: pd.DataFrame) -> bytes:
    records = df.where(pd.notnull(df), None).to_dict(orient="records")
    schema = infer_avro_schema(df)
    buffer = io.BytesIO()
    fastavro.writer(buffer, schema, records)
    return buffer.getvalue()
