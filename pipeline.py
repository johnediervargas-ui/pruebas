from __future__ import annotations

import io
from dataclasses import dataclass

import pandas as pd


@dataclass
class TransformConfig:
    drop_duplicates: bool = False
    strip_whitespace: bool = True
    fill_numeric_na_with_zero: bool = False


def read_uploaded_file(uploaded_file, delimiter: str = ",") -> pd.DataFrame:
    suffix = uploaded_file.name.lower().split(".")[-1]
    raw = uploaded_file.getvalue()

    if suffix in {"csv", "txt"}:
        return pd.read_csv(io.BytesIO(raw), sep=delimiter)
    if suffix in {"xlsx", "xls"}:
        return pd.read_excel(io.BytesIO(raw))

    raise ValueError("Formato de archivo no soportado. Usa CSV, TXT o Excel.")


def transform_dataframe(df: pd.DataFrame, config: TransformConfig) -> pd.DataFrame:
    transformed = df.copy()

    if config.strip_whitespace:
        for col in transformed.select_dtypes(include="object").columns:
            transformed[col] = transformed[col].astype(str).str.strip()

    if config.fill_numeric_na_with_zero:
        numeric_cols = transformed.select_dtypes(include="number").columns
        transformed[numeric_cols] = transformed[numeric_cols].fillna(0)

    if config.drop_duplicates:
        transformed = transformed.drop_duplicates()

    return transformed


def calculate_statistics(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    numeric = df.select_dtypes(include="number")
    if numeric.empty:
        return {"describe": pd.DataFrame(), "corr": pd.DataFrame()}

    describe = numeric.describe().T
    corr = numeric.corr(numeric_only=True)
    return {"describe": describe, "corr": corr}


def apply_math_operation(df: pd.DataFrame, column: str, operation: str, value: float) -> pd.DataFrame:
    if column not in df.columns:
        raise ValueError(f"La columna {column} no existe")

    result = df.copy()
    if operation == "sumar":
        result[column] = result[column] + value
    elif operation == "restar":
        result[column] = result[column] - value
    elif operation == "multiplicar":
        result[column] = result[column] * value
    elif operation == "dividir":
        result[column] = result[column] / value
    else:
        raise ValueError("Operación no válida")

    return result
