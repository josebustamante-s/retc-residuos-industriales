# Validación y controles de calidad

## Veredicto

El dataset es **apto con cautelas para análisis exploratorio y priorización**.
No es suficiente para estimar impacto ambiental, cumplimiento, ahorro,
capacidad de tratamiento o resultado final de valorización.

## Perfil validado

| Control | Resultado |
| --- | ---: |
| Filas raw | 241.687 |
| Filas modeladas | 241.656 |
| Columnas esperadas | 40 de 40 |
| Meses | 12 de 12 |
| Regiones de origen | 16 |
| Rubros | 19 |
| Establecimientos | 9.108 |
| Toneladas modeladas | 11.538.524,7 |
| Toneladas nulas | 0 |
| Toneladas negativas | 0 |
| Filas con cero toneladas | 36 |

Los resultados se regeneraron desde el XLSX cuyo SHA-256 es
`d027976f501dba2d152bffb87734980d491ff9f18940394142079a2c0c97ffcb`.

## Hallazgos de calidad

### Copias exactas

Se detectaron 31 copias exactas adicionales. Suman 61,273 t, equivalentes al
0,00053% del tonelaje raw. El snapshot se preserva y las copias se excluyen del
modelo.

### Concentración y valores extremos

La mediana es 2,6 t por línea, el P99 es 659,18 t y el máximo es 676.329,2 t.
La línea máxima corresponde a Central Rucalhue, rubro construcción, región del
Biobío, tratamiento primario de eliminación y residuos de
construcción/demolición.

Dos líneas del mismo establecimiento en noviembre y diciembre suman
1.231.125,1 t y explican parte del aumento observado al cierre del año. No se
eliminan: la fuente no aporta evidencia suficiente para calificarlas como
error.

Como prueba de sensibilidad, al excluir solo la línea máxima construcción
mantiene el mayor volumen sectorial de eliminación, con 1.823.992,7 t. El
orden principal no depende exclusivamente de ese registro.

### Tratamiento

Una línea por 22,5144 t no informa tratamiento primario. Se conserva bajo
`Sin clasificación`; equivale aproximadamente al 0,0002% del total y se omite
solo de la leyenda del gráfico mensual para evitar ruido visual.

### Destino

679 líneas no informan región de destino y 129 no quedan identificadas como
destino Chile. El 22,5% interregional usa exclusivamente 11.264.995,2 t con
país Chile y región de destino conocida; no imputa los destinos faltantes.

## Reconciliaciones

- Total modelado = eliminación + valorización + recepción/almacenamiento +
  sin clasificación.
- Los marts mensuales, sectoriales y regionales se generan desde la misma
  tabla de hechos.
- Las participaciones DAX usan toneladas en el numerador y denominador.
- El filtro de tratamiento no altera el denominador de composición; los filtros
  por rubro y región sí lo hacen.
- Los resultados del README coinciden con `quality_profile.json` y
  `mart_resumen.csv`.

## Cobertura automatizada

Los tests comprueban:

- rechazo de cambios de esquema;
- rechazo de meses inválidos, toneladas nulas y negativas;
- exclusión exacta de duplicados;
- denominadores de valorización, eliminación e interregionalidad;
- reconciliación de los marts con la tabla de hechos;
- presencia de `pais_destino` en la salida detallada para Power BI.

El perfil generado en `data/processed/quality_profile.json` documenta además
cobertura, valores extremos, concentración, faltantes y dominios observados.
