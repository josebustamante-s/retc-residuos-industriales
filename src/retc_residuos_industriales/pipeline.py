from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from .config import (
    EXPECTED_COLUMNS,
    OUTPUT_DIR,
    POWERBI_DIR,
    PROCESSED_DIR,
    SOURCE_PAGE,
    SOURCE_YEAR,
    TREATMENT_ELIMINATION,
    TREATMENT_STORAGE,
    TREATMENT_UNKNOWN,
    TREATMENT_VALORIZATION,
)


POWERBI_COLUMNS = [
    "fecha_mes",
    "id_establecimiento",
    "rubro",
    "region_origen",
    "toneladas",
    "tratamiento_n1",
    "region_destino",
    "pais_destino",
    "destino_region_informada",
    "es_destino_chile",
    "es_interregional_chile",
]


def load_raw(path: Path) -> pd.DataFrame:
    return pd.read_excel(path, sheet_name="Datos", engine="openpyxl")


def validate_schema(raw: pd.DataFrame) -> None:
    actual = set(raw.columns)
    missing = sorted(EXPECTED_COLUMNS - actual)
    unexpected = sorted(actual - EXPECTED_COLUMNS)
    if missing or unexpected:
        raise ValueError(
            "Cambio de esquema detectado. "
            f"Faltantes={missing}; inesperadas={unexpected}"
        )


def normalize_raw(raw: pd.DataFrame) -> pd.DataFrame:
    validate_schema(raw)
    frame = raw.rename(
        columns={
            "año": "anio",
            "id_vu": "id_establecimiento",
            "nombre_establecimiento": "establecimiento",
            "ciiu4_id": "ciiu4_codigo",
            "region": "region_origen",
            "comuna": "comuna_origen",
            "cantidad_toneladas": "toneladas",
            "tratamiento_n1_name": "tratamiento_n1",
            "tratamiento_n2_name": "tratamiento_n2",
            "LER": "residuo_ler",
            "LER_capitulo": "residuo_capitulo",
            "trazabilidad__region": "region_destino",
            "trazabilidad__pais": "pais_destino",
        }
    ).copy()

    if set(frame["anio"].dropna().astype(int).unique()) != {SOURCE_YEAR}:
        raise ValueError("El snapshot contiene años distintos de 2024.")
    invalid_month = ~frame["mes"].between(1, 12, inclusive="both")
    if invalid_month.any():
        raise ValueError(f"Meses fuera de 1..12: {int(invalid_month.sum())}")
    if frame["toneladas"].isna().any():
        raise ValueError("La medida toneladas contiene valores nulos.")
    if (frame["toneladas"] < 0).any():
        raise ValueError("La medida toneladas contiene valores negativos.")

    frame["fecha_mes"] = pd.to_datetime(
        {
            "year": frame["anio"].astype(int),
            "month": frame["mes"].astype(int),
            "day": 1,
        }
    )
    frame["tratamiento_n1"] = frame["tratamiento_n1"].fillna(TREATMENT_UNKNOWN)
    frame["tratamiento_n2"] = frame["tratamiento_n2"].fillna("Sin detalle")
    frame["residuo_capitulo"] = frame["residuo_capitulo"].fillna(
        "Sin clasificación LER"
    )

    frame["destino_region_informada"] = frame["region_destino"].notna()
    frame["pais_destino"] = frame["pais_destino"].fillna("No informado")
    frame["es_destino_chile"] = (
        frame["pais_destino"].astype(str).str.strip().str.casefold().eq("chile")
    )
    frame["es_interregional_chile"] = (
        frame["destino_region_informada"]
        & frame["es_destino_chile"]
        & frame["region_origen"].ne(frame["region_destino"])
    )
    frame["region_destino"] = frame["region_destino"].fillna(
        "Destino no informado"
    )

    return frame


def _sum_for_treatment(group: pd.DataFrame, treatment: str) -> float:
    return float(
        group.loc[group["tratamiento_n1"].eq(treatment), "toneladas"].sum()
    )


