# GPR University Benchmark — KTH exclusivamente

Este paquete complementa los datos de UPV que ya existen en https://github.com/SVidal05/GPR_university_benchmark/tree/main/data/processed. No incluye CSV de UPV, comparativas calculadas, gráficos ni cambios en GitHub.

## Archivos y uso

| Archivo KTH | Periodo | Contenido | Correspondencia UPV en GitHub |
|---|---|---|---|
| kth_matricula.csv | 2015-16 a 2024-25 | Estudiantes registrados de grado y máster | upv_matricula_anual.csv; tendencias con reservas |
| kth_hst.csv | 2015-16 a 2024-25 | Estudiantes equivalentes a tiempo completo oficiales | No existe HST oficial en el repositorio; no equiparar a matrícula |
| kth_pdi.csv | 2020–2024 | Personal docente e investigador, personas, no FTE | upv_pdi_anual.csv; categorías distintas |
| kth_movilidad_entrante.csv | 2020-21 a 2024-25 | Estudiantes de intercambio recibidos | numero_estudiantes_intercambio_recibidos.csv; datos por título, cobertura parcial |
| kth_movilidad_saliente.csv | 2020-21 a 2024-25 | Estudiantes de intercambio enviados | porcentaje_alumnos_hicieron_intercambio.csv NO es equivalente: porcentaje de titulados que hicieron intercambio |
| kth_economia_anual.csv | 2015–2025 | Ingresos y gastos contables, desglose y conversión a EUR | upv_presupuesto_anual.csv (2015–2019); gasto presupuestario no equivale a gasto contable |
| kth_doctorandos.csv | HT2020–HT2024 | Doctorandos en semestre de otoño | Sin homólogo en repositorio |
| kth_doctorados.csv | 2020–2024 | Títulos doctorales concedidos | promedio_contribuciones_cien_tesis.csv NO es equivalente |
| kth_financiacion_investigacion.csv | 2020–2024 | Ingresos de investigación y formación doctoral | Sin homólogo en repositorio |

## Formato e integración
CSV UTF-8 con BOM, coma como separador, punto decimal. UNIVERSIDAD=KTH. CURSO=AAAA-AA; AÑO=año natural; SEMESTRE=HTAAAA (otoño). No sumar filas de años distintos para obtener un total anual. Los datos se mantienen a nivel institucional; no inventar desgloses por titulación o centro. Para ratios exploratorias, unir el año de inicio de CURSO con AÑO y explicitarlo. Los recuentos PDI no son equivalentes a jornadas completas. La UPV excluye intercambio entrante de la matrícula por título; no asumir idéntica población en KTH. Los indicadores sin homólogo se pueden mostrar individualmente. No hay serie KTH de empleabilidad equivalente a upv_no_desempleo_anual.csv.

## Fuentes
UKÄ: https://statistik-www.uka.se/export/ (totales institucionales de KTH, sin sumar categorías). Economía: https://statistik-www.uka.se/ekonomi/index.php?indicator=resultatrakning (archivo original resultatrakning.xlsx). Las columnas KSEK son miles de coronas suecas; EUR = KSEK * 1000 / SEK_POR_EUR. tipos_cambio.csv conserva los tipos medios anuales del paquete anterior, procedentes de Eurostat/BCE (ert_bil_eur_a), redondeados a tres decimales. Euros nominales; no ajustados por inflación ni poder adquisitivo. GASTO_NO_FINANCIERO_EUR = GASTO_TOTAL_EUR - GASTOS_FINANCIEROS_EUR. No es equivalente exacto al gasto presupuestario UPV.

## Trazabilidad de las exportaciones UKÄ
- Matrícula: 2026-11-17-d74bc908d596_119.csv
- HST: 2026-11-25-79de48c865dd_34.csv
- PDI: 2026-11-17-238e14591591_58.csv
- Movilidad entrante: 2026-11-17-da9f01df918d_61.csv
- Movilidad saliente: 2026-11-17-d40cfca88ce7_63.csv
- Doctorandos: 2026-11-17-ba00f22d3bce_46.csv
- Doctorados: 2026-11-17-f7dba5d3e7c1_141.csv
- Financiación: 2026-11-17-1a8187dee837_20.csv

Esta entrega reutiliza las series limpias de KTH del paquete final anterior. Los ocho CSV estadísticos se han contrastado con sus exportaciones originales; se verifica la unicidad de los periodos y ausencia de valores vacíos. La economía y los tipos de cambio se conservan de la revisión anterior, sin nueva auditoría de la fuente financiera.
