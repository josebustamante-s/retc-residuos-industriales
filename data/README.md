# Datos del proyecto

## Archivos publicados

- `raw/manifest.json`: procedencia, fecha de descarga, tamaño y SHA-256 del
  snapshot usado.
- `processed/quality_profile.json`: perfil de calidad y métricas reconciliadas.
- `powerbi/mart_*.csv`: tablas agregadas pequeñas para inspección y
  reproducibilidad.

## Archivos locales regenerables

El XLSX raw, el Parquet modelado y el CSV detallado para Power BI se excluyen de
Git por tamaño. Se reconstruyen con:

```bash
make pipeline PYTHON=.venv/bin/python
```

## Licencias

Los datos fuente pertenecen al RETC del Ministerio del Medio Ambiente y se
publican bajo Open Data Commons Open Database License (ODbL). Los marts son
datos derivados y mantienen esa condición. La licencia MIT del repositorio se
aplica al código y la documentación propia, no reemplaza la licencia de los
datos.