def _metric_table(frame: pd.DataFrame, dimension: str) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for value, group in frame.groupby(dimension, dropna=False, sort=False):
        total = float(group["toneladas"].sum())
        valorization = _sum_for_treatment(group, TREATMENT_VALORIZATION)
        elimination = _sum_for_treatment(group, TREATMENT_ELIMINATION)
        storage = _sum_for_treatment(group, TREATMENT_STORAGE)
        known_domestic = group[
            group["destino_region_informada"] & group["es_destino_chile"]
        ]
        known_domestic_tons = float(known_domestic["toneladas"].sum())
        interregional_tons = float(
            known_domestic.loc[
                known_domestic["es_interregional_chile"], "toneladas"
            ].sum()
        )
        rows.append(
            {
                dimension: value,
                "toneladas_total": total,
                "toneladas_eliminacion": elimination,
                "toneladas_valorizacion": valorization,
                "toneladas_almacenamiento": storage,
                "pct_valorizacion_directa": (
                    valorization / total if total else None
                ),
                "pct_eliminacion": elimination / total if total else None,
                "toneladas_destino_chile_conocido": known_domestic_tons,
                "toneladas_interregional_chile": interregional_tons,
                "pct_interregional_chile": (
                    interregional_tons / known_domestic_tons
                    if known_domestic_tons
                    else None
                ),
                "establecimientos": int(group["id_establecimiento"].nunique()),
                "transferencias": int(len(group)),
            }
        )
    return pd.DataFrame(rows)


def build_marts(frame: pd.DataFrame) -> dict[str, pd.DataFrame]:
    monthly = (
        frame.groupby(
            ["fecha_mes", "tratamiento_n1"], dropna=False, as_index=False
        )
        .agg(
            toneladas=("toneladas", "sum"),
            establecimientos=("id_establecimiento", "nunique"),
            transferencias=("id_establecimiento", "size"),
        )
        .sort_values(["fecha_mes", "tratamiento_n1"])
    )

    by_sector = _metric_table(frame, "rubro").sort_values(
        "toneladas_eliminacion", ascending=False
    )
    by_region = _metric_table(frame, "region_origen").sort_values(
        "toneladas_eliminacion", ascending=False
    )
    national_valorization = (
        float(
            frame.loc[
                frame["tratamiento_n1"].eq(TREATMENT_VALORIZATION),
                "toneladas",
            ].sum()
        )
        / float(frame["toneladas"].sum())
    )
    median_elimination = float(by_sector["toneladas_eliminacion"].median())
    priority = by_sector.copy()
    priority["referencia_pct_valorizacion_nacional"] = national_valorization
    priority["referencia_mediana_eliminacion_rubro"] = median_elimination
    priority["cuadrante"] = "Menor volumen / mayor valorización"
    priority.loc[
        (priority["toneladas_eliminacion"] >= median_elimination)
        & (priority["pct_valorizacion_directa"] < national_valorization),
        "cuadrante",
    ] = "Prioridad exploratoria"
    priority.loc[
        (priority["toneladas_eliminacion"] >= median_elimination)
        & (priority["pct_valorizacion_directa"] >= national_valorization),
        "cuadrante",
    ] = "Volumen alto / mayor valorización"
    priority.loc[
        (priority["toneladas_eliminacion"] < median_elimination)
        & (priority["pct_valorizacion_directa"] < national_valorization),
        "cuadrante",
    ] = "Menor volumen / baja valorización"

    return {
        "mart_mensual_tratamiento": monthly,
        "mart_rubro": by_sector,
        "mart_region": by_region,
        "mart_priorizacion_rubro": priority,
    }


