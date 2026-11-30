# GPR University Benchmark — Datos de KTH

## 1. Objetivo y alcance

Datos institucionales del Real Instituto de Tecnología de Estocolmo (Kungliga Tekniska högskolan, KTH) para ampliar el dashboard de UPV a otras universidades tecnológicas europeas. La carpeta `data/processed/kth/` contiene nueve series de indicadores y una tabla auxiliar de tipos de cambio. No contiene resultados de comparaciones ni rankings. Los datos UPV se conservan en `data/processed/`.

## 2. Fuentes y extracción

- **UKÄ (Universitetskanslersämbetet)**, autoridad sueca de educación superior: [exportación personalizada](https://statistik-www.uka.se/export/). Seleccionar `Kungl. Tekniska högskolan`, el intervalo indicado y los totales (`Totala värdet`) de las dimensiones disponibles.
- **Economía UKÄ:** [Resultaträkning — cuenta de resultados](https://statistik-www.uka.se/ekonomi/index.php?indicator=resultatrakning). Original: `resultatrakning.xlsx`.
- **Tipos de cambio:** [Eurostat, ert_bil_eur_a](https://ec.europa.eu/eurostat/databrowser/view/ert_bil_eur_a/default/table?lang=en) y [BCE](https://data.ecb.europa.eu/). Tipos medios anuales SEK por EUR, conservados del paquete previo, redondeados a tres decimales. No se han vuelto a contrastar con el proveedor en esta revisión.
- **Referencia UPV:** [CSV del repositorio](https://github.com/SVidal05/GPR_university_benchmark/tree/main/data/processed).

### Inventario de exportaciones estadísticas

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

## 3. Limpieza y transformación

1. Leer las exportaciones estadísticas con codificación UTF-8 con BOM, separador `;` y coma decimal.
2. Conservar los totales de KTH ya seleccionados en el portal; eliminar las dimensiones constantes que no aportan desgloses al resultado. No agregar grupos de materias, sexos o edades.
3. Normalizar `Tidsperiod`: retirar el envoltorio de Excel `="..."`, convertir `2015/16` a `2015-16`, mantener años naturales como enteros y semestres `HTAAAA` como texto.
4. Renombrar `Lärosäte` a `UNIVERSIDAD` (valor `KTH`) y `Värde` a la métrica correspondiente. Convertir coma decimal a punto y ordenar cronológicamente.
5. Exportar CSV UTF-8 con BOM, separador coma y punto decimal. No imputar, interpolar ni suavizar datos. No convertir recuentos de personas en equivalentes a tiempo completo.
6. Para la economía, filtrar `Lärosäte` por KTH y `År` entre 2015 y 2025, seleccionar `Post` (partida) y la columna `Totalt`, y pivotar a una fila por año. No sumar subtotales con partidas componentes. Unir tipos de cambio por año y calcular euros.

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

## 4. Diccionario de variables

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
| GASTO_TOTAL, GASTO_PERSONAL, GASTO_INSTALACIONES, OTROS_GASTOS_OPERATIVOS, GASTOS_FINANCIEROS, AMORTIZACIONES, INGRESOS_TOTALES | Partidas contables definidas arriba; sufijo `_KSEK` = miles SEK, `_EUR` = euros |
| GASTO_NO_FINANCIERO_EUR | Gastos de actividad excluidos los financieros, euros |

`tipos_cambio.csv` contiene únicamente AÑO y SEK_POR_EUR. Los valores con decimales en recuentos no implican personas fraccionarias; HST sí admite fracciones.

## 5. Comparabilidad con UPV

| Indicador | CSV UPV en `data/processed/` | Uso recomendado |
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

## 6. Integración en el dashboard

- Leer `data/processed/kth/` mediante `Path` y `pandas.read_csv(..., encoding="utf-8-sig")`; mantener las rutas de UPV actuales.
- Para comparaciones por curso, unir por `CURSO` y restringir a periodos comunes. Para ratios exploratorias con PDI o economía, extraer el año inicial de CURSO y unir con AÑO; explicitar que se aproxima la correspondencia entre curso académico y año natural.
- Matrículas por PDI es una ratio orientativa, no una medida exacta de carga docente. No mezclar HST de una universidad con matrículas de la otra.
- Conservar indicadores no equivalentes en gráficos individuales. No inventar centros o titulaciones de KTH, ni rellenar huecos para forzar PCA o clustering. Con dos instituciones, un clustering institucional tiene utilidad limitada.

## 7. Validación y reproducibilidad

Se contrastan los ocho CSV estadísticos con sus exportaciones originales, el contenido de las partidas financieras con la hoja de resultados y las fórmulas de conversión con los tipos de cambio almacenados. Los controles se resumen al final. No se ha ejecutado el dashboard ni se ha auditado de nuevo la metodología de cada indicador en las fuentes web. La fecha exacta de descarga del Excel financiero y los tipos de cambio no consta en el nombre del archivo.

Para reproducir: descargar los indicadores anteriores con los filtros y periodos indicados, conservar las exportaciones sin cambios (idealmente `data/raw/kth/`), aplicar el procedimiento de la sección 3 y comprobar los resultados con los controles de la sección 7. Los originales no están necesariamente versionados en GitHub: su inclusión es recomendable, no un cambio ya realizado. Las revisiones futuras de UKÄ pueden modificar cifras históricas.

### Controles ejecutados sobre el paquete final (30/11/2026)

| Archivo | Filas | Periodos únicos, sin nulos | Contraste con original |
|---|---:|---|---|
| kth_matricula.csv | 10 | Sí | Coincide |
| kth_hst.csv | 10 | Sí | Coincide |
| kth_pdi.csv | 5 | Sí | Coincide |
| kth_movilidad_entrante.csv | 5 | Sí | Coincide |
| kth_movilidad_saliente.csv | 5 | Sí | Coincide |
| kth_doctorandos.csv | 5 | Sí | Coincide |
| kth_doctorados.csv | 5 | Sí | Coincide |
| kth_financiacion_investigacion.csv | 5 | Sí | Coincide |
| kth_economia_anual.csv | 11 | Sí | Coincide (77 importes) |
| tipos_cambio.csv | 11 | Sí | Fuente externa no revalidada |

- Diferencia máxima entre importes convertidos y fórmula con tipo almacenado: 0.000000 EUR.
- Diferencia máxima entre gastos totales y suma de las cinco partidas: 1 KSEK (no se modifica el total oficial).
- Tipos de cambio coherentes entre archivos: sí.
