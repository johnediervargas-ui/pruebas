# Plataforma de Integración y Transformación de Datos

Aplicación construida con **Streamlit** para:

- Conectarse a bases de datos mediante URL de SQLAlchemy.
- Cargar archivos planos (`csv`, `txt`) y Excel (`xlsx`, `xls`).
- Aplicar transformaciones de limpieza.
- Ejecutar operaciones matemáticas sobre columnas numéricas.
- Obtener estadísticas descriptivas y correlaciones.
- Definir validaciones estándar y reglas personalizadas.
- Persistir datasets en base de datos SQLite.
- Exportar resultados en `csv`, `txt` y `avro`.

## Ejecutar

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Persistencia

Por defecto usa `sqlite:///app_data.db`.

Puedes cambiarlo con:

```bash
export APP_PERSISTENCE_DB_URL="sqlite:///otra_base.db"
```

## Pruebas

```bash
pytest
```
