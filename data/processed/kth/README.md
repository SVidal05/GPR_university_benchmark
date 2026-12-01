# KTH — Datos institucionales

Series anuales de grado y máster, personal, movilidad, economía e investigación para el benchmarking de universidades. Los datos se publican a nivel institucional, no por centro o titulación. Los CSV de UPV están en [`../`](../).

## Comparabilidad con UPV

| Indicador | CSV UPV en [`../`](../) | Uso recomendado |
|---|---|---|
| Matrícula | `upv_matricula_anual.csv` | Tendencias y magnitudes aproximadas; UPV suma matrículas por título y excluye intercambio entrante. No afirmar equivalencia de personas únicas. |
| HST | Sin equivalente en el repositorio | Mostrar KTH individualmente; no comparar HST con matrículas. Si se incorpora la estimación UPV basada en créditos medios, etiquetarla como estimación. |
| PDI | `upv_pdi_anual.csv` | Comparación orientativa de recuentos; categorías y dedicaciones distintas. |
| Movilidad entrante | `numero_estudiantes_intercambio_recibidos.csv`, `upv_titulaciones_eda.csv` | Comparación aproximada solo tras agregar datos disponibles por curso y documentar cobertura y población. Vacío no equivale a cero. |
| Movilidad saliente | `porcentaje_alumnos_hicieron_intercambio.csv` | No equivalente: UPV porcentaje de titulados que hicieron intercambio; KTH recuento de enviados por curso. Mostrar por separado. |
| Economía | `upv_presupuesto_anual.csv`, `upv_presupuesto.csv` | Periodo común 2015–2019 con los archivos actuales. Gasto contable KTH no equivale a obligaciones presupuestarias UPV. Mostrar tendencias separadas o incorporar cuentas contables homogéneas. |
| Doctorandos, doctorados y financiación investigadora | Sin homólogo directo | Mostrar KTH individualmente. |
| Contribuciones por tesis | `promedio_contribuciones_cien_tesis.csv` | No comparar con títulos doctorales ni financiación. |
| Empleabilidad | `upv_no_desempleo_anual.csv` | No hay equivalente KTH; la media UPV entre titulaciones no es una tasa institucional de personas. |

## Avisos de interpretación

- Matrícula: de 17.917 en 2022-23 a 22.449 en 2023-24 (+25,3 %). No se ha establecido la causa ni descartado un cambio de cobertura o definición; no atribuirlo automáticamente a crecimiento real.
- Movilidad entrante: de 320 en 2020-21 a 820 en 2021-22. El contexto pandémico es una posible explicación, no una causa verificada.
- Movilidad entrante de 2022-23 a 2024-25: 940, 1.000 y 1.050. Son los valores de la exportación; no se ha verificado si UKÄ aplica redondeo o supresión estadística. No se han suavizado ni corregido.

## Fuentes

