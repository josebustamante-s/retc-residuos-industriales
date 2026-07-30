from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from retc_residuos_industriales.config import EXPECTED_COLUMNS
from retc_residuos_industriales.pipeline import (
    POWERBI_COLUMNS,
    _metric_table,
    build_marts,
    normalize_raw,
    run_transform,
    validate_schema,
)


def _valid_raw_row() -> dict[str, object]:
    row = {column: None for column in EXPECTED_COLUMNS}
    row.update(
        {
            "año": 2024,
            "mes": 1,
            "id_vu": 1,
            "razon_social": "Empresa de prueba",
            "rut_razon_social": "1-9",
            "nombre_establecimiento": "Planta de prueba",
            "rubro": "Rubro A",
            "rubro_id": 1,
            "ciiu4": "Actividad",
            "ciiu4_id": 1,
            "ciiu6": "Actividad detallada",
            "ciiu6_id": 1,
            "region": "Metropolitana de Santiago",
            "provincia": "Santiago",
            "comuna": "Santiago",
            "codigo_unico_territorial": 13101,
            "latitud": -33.45,
            "longitud": -70.66,
            "rol_establecimiento": "Generador",
            "declaracion_id": 100,
            "tipo_recepcion": 2,
            "cantidad_toneladas": 10.0,
            "tratamiento_n1_id": 1,
            "tratamiento_n1_name": "Eliminación",
            "tratamiento_n2_id": 1,
            "tratamiento_n2_name": "Relleno",
            "tratamiento_n3_id": 1,
            "tratamiento_n3_name": "Sin detalle",
            "LER": "17",
            "LER_numero": 17,
            "LER_capitulo": "Residuos de construcción",
            "LER_numero_capitulo": 17,
            "LER_subcapitulo": "Sin detalle",
            "LER_numero_subcapitulo": 1,
            "trazabilidad__id_vu": 2,
            "trazabilidad__nombre_establecimiento": "Gestor",
            "trazabilidad__razon_social": "Gestor de prueba",
            "trazabilidad__comuna": "Concepción",
            "trazabilidad__region": "Biobío",
            "trazabilidad__pais": "Chile",
        }
    )
    return row


class MetricTableTests(unittest.TestCase):
    def setUp(self) -> None:
        self.frame = pd.DataFrame(
            {
                "rubro": ["A", "A", "A", "B"],
                "region_origen": ["Norte", "Norte", "Sur", "Sur"],
                "fecha_mes": pd.to_datetime(
                    ["2024-01-01", "2024-01-01", "2024-02-01", "2024-02-01"]
                ),
                "toneladas": [40.0, 30.0, 30.0, 10.0],
                "tratamiento_n1": [
                    "Valorización",
                    "Eliminación",
                    "Recepción y Almacenamiento",
                    "Eliminación",
                ],
                "id_establecimiento": [1, 1, 2, 3],
                "destino_region_informada": [True, True, False, True],
                "es_destino_chile": [True, True, False, True],
                "es_interregional_chile": [False, True, False, True],
            }
        )

    def test_metric_table_uses_explicit_denominators(self) -> None:
        result = _metric_table(self.frame, "rubro").set_index("rubro")

        self.assertAlmostEqual(
            result.loc["A", "pct_valorizacion_directa"], 0.40
        )
        self.assertAlmostEqual(result.loc["A", "pct_eliminacion"], 0.30)
        self.assertAlmostEqual(
            result.loc["A", "pct_interregional_chile"], 30.0 / 70.0
        )
        self.assertEqual(result.loc["A", "establecimientos"], 2)

    def test_marts_reconcile_with_fact_total(self) -> None:
        marts = build_marts(self.frame)

        self.assertAlmostEqual(
            marts["mart_mensual_tratamiento"]["toneladas"].sum(),
            self.frame["toneladas"].sum(),
        )
        self.assertAlmostEqual(
            marts["mart_rubro"]["toneladas_total"].sum(),
            self.frame["toneladas"].sum(),
        )
        self.assertAlmostEqual(
            marts["mart_region"]["toneladas_total"].sum(),
            self.frame["toneladas"].sum(),
        )


class PipelineContractTests(unittest.TestCase):
    def test_schema_change_is_rejected(self) -> None:
        raw = pd.DataFrame([_valid_raw_row()]).drop(columns=["año"])

        with self.assertRaisesRegex(ValueError, "Cambio de esquema"):
            validate_schema(raw)

    def test_detailed_power_bi_export_includes_destination_country(self) -> None:
        self.assertIn("pais_destino", POWERBI_COLUMNS)

    def test_invalid_month_is_rejected(self) -> None:
        row = _valid_raw_row()
        row["mes"] = 13

        with self.assertRaisesRegex(ValueError, "Meses fuera"):
            normalize_raw(pd.DataFrame([row]))

    def test_null_and_negative_tonnes_are_rejected(self) -> None:
        scenarios = [
            (None, "valores nulos"),
            (-1.0, "valores negativos"),
        ]
        for tonnes, message in scenarios:
            with self.subTest(tonnes=tonnes):
                row = _valid_raw_row()
                row["cantidad_toneladas"] = tonnes
                with self.assertRaisesRegex(ValueError, message):
                    normalize_raw(pd.DataFrame([row]))

    def test_transform_removes_exact_copy_and_writes_auditable_outputs(
        self,
    ) -> None:
        raw = pd.DataFrame([_valid_raw_row(), _valid_raw_row()])

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            raw_path = root / "snapshot.xlsx"
            raw.to_excel(raw_path, sheet_name="Datos", index=False)

            with (
                patch(
                    "retc_residuos_industriales.pipeline.PROCESSED_DIR",
                    root / "processed",
                ),
                patch(
                    "retc_residuos_industriales.pipeline.POWERBI_DIR",
                    root / "powerbi",
                ),
                patch(
                    "retc_residuos_industriales.pipeline.OUTPUT_DIR",
                    root / "output",
                ),
            ):
                quality = run_transform(raw_path)

            detail = pd.read_csv(
                root / "powerbi" / "fact_transferencias_2024.csv"
            )

        self.assertEqual(quality["rows_raw"], 2)
        self.assertEqual(quality["rows"], 1)
        self.assertEqual(quality["exact_duplicate_rows"], 1)
        self.assertAlmostEqual(
            quality["exact_duplicate_tonnes_removed"], 10.0
        )
        self.assertIn("pais_destino", detail.columns)
        self.assertAlmostEqual(detail["toneladas"].sum(), 10.0)


if __name__ == "__main__":
    unittest.main()
