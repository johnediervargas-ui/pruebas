from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from exporters import to_avro_bytes, to_csv_bytes, to_txt_bytes
from pipeline import (
    TransformConfig,
    apply_math_operation,
    calculate_statistics,
    read_uploaded_file,
    transform_dataframe,
)
from storage import DatabaseConfig, load_from_external_db, list_tables, load_persisted_table, persist_dataframe
from validators import run_custom_query_validation, validate_no_nulls, validate_required_columns

st.set_page_config(page_title="Plataforma de Datos", layout="wide")
st.title("📊 Plataforma de Integración y Transformación de Datos")
st.caption("Conecta bases de datos, carga archivos, transforma datos y genera reportes exportables.")

if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame()

with st.sidebar:
    st.header("1) Carga de datos")
    source = st.radio("Origen", ["Archivo", "Base de datos"]) 

    if source == "Archivo":
        uploaded = st.file_uploader("Sube CSV/TXT/Excel", type=["csv", "txt", "xlsx", "xls"])
        delimiter = st.text_input("Separador para CSV/TXT", value=",")
        if uploaded and st.button("Cargar archivo"):
            st.session_state.df = read_uploaded_file(uploaded, delimiter=delimiter)
            st.success("Archivo cargado correctamente")

    if source == "Base de datos":
        db_url = st.text_input("Cadena de conexión SQLAlchemy", value="sqlite:///app_data.db")
        sql_query = st.text_area("Consulta SQL", value="SELECT name FROM sqlite_master WHERE type='table'")
        if st.button("Ejecutar consulta"):
            st.session_state.df = load_from_external_db(DatabaseConfig(db_url), sql_query)
            st.success("Datos consultados correctamente")

    st.divider()
    st.header("2) Persistencia")
    table_name = st.text_input("Guardar en tabla", value="dataset_curado")
    if st.button("Persistir dataset actual") and not st.session_state.df.empty:
        persist_dataframe(st.session_state.df, table_name)
        st.success(f"Persistido en tabla: {table_name}")

    tables = list_tables()
    selected_table = st.selectbox("Cargar tabla persistida", options=[""] + tables)
    if selected_table and st.button("Cargar tabla"):
        st.session_state.df = load_persisted_table(selected_table)
        st.success("Tabla cargada")

st.subheader("Vista previa de datos")
df = st.session_state.df
if df.empty:
    st.info("Aún no hay datos cargados.")
    st.stop()

st.dataframe(df.head(100), use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("3) Transformaciones")
    drop_duplicates = st.checkbox("Eliminar duplicados")
    strip_ws = st.checkbox("Limpiar espacios", value=True)
    fill_zeros = st.checkbox("Rellenar nulos numéricos con 0")
    if st.button("Aplicar transformaciones"):
        cfg = TransformConfig(drop_duplicates=drop_duplicates, strip_whitespace=strip_ws, fill_numeric_na_with_zero=fill_zeros)
        st.session_state.df = transform_dataframe(st.session_state.df, cfg)
        st.success("Transformaciones aplicadas")

    numeric_cols = list(df.select_dtypes(include="number").columns)
    if numeric_cols:
        st.markdown("**Operación matemática**")
        col = st.selectbox("Columna numérica", numeric_cols)
        op = st.selectbox("Operación", ["sumar", "restar", "multiplicar", "dividir"])
        val = st.number_input("Valor", value=1.0)
        if st.button("Aplicar operación matemática"):
            st.session_state.df = apply_math_operation(st.session_state.df, col, op, val)
            st.success("Operación aplicada")

with right:
    st.subheader("4) Validaciones")
    req_cols = st.text_input("Columnas requeridas (coma)", value="")
    no_null_cols = st.text_input("Columnas sin nulos (coma)", value="")
    custom_rule = st.text_input("Regla personalizada (pandas query)", value="")

    if st.button("Ejecutar validaciones"):
        results = []
        if req_cols.strip():
            results.append(validate_required_columns(st.session_state.df, [c.strip() for c in req_cols.split(",") if c.strip()]))
        if no_null_cols.strip():
            results.append(validate_no_nulls(st.session_state.df, [c.strip() for c in no_null_cols.split(",") if c.strip()]))
        if custom_rule.strip():
            results.append(run_custom_query_validation(st.session_state.df, custom_rule))

        if not results:
            st.warning("Define al menos una validación")
        for result in results:
            if result.passed:
                st.success(f"{result.name}: {result.detail}")
            else:
                st.error(f"{result.name}: {result.detail}")

st.subheader("5) Estadística y reportes")
stats = calculate_statistics(st.session_state.df)
if not stats["describe"].empty:
    st.markdown("**Resumen estadístico**")
    st.dataframe(stats["describe"], use_container_width=True)

if not stats["corr"].empty:
    st.markdown("**Correlación**")
    fig = px.imshow(stats["corr"], text_auto=True, aspect="auto", color_continuous_scale="Viridis")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("6) Exportación")
col1, col2, col3 = st.columns(3)
with col1:
    st.download_button("Descargar CSV", data=to_csv_bytes(st.session_state.df), file_name="dataset.csv", mime="text/csv")
with col2:
    st.download_button("Descargar TXT", data=to_txt_bytes(st.session_state.df), file_name="dataset.txt", mime="text/plain")
with col3:
    st.download_button("Descargar AVRO", data=to_avro_bytes(st.session_state.df), file_name="dataset.avro", mime="application/octet-stream")
