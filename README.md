# Transferencias de residuos industriales no peligrosos | Chile 2024

Análisis reproducible de datos públicos del RETC para priorizar rubros y
regiones donde conviene profundizar un diagnóstico sobre eliminación,
valorización directa y trazabilidad territorial.

**[Explorar el dashboard interactivo en Power BI](https://app.powerbi.com/view?r=eyJrIjoiMTM4MDY2NmItYWM5Mi00MGNhLWJjMWUtZTBjZWRmNzU3YWU2IiwidCI6IjdhNTk5MDAyLTAwMWMtNDMyYy04NDZlLTFkZGNhOWY2YjI5OSIsImMiOjR9)**

![Dashboard ejecutivo de transferencias de residuos industriales](output/dashboard-overview.png)

**Stack:** Power BI · DAX · Power Query · Python · pandas

## Resumen ejecutivo

- El modelo reúne **241.656 líneas de transferencia** correspondientes a
  **9.108 establecimientos**, 19 rubros y las 16 regiones de Chile.
- Se reportaron **11,54 millones de toneladas**: 60,3% con tratamiento
  primario de eliminación, 35,7% de valorización directa y 3,9% de recepción
  y almacenamiento.
- Construcción concentra **2,50 millones de toneladas a eliminación** y
  registra 7,7% de valorización directa. Termoeléctricas, minería y otras
  actividades también combinan eliminación elevada con valorización directa
  inferior al promedio nacional.
- Metropolitana, Biobío y Antofagasta reúnen los mayores volúmenes regionales
  a eliminación y presentan valorización directa inferior al 35,7% nacional.

Estos resultados señalan dónde investigar primero. No demuestran
incumplimiento, ahorro potencial, reciclaje efectivo ni impacto ambiental.

## Pregunta de negocio

> ¿En qué rubros y regiones se concentran las mayores toneladas enviadas a
> eliminación, con baja valorización directa y mayor dependencia de gestores
> ubicados fuera de la región?

La solución está pensada para equipos de operaciones, sustentabilidad o
consultoría que necesitan acotar un levantamiento posterior. El dashboard
responde la dimensión de volumen y tratamiento; la dependencia territorial se
mantiene como diagnóstico secundario en los marts y el notebook.

## Qué construí

- Pipeline en Python que descarga el XLSX oficial, valida el esquema, conserva
  su huella SHA-256 y genera una tabla de hechos y marts reconciliados.
- Consulta de Power Query para cargar directamente la fuente pública y aplicar
  las mismas reglas esenciales del pipeline.
- Medidas DAX con denominadores explícitos y KPIs sensibles a los filtros.
- Dashboard ejecutivo de una página con filtros por sector y región, tendencia
  mensual por tratamiento y rankings desplazables.
- Notebook ejecutable y controles automatizados sobre calidad, métricas y
  reconciliación.

## KPIs y definiciones

| Indicador | Definición | Resultado nacional |
| --- | --- | ---: |
| Toneladas reportadas | Suma de `cantidad_toneladas` en las líneas modeladas | 11.538.524,7 t |
| Eliminación informada | Toneladas con tratamiento primario `Eliminación` / total transferido | 60,3% |
| Valorización directa | Toneladas con tratamiento primario `Valorización` / total transferido | 35,7% |
| Flujo interregional Chile | Destino en otra región / toneladas con país Chile y región de destino conocida | 22,5% |
| Establecimientos | Conteo distinto de `id_establecimiento` | 9.108 |

Una fila representa una línea declarada o estimada, no necesariamente un
residuo físico único. La valorización directa reportada no equivale a
circularidad final: el conjunto no confirma el resultado posterior del
tratamiento.

## Dashboard

Los filtros por **sector industrial** y **región de origen** actualizan los
tres KPIs y los gráficos. Las barras de los rankings también son seleccionables
y permiten cruzar el resto de la página.

![Ejemplo del dashboard filtrado](output/dashboard-filtered-example.png)

Artefactos disponibles para revisión técnica:

- [`powerbi/measures.dax`](powerbi/measures.dax): medidas y denominadores.
- [`powerbi/power-query.m`](powerbi/power-query.m): carga y transformación.
- [`powerbi/retc_theme.json`](powerbi/retc_theme.json): tema visual.
- [`powerbi/assets/`](powerbi/assets/): recursos finales del informe.

El repositorio no incluye un archivo `.pbix`: no se encontró un binario final
auditable para compartir. El dashboard público, la captura, el código M, las
medidas DAX, el tema y el pipeline permiten revisar el alcance sin ofrecer una
descarga inexistente.

## Metodología y calidad

```text
XLSX oficial RETC
  -> snapshot local + SHA-256
  -> validación de 40 columnas, período y toneladas
  -> exclusión de 31 copias exactas adicionales
  -> tabla de hechos Parquet
  -> marts CSV + Power Query + Power BI
  -> notebook y pruebas de reconciliación
```

Los principales controles confirmaron 12 meses, 40 columnas esperadas, cero
toneladas nulas y cero toneladas negativas. Los valores extremos se conservaron:
la fuente no aporta evidencia suficiente para descartarlos automáticamente.

- [Metodología y definiciones](docs/methodology.md)
- [Validación y controles de calidad](docs/validation.md)
- [Notebook de calidad y priorización](notebooks/01_calidad_y_priorizacion.ipynb)

## Reproducción

Requiere Python 3.11 o superior.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
make pipeline PYTHON=.venv/bin/python
make test PYTHON=.venv/bin/python
make notebook PYTHON=.venv/bin/python
```

La ejecución del notebook se guarda en
`output/01_calidad_y_priorizacion.executed.ipynb`, un artefacto local
regenerable que no se versiona.

El pipeline descarga aproximadamente 43 MB desde la fuente oficial. El XLSX
raw, el Parquet y el CSV detallado para Power BI son regenerables y se
mantienen fuera de Git; los marts agregados pequeños sí se publican para
facilitar la revisión.

## Estructura

```text
├── config/       # fuente, período y pregunta de negocio
├── data/         # manifiesto, perfil de calidad y marts publicables
├── docs/         # metodología y validación
├── notebooks/    # análisis ejecutable
├── output/       # capturas finales
├── powerbi/      # DAX, Power Query, tema y recursos visuales
├── src/          # pipeline Python
└── tests/        # pruebas automatizadas
```

## Fuente, período y licencias

Fuente: [Generación industrial de residuos no peligrosos 2024, RETC — Ministerio
del Medio Ambiente](https://datosretc.mma.gob.cl/gl/dataset/residuos/resource/e46088e6-eab2-4113-99a1-8c9895c15e56).

La base se publica bajo
[Open Data Commons Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/1-0/).
El código de este repositorio se distribuye bajo la [licencia MIT](LICENSE).
Los datos y el código mantienen licencias separadas.

## Limitaciones

- El alcance cubre enero–diciembre de 2024; no se construyó una serie
  multianual porque los archivos anteriores presentan diferencias de
  estructura y granularidad.
- El dataset no contiene costos, capacidad de gestores, distancias,
  emisiones evitadas, metas ni verificación del tratamiento final.
- El 22,5% interregional usa solo destinos conocidos dentro de Chile y no
  imputa la información faltante.
- Los rankings son descriptivos; no son metas regulatorias ni una evaluación
  de desempeño.

## Autor

**Jose Bustamante Salazar**

[GitHub](https://github.com/josebustamante-s)
