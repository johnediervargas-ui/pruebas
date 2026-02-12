from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class ValidationResult:
    name: str
    passed: bool
    detail: str


def validate_required_columns(df: pd.DataFrame, required: list[str]) -> ValidationResult:
    missing = [col for col in required if col not in df.columns]
    if missing:
        return ValidationResult(
            name="required_columns",
            passed=False,
            detail=f"Faltan columnas: {', '.join(missing)}",
        )
    return ValidationResult("required_columns", True, "Todas las columnas requeridas existen")


def validate_no_nulls(df: pd.DataFrame, columns: list[str]) -> ValidationResult:
    null_cols = [col for col in columns if col in df.columns and df[col].isna().any()]
    if null_cols:
        return ValidationResult(
            name="no_nulls",
            passed=False,
            detail=f"Columnas con nulos: {', '.join(null_cols)}",
        )
    return ValidationResult("no_nulls", True, "No se encontraron nulos en las columnas evaluadas")


def run_custom_query_validation(df: pd.DataFrame, expression: str) -> ValidationResult:
    try:
        filtered = df.query(expression)
        if filtered.empty:
            return ValidationResult(
                name="custom_expression",
                passed=False,
                detail="La regla no encontró filas que cumplan la condición.",
            )
        return ValidationResult(
            name="custom_expression",
            passed=True,
            detail=f"Filas que cumplen condición: {len(filtered)}",
        )
    except Exception as exc:  # noqa: BLE001
        return ValidationResult("custom_expression", False, f"Expresión inválida: {exc}")
