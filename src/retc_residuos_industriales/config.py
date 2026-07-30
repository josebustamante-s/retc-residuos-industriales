from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
POWERBI_DIR = PROJECT_ROOT / "data" / "powerbi"
OUTPUT_DIR = PROJECT_ROOT / "output"

SOURCE_YEAR = 2024
SOURCE_URL = (
    "https://datosretc.mma.gob.cl/dataset/"
    "de6d490b-6543-4060-a2a8-04d92847e123/resource/"
    "e46088e6-eab2-4113-99a1-8c9895c15e56/download/"
    "gi-sinader-2024-ckan.xlsx"
)
SOURCE_PAGE = "https://datosretc.mma.gob.cl/dataset/residuos"
RAW_FILENAME = "gi-sinader-2024-ckan.xlsx"

EXPECTED_COLUMNS = {
    "año",
    "mes",
    "id_vu",
    "razon_social",
    "rut_razon_social",
    "nombre_establecimiento",
    "rubro",
    "rubro_id",
    "ciiu4",
    "ciiu4_id",
    "ciiu6",
    "ciiu6_id",
    "region",
    "provincia",
    "comuna",
    "codigo_unico_territorial",
    "latitud",
    "longitud",
    "rol_establecimiento",
    "declaracion_id",
    "tipo_recepcion",
    "cantidad_toneladas",
    "tratamiento_n1_id",
    "tratamiento_n1_name",
    "tratamiento_n2_id",
    "tratamiento_n2_name",
    "tratamiento_n3_id",
    "tratamiento_n3_name",
    "LER",
    "LER_numero",
    "LER_capitulo",
    "LER_numero_capitulo",
    "LER_subcapitulo",
    "LER_numero_subcapitulo",
    "trazabilidad__id_vu",
    "trazabilidad__nombre_establecimiento",
    "trazabilidad__razon_social",
    "trazabilidad__comuna",
    "trazabilidad__region",
    "trazabilidad__pais",
}

TREATMENT_ELIMINATION = "Eliminación"
TREATMENT_VALORIZATION = "Valorización"
TREATMENT_STORAGE = "Recepción y Almacenamiento"
TREATMENT_UNKNOWN = "Sin clasificación"