def build_quality_profile(
    raw: pd.DataFrame,
    frame_before_deduplication: pd.DataFrame,
    frame: pd.DataFrame,
) -> dict[str, Any]:
    duplicate_mask = frame_before_deduplication.duplicated(keep="first")
    duplicate_tonnes = float(
        frame_before_deduplication.loc[duplicate_mask, "toneladas"].sum()
    )
    total_tons = float(frame["toneladas"].sum())
    elimination = frame[frame["tratamiento_n1"].eq(TREATMENT_ELIMINATION)]
    valorization = frame[frame["tratamiento_n1"].eq(TREATMENT_VALORIZATION)]
    storage = frame[frame["tratamiento_n1"].eq(TREATMENT_STORAGE)]
    known_domestic = frame[
        frame["destino_region_informada"] & frame["es_destino_chile"]
    ]
    interregional = known_domestic[known_domestic["es_interregional_chile"]]

    top10_elimination = (
        elimination.groupby("id_establecimiento")["toneladas"]
        .sum()
        .nlargest(10)
        .sum()
    )
    max_row_index = frame["toneladas"].idxmax()
    max_row = frame.loc[
        max_row_index,
        [
            "id_establecimiento",
            "establecimiento",
            "rubro",
            "region_origen",
            "toneladas",
            "tratamiento_n1",
            "residuo_capitulo",
        ],
    ].to_dict()

    profile: dict[str, Any] = {
        "source": SOURCE_PAGE,
        "grain": (
            "Una fila es una línea de transferencia declarada o estimada "
            "por un establecimiento industrial; no representa un residuo único."
        ),
        "rows_raw": int(len(frame_before_deduplication)),
        "rows": int(len(frame)),
        "columns_raw": int(raw.shape[1]),
        "year_min": int(frame["anio"].min()),
        "year_max": int(frame["anio"].max()),
        "months": sorted(int(value) for value in frame["mes"].unique()),
        "regions": int(frame["region_origen"].nunique()),
        "sectors": int(frame["rubro"].nunique()),
        "establishments": int(frame["id_establecimiento"].nunique()),
        "declarations": int(frame["declaracion_id"].nunique()),
        "tonnes_total": total_tons,
        "tonnes_elimination": float(elimination["toneladas"].sum()),
        "tonnes_valorization": float(valorization["toneladas"].sum()),
        "tonnes_storage": float(storage["toneladas"].sum()),
        "pct_elimination": float(elimination["toneladas"].sum()) / total_tons,
        "pct_valorization_direct": (
            float(valorization["toneladas"].sum()) / total_tons
        ),
        "pct_storage": float(storage["toneladas"].sum()) / total_tons,
        "tonnes_known_domestic_destination": float(
            known_domestic["toneladas"].sum()
        ),
        "tonnes_interregional_chile": float(interregional["toneladas"].sum()),
        "pct_interregional_chile": (
            float(interregional["toneladas"].sum())
            / float(known_domestic["toneladas"].sum())
        ),
        "exact_duplicate_rows": int(duplicate_mask.sum()),
        "exact_duplicate_tonnes_removed": duplicate_tonnes,
        "exact_duplicate_tonnes_share_raw": (
            duplicate_tonnes
            / float(frame_before_deduplication["toneladas"].sum())
        ),
        "null_tonnes": int(frame["toneladas"].isna().sum()),
        "negative_tonnes": int((frame["toneladas"] < 0).sum()),
        "zero_tonnes": int((frame["toneladas"] == 0).sum()),
        "unknown_treatment_rows": int(
            frame["tratamiento_n1"].eq(TREATMENT_UNKNOWN).sum()
        ),
        "unknown_treatment_tonnes": float(
            frame.loc[
                frame["tratamiento_n1"].eq(TREATMENT_UNKNOWN), "toneladas"
            ].sum()
        ),
        "unknown_destination_region_rows": int(
            (~frame["destino_region_informada"]).sum()
        ),
        "foreign_destination_rows": int((~frame["es_destino_chile"]).sum()),
        "tonnes_p50": float(frame["toneladas"].quantile(0.50)),
        "tonnes_p95": float(frame["toneladas"].quantile(0.95)),
        "tonnes_p99": float(frame["toneladas"].quantile(0.99)),
        "tonnes_max": float(frame["toneladas"].max()),
        "max_row": max_row,
        "top10_establishments_share_elimination": (
            float(top10_elimination) / float(elimination["toneladas"].sum())
        ),
        "tipo_recepcion_values": sorted(
            int(value) for value in frame["tipo_recepcion"].dropna().unique()
        ),
        "treatment_values": sorted(
            str(value) for value in frame["tratamiento_n1"].unique()
        ),
    }
    return profile


