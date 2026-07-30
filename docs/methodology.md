# Metodología y definiciones

## Alcance

El proyecto analiza las transferencias declaradas o estimadas por
establecimientos industriales de Chile entre enero y diciembre de 2024. Su
objetivo es priorizar rubros y regiones para un diagnóstico posterior; no mide
tratamiento final, cumplimiento, ahorro ni impacto ambiental.

## Fuente controlante

- Dataset: **Generación industrial de residuos no peligrosos**.
- Organismo: Registro de Emisiones y Transferencias de Contaminantes (RETC),
  Ministerio del Medio Ambiente.
- Recurso: año 2024.
- [Página oficial del recurso](https://datosretc.mma.gob.cl/gl/dataset/residuos/resource/e46088e6-eab2-4113-99a1-8c9895c15e56).
- Licencia de la base: Open Data Commons Open Database License (ODbL).

El pipeline conserva localmente el XLSX original y registra URL, fecha de
descarga, tamaño y SHA-256 en `data/raw/manifest.json`.

## Grano

Una fila raw es una **línea de transferencia declarada o estimada por un
establecimiento industrial**. No representa necesariamente:

- un residuo físico único;
- una cantidad producida una sola vez;
- tratamiento final confirmado;
- cumplimiento normativo;
- costo, ahorro o emisión evitada.

`tipo_recepcion = 2` en todo el snapshot analizado. La documentación y el
dashboard se refieren por ello a transferencias reportadas, no a generación
física única.

## Transformaciones

1. Validación exacta de las 40 columnas esperadas.
2. Control de año 2024, meses 1–12 y toneladas no nulas ni negativas.
3. Preservación del raw sin modificar.
4. Exclusión analítica de 31 copias exactas adicionales. Suman 61,273 t, el
   0,00053% del tonelaje raw.
5. Conservación de las 36 líneas con cero toneladas.
6. Tratamiento primario nulo etiquetado como `Sin clasificación`.
7. Región de destino nula etiquetada como `Destino no informado`.
8. Clasificación interregional solo cuando país y región de destino están
   informados, el país es Chile y la región difiere del origen.
9. Generación de una tabla de hechos, cuatro marts dimensionales, un resumen
   nacional y un perfil de calidad.

No se eliminan ni truncan valores extremos automáticamente.

## Modelo para Power BI

| Campo | Tipo | Uso |
| --- | --- | --- |
| `fecha_mes` | fecha | Tendencia mensual |
| `id_establecimiento` | entero | Conteo distinto |
| `rubro` | texto | Comparación sectorial |
| `region_origen` | texto | Comparación territorial |
| `toneladas` | decimal | Medida aditiva |
| `tratamiento_n1` | texto | Tratamiento primario informado |
| `region_destino` | texto | Trazabilidad territorial |
| `pais_destino` | texto | Delimitación de destinos en Chile |
| `destino_region_informada` | booleano | Control del denominador logístico |
| `es_destino_chile` | booleano | Control del denominador logístico |
| `es_interregional_chile` | booleano | Flujo entre regiones chilenas |

El modelo semántico usa una tabla de hechos denominada `Transferencias`. Las
medidas DAX remueven únicamente el filtro de tratamiento cuando calculan
participaciones; los filtros por rubro y región se conservan.

## Definiciones de métricas

### Toneladas reportadas

`SUM(toneladas)`

Volumen declarado o estimado en las líneas modeladas. Es throughput reportado,
no generación física única.

### Eliminación informada

`toneladas con tratamiento primario Eliminación / toneladas reportadas`

Dimensiona el flujo no clasificado como valorización directa. No indica por sí
solo una infracción ni una oportunidad económica realizable.

### Valorización directa

`toneladas con tratamiento primario Valorización / toneladas reportadas`

El denominador incluye eliminación, valorización, recepción/almacenamiento y la
fracción mínima sin clasificación. No equivale a reciclaje efectivo ni
circularidad final.

### Flujo interregional Chile

`toneladas con destino en otra región chilena / toneladas con país Chile y región de destino conocida`

Es una señal de trazabilidad territorial. No mide distancia, costo, capacidad
ni eficiencia del transporte.

### Establecimientos

`DISTINCTCOUNT(id_establecimiento)`

Conteo de establecimientos presentes bajo los filtros activos. No se suma entre
meses, rubros o regiones.

## Decisiones analíticas

- Se usa un solo año completo porque el archivo 2023 presenta diferencias de
  estructura y granularidad que requieren una armonización separada.
- La entrega principal es una página ejecutiva: privilegia la decisión de
  dónde profundizar por sobre un catálogo exhaustivo.
- Se comparan volumen y composición de tratamiento por separado; no se crea un
  puntaje ponderado sin costos, metas o evidencia para justificar los pesos.
- Las referencias nacionales son descriptivas, no metas regulatorias.
- Se excluyen solo copias exactas adicionales y se conservan los outliers.

## Arquitectura

```text
RETC XLSX
  -> descarga y manifiesto SHA-256
  -> validación y normalización Python
  -> fact_transferencias_2024.parquet
  -> marts CSV y perfil de calidad
  -> notebook, Power Query, DAX y Power BI
```

La consulta M replica la carga web y las reglas esenciales. El pipeline Python
es la implementación controlante para pruebas, perfil de calidad y generación
de artefactos.
