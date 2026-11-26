# Transferencias de residuos industriales en Chile

Análisis de las transferencias de residuos no peligrosos reportadas en SINADER
durante 2024. ¿En qué rubro y región conviene empezar a revisar las toneladas
enviadas a eliminación?

[Abrir el informe publicado en Power BI](https://app.powerbi.com/view?r=eyJrIjoiMTM4MDY2NmItYWM5Mi00MGNhLWJjMWUtZTBjZWRmNzU3YWU2IiwidCI6IjdhNTk5MDAyLTAwMWMtNDMyYy04NDZlLTFkZGNhOWY2YjI5OSIsImMiOjR9)

## Dónde empezaría

De **11,54 millones de toneladas reportadas**, **6,96 millones** figuran con
eliminación como tratamiento primario (**60,3 %**). Construcción encabeza el
ranking por volumen, con **2,50 millones de toneladas a eliminación**. Minería
aporta **867 mil toneladas** y registra una proporción mayor que la nacional
(**83,8 %**).

| Pregunta | Qué comparé | Qué revisaría primero |
| --- | --- | --- |
| ¿Dónde se concentra el volumen? | Toneladas a eliminación por rubro y región de origen. | Construcción, por su volumen. |
| ¿Qué parte de lo que reporta cada rubro figura a eliminación? | Toneladas a eliminación divididas por todas las toneladas del rubro. | La composición de Minería, que supera en 23,5 puntos porcentuales la referencia nacional. |
| ¿Cuánto depende la posición de un dato excepcional? | El ranking original y una simulación que excluye la mayor línea. | El registro de Construcción en Biobío, porque cambia la prioridad territorial. |

La mayor línea del archivo corresponde a **676.329 t de Construcción en
Biobío**. Al excluirla en la simulación, Construcción sigue primera con
**1,82 millones de toneladas** y **Antofagasta pasa por delante de Biobío**.
El informe conserva esa transferencia. Antes de evaluar alternativas de
gestión, confirmaría su unidad, establecimiento de origen y respaldo.
[Prueba de sensibilidad](docs/validation.md#concentración-y-valores-extremos)

## Informe y proyecto editable

Los filtros de rubro y región de origen actualizan las cifras, los rankings
y la serie mensual. Al seleccionar Minería, el **83,8 %** se calcula sobre
las toneladas de ese rubro. Al añadir Antofagasta, el denominador pasa al
total reportado por Minería en esa región y la proporción sube a **91,5 %**.

Vista nacional del diseño incluido en el [proyecto editable](powerbi/RETC.pbip).

![Vista nacional del diseño del informe](output/diseno-retc.svg)

Para abrir el proyecto editable, clona el repositorio, abre
`powerbi/RETC.pbip` en Power BI Desktop y selecciona **Actualizar**. Power
Query lee la hoja `Datos` del Excel oficial.

## Cómo se construyó

| Etapa | Implementación |
| --- | --- |
| Fuente | Excel oficial del Ministerio del Medio Ambiente. Cada fila representa una línea de transferencia declarada o estimada por un establecimiento, entre enero y diciembre de 2024. |
| Preparación | Python registra la huella SHA-256 del archivo, valida las 40 columnas y genera la tabla detallada y los resúmenes. Power Query carga el mismo Excel y quita las copias exactas de las filas antes de seleccionar los campos del modelo. |
| Medidas | DAX calcula toneladas y participaciones. Las participaciones conservan los filtros de rubro, región y mes, y retiran el filtro de tratamiento del denominador. |
| Comprobación | Las pruebas concilian el tonelaje antes y después de limpiar y los totales por mes, rubro y región. El notebook permite inspeccionar registros extremos y repetir la prueba de sensibilidad. |

El modelo conserva **241.656 líneas**, correspondientes a **9.108
establecimientos**, **19 rubros** y **16 regiones**. Se retiraron 31 copias
exactas adicionales, por 61,273 t. La valorización directa representa el
**35,7 %** del total y corresponde al tratamiento primario registrado.
Para estimar el resultado final del tratamiento o los costos harían falta
datos del gestor.

En el análisis territorial complementario, **22,5 %** de las toneladas con
destino informado en Chile se dirige a otra región. El denominador incluye
los registros con país Chile y región de destino conocida.

- [Metodología y definiciones](docs/methodology.md)
- [Validación y controles de calidad](docs/validation.md)
- [Notebook de calidad y priorización](notebooks/01_calidad_y_priorizacion.ipynb)
- [Consulta de Power Query](powerbi/power-query.m) · [Medidas DAX](powerbi/measures.dax) · [Tema de Power BI](powerbi/retc_theme.json)

## Reproducir el análisis

Requiere Python 3.11 o superior.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
make pipeline PYTHON=.venv/bin/python
make test PYTHON=.venv/bin/python
make notebook PYTHON=.venv/bin/python
```

El pipeline descarga el Excel oficial, de aproximadamente 43 MB. El Excel,
el Parquet detallado y el CSV para Power BI se generan localmente. Los
[resúmenes por mes, rubro y región](data/powerbi/) y el
[perfil de calidad](data/processed/quality_profile.json) están disponibles en
el repositorio.

## Fuente y licencias

[Generación industrial de residuos no peligrosos 2024](https://datosretc.mma.gob.cl/dataset/residuos/resource/e46088e6-eab2-4113-99a1-8c9895c15e56),
RETC del Ministerio del Medio Ambiente de Chile. Los datos se publican bajo
[ODbL](https://opendatacommons.org/licenses/odbl/1-0/) y el código bajo
[MIT](LICENSE).

**José Bustamante Salazar** · [GitHub](https://github.com/josebustamante-s)