def write_outputs(
    raw: pd.DataFrame,
    frame: pd.DataFrame,
    marts: dict[str, pd.DataFrame],
    quality: dict[str, Any],
) -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    POWERBI_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    frame.to_parquet(
        PROCESSED_DIR / "fact_transferencias_2024.parquet",
        index=False,
        compression="zstd",
    )
    frame[POWERBI_COLUMNS].to_csv(
        POWERBI_DIR / "fact_transferencias_2024.csv",
        index=False,
        encoding="utf-8-sig",
    )
    for name, mart in marts.items():
        mart.to_csv(
            POWERBI_DIR / f"{name}.csv",
            index=False,
            encoding="utf-8-sig",
        )

    (PROCESSED_DIR / "quality_profile.json").write_text(
        json.dumps(quality, ensure_ascii=False, indent=2, default=str) + "\n",
        encoding="utf-8",
    )
    summary = pd.DataFrame(
        [
            {
                "periodo": "2024",
                "toneladas_transferidas": quality["tonnes_total"],
                "toneladas_eliminacion": quality["tonnes_elimination"],
                "pct_valorizacion_directa": quality[
                    "pct_valorization_direct"
                ],
                "pct_interregional_chile": quality[
                    "pct_interregional_chile"
                ],
                "establecimientos": quality["establishments"],
                "filas": quality["rows"],
            }
        ]
    )
    summary.to_csv(
        POWERBI_DIR / "mart_resumen.csv",
        index=False,
        encoding="utf-8-sig",
    )

    _write_quality_report(quality)


def _write_quality_report(quality: dict[str, Any]) -> None:
    report = f"""# Reporte automático de calidad

## Dataset y grano

- Fuente: {quality['source']}
- Filas raw: {quality['rows_raw']:,}
- Filas modeladas: {quality['rows']:,}
- Columnas raw: {quality['columns_raw']}
- Período: {quality['year_min']}–{quality['year_max']}, meses {quality['months'][0]}–{quality['months'][-1]}
- Grano: {quality['grain']}

## Controles principales

| Control | Resultado |
| --- | ---: |
| Toneladas nulas | {quality['null_tonnes']:,} |
| Toneladas negativas | {quality['negative_tonnes']:,} |
| Toneladas iguales a cero | {quality['zero_tonnes']:,} |
| Filas duplicadas exactas excluidas | {quality['exact_duplicate_rows']:,} |
| Toneladas excluidas por duplicación | {quality['exact_duplicate_tonnes_removed']:,.3f} |
| Tratamiento sin clasificación | {quality['unknown_treatment_rows']:,} filas |
| Destino regional no informado | {quality['unknown_destination_region_rows']:,} filas |

## Distribución y riesgo

- P50: {quality['tonnes_p50']:,.3f} t por fila.
- P95: {quality['tonnes_p95']:,.3f} t por fila.
- P99: {quality['tonnes_p99']:,.3f} t por fila.
- Máximo: {quality['tonnes_max']:,.3f} t por fila.
- Los 10 establecimientos con mayor eliminación concentran
  {quality['top10_establishments_share_elimination']:.1%} de esas toneladas.

El máximo se conserva como dato reportado y debe investigarse antes de
interpretar rankings. No se excluyen outliers automáticamente.
"""
    (OUTPUT_DIR / "quality-report.md").write_text(report, encoding="utf-8")


def run_transform(raw_path: Path) -> dict[str, Any]:
    raw = load_raw(raw_path)
    frame_before_deduplication = normalize_raw(raw)
    frame = frame_before_deduplication.drop_duplicates().copy()
    marts = build_marts(frame)
    quality = build_quality_profile(raw, frame_before_deduplication, frame)
    write_outputs(raw, frame, marts, quality)
    return quality
