from __future__ import annotations

import os
from dataclasses import dataclass

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine


@dataclass
class DatabaseConfig:
    url: str


def get_persistence_engine() -> Engine:
    db_url = os.getenv("APP_PERSISTENCE_DB_URL", "sqlite:///app_data.db")
    return create_engine(db_url, future=True)


def create_connection_engine(config: DatabaseConfig) -> Engine:
    return create_engine(config.url, future=True)


def persist_dataframe(df: pd.DataFrame, table_name: str) -> None:
    engine = get_persistence_engine()
    with engine.begin() as conn:
        df.to_sql(table_name, conn, if_exists="replace", index=False)


def list_tables() -> list[str]:
    engine = get_persistence_engine()
    query = text("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    with engine.begin() as conn:
        rows = conn.execute(query).fetchall()
    return [r[0] for r in rows]


def load_persisted_table(table_name: str) -> pd.DataFrame:
    engine = get_persistence_engine()
    with engine.begin() as conn:
        return pd.read_sql_query(text(f"SELECT * FROM {table_name}"), conn)


def load_from_external_db(config: DatabaseConfig, sql_query: str) -> pd.DataFrame:
    engine = create_connection_engine(config)
    with engine.begin() as conn:
        return pd.read_sql_query(text(sql_query), conn)