- [UKÄ — Exportación personalizada](https://statistik-www.uka.se/export/): seleccionar KTH (`Kungl. Tekniska högskolan`) y totales de las dimensiones disponibles.
- [UKÄ — Resultaträkning](https://statistik-www.uka.se/ekonomi/index.php?indicator=resultatrakning): cuenta de resultados, `resultatrakning.xlsx`.
- [Eurostat — tipos de cambio anuales](https://ec.europa.eu/eurostat/databrowser/view/ert_bil_eur_a/default/table?lang=en) / [BCE](https://data.ecb.europa.eu/): tabla auxiliar SEK por EUR, con valores a tres decimales. Se conserva la tabla numérica utilizada para la conversión; no se dispone de su descarga original del proveedor ni se ha verificado de nuevo contra este.
- Exportaciones archivadas en [`data/raw/kth`](../../raw/kth/). Las fechas proceden de sus nombres. El título del indicador se documenta a partir de la selección realizada en UKÄ; no viene incorporado en el CSV.

### Indicadores y exportaciones

Las fechas de la tabla proceden del nombre de cada exportación original. Los nombres suecos identifican los indicadores utilizados durante la recopilación; el CSV exportado contiene dimensiones y valores, no el título del indicador. Los filtros se han contrastado con las dimensiones de los originales disponibles. Las dimensiones vacías en estos archivos corresponden a la extracción agregada, no a valores ausentes de la métrica.

| Archivo procesado | Indicador UKÄ | Periodo | Original (exportación) |
|---|---|---|---|
| `kth_matricula.csv` | Registrerade studenter per ämnesgrupp (läsår) | 2015/16–2024/25 | `2026-11-17-d74bc908d596_119.csv` |
| `kth_hst.csv` | HST per utbildningsnivå och ämnesgrupp | 2015/16–2024/25 | `2026-11-25-79de48c865dd_34.csv` |
| `kth_pdi.csv` | Forskande och undervisande personal (individer) enl. forskningsämnesindelning | 2020–2024 | `2026-11-17-238e14591591_58.csv` |
| `kth_movilidad_entrante.csv` | Inresande utbytesstudenter | 2020/21–2024/25 | `2026-11-17-da9f01df918d_61.csv` |
| `kth_movilidad_saliente.csv` | Utresande utbytesstudenter | 2020/21–2024/25 | `2026-11-17-d40cfca88ce7_63.csv` |
| `kth_doctorandos.csv` | Doktorander enligt forskningsämnesindelning och försörjningsform | HT2020–HT2024 | `2026-11-17-ba00f22d3bce_46.csv` |
| `kth_doctorados.csv` | Doktorsexamina enl. forskningsämnesindelning | 2020–2024 | `2026-11-17-f7dba5d3e7c1_141.csv` |
| `kth_financiacion_investigacion.csv` | Intäkter till forskning och utbildning på forskarnivå per finansiär | 2020–2024 | `2026-11-17-1a8187dee837_20.csv` |

### Filtros específicos

Todos los archivos contienen únicamente KTH. Sexo y edad son `Total` cuando existen esas dimensiones. Matrícula: todas las materias (área, subárea y grupo). HST: además, todos los niveles educativos del indicador. PDI: todas las categorías de contratación y áreas/grupos de investigación. Movilidad: todos los países y programas de intercambio. Doctorandos: todas las formas de financiación y áreas/grupos/materias de investigación, solo semestre de otoño. Doctorados: todas las áreas/grupos/materias de investigación. Financiación: todos los financiadores y grupos de financiadores. No se suman desgloses de una misma población.

## Diccionario de variables

| Columna | Unidad / significado |
|---|---|
| UNIVERSIDAD | Identificador institucional, KTH |
| CURSO | Curso académico AAAA-AA; primer año = inicio |
| AÑO | Año natural |
| SEMESTRE | HTAAAA = semestre de otoño |
| ALUMNOS_REGISTRADOS | Recuento de estudiantes registrados en enseñanza de grado y máster según UKÄ; no HST |
| HST_OFICIAL | Estudiantes equivalentes a tiempo completo; 60 créditos anuales equivalen a una unidad de carga académica |
| PDI_TOTAL_PERSONAS | Recuento de personal docente e investigador según categorías UKÄ; no FTE |
| MOVILIDAD_ENTRANTE | Estudiantes de intercambio recibidos en el curso |
| MOVILIDAD_SALIENTE | Estudiantes de intercambio enviados en el curso |
| DOCTORANDOS_HT | Doctorandos del semestre de otoño, no suma anual |
| TITULOS_DOCTORADO | Títulos doctorales concedidos durante el año |
| INGRESOS_INVESTIGACION_KSEK / EUR | Ingresos para investigación y formación doctoral, en miles SEK / euros |
| SEK_POR_EUR | Coronas suecas por euro, media anual |
| GASTO_TOTAL, GASTO_PERSONAL, GASTO_INSTALACIONES, OTROS_GASTOS_OPERATIVOS, GASTOS_FINANCIEROS, AMORTIZACIONES, INGRESOS_TOTALES | Partidas contables de la cuenta de resultados; sufijo `_KSEK` = miles SEK, `_EUR` = euros |
| GASTO_NO_FINANCIERO_EUR | Gastos de actividad excluidos los financieros, euros |

`tipos_cambio.csv` contiene únicamente AÑO y SEK_POR_EUR. Los valores con decimales en recuentos no implican personas fraccionarias; HST sí admite fracciones.

### Correspondencia de partidas económicas

| Post (original sueco) | Columna procesada (miles SEK) |
|---|---|
| Verksamhetens kostnader | GASTO_TOTAL_KSEK |
| Personalkostnader | GASTO_PERSONAL_KSEK |
| Lokalkostnader | GASTO_INSTALACIONES_KSEK |
| Övriga driftskostnader | OTROS_GASTOS_OPERATIVOS_KSEK |
| Finansiella kostnader | GASTOS_FINANCIEROS_KSEK |
| Avskrivningar och nedskrivningar | AMORTIZACIONES_KSEK |
| Verksamhetens intäkter | INGRESOS_TOTALES_KSEK |

`INGRESOS_TOTALES` y `GASTO_TOTAL` se refieren a los ingresos y costes de actividad de la cuenta de resultados, no a todos los flujos presupuestarios o transferencias de la institución. La financiación de investigación no se suma de nuevo a los ingresos totales.

**Conversión:** `importe_EUR = importe_KSEK * 1000 / SEK_POR_EUR`. Se aplica a las siete partidas anteriores y a los ingresos de investigación. `GASTO_NO_FINANCIERO_EUR = GASTO_TOTAL_EUR - GASTOS_FINANCIEROS_EUR`. Euros nominales; no ajustados por inflación ni paridad de poder adquisitivo.

## Reproducción

Desde la raíz del repositorio:

```bash
pip install -r requirements-kth.txt
python notebooks/scripts/build_kth.py
python -m unittest discover -s notebooks/tests -p test_kth.py
```

El [script ETL](../../../notebooks/scripts/build_kth.py) filtra los totales, normaliza periodos y valores, transforma las partidas contables, convierte a EUR y valida cobertura, duplicados y sumas. Los CSV usan UTF-8 con BOM, coma como separador y punto decimal. No se imputan valores. El [test](../../../notebooks/tests/test_kth.py) regenera los diez CSV en una carpeta temporal y los contrasta con los publicados. Para ampliar los periodos o cambiar las exportaciones, actualizar la configuración del script y los tipos de cambio.
