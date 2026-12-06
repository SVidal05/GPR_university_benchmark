# Observatorio universitario GPR

## Auditoría inicial

La entrada Streamlit concentra cinco secciones y dos perfiles. Pandas consume tablas locales validadas por esquema y Plotly dibuja los agregados. Los notebooks generan datos de UPV y los scripts reproducen la integración de empleo y las exportaciones de UKÄ. El único test previo reproduce la transformación de KTH. Los originales y sus transformaciones se conservan.

| Área | Hallazgo | Criterio de aceptación |
|---|---|---|
| Orientación | Dos grupos de botones compiten con un título genérico en inglés. | Institución, sección y unidad identificables al entrar. |
| Lectura | Etiquetas largas de centro en gráficos estrechos. Leyendas y cifras compiten por espacio. | Etiquetas legibles, valores completos accesibles y controles utilizables a 390 px. |
| Datos | La comparativa está acoplada a dos universidades. Investigaciones ya procesadas quedan fuera de la interfaz. | Tres instituciones con datos trazables y comparaciones que conserven periodo y población. |
| Exploración | Los CSV filtrados requieren descarga para consultar filas. Algunas cargas fallidas dejan paneles vacíos. | Vista previa de registros, descarga consistente y mensajes de recuperación. |
| Mantenimiento | Tema visual repartido entre CSS, configuración y figuras. Sin recorrido automatizado de la interfaz. | Patrones compartidos y pruebas de navegación reales. |

## Plan de ejecución

1. Confirmar el remoto, aislar el trabajo en una rama y registrar el diagnóstico.
2. Contrastar las cifras de Chalmers y empleo KTH con publicaciones originales. Registrar unidades, población y periodo junto a los datos.
3. Diseñar una cabecera editorial, navegación persistente y una jerarquía común de métricas, gráficos y tablas.
4. Integrar todas las secciones y ampliar la comparación donde las definiciones lo permitan. Mantener el análisis detallado de UPV.
5. Validar interacciones, filtros y descargas. Revisar capturas en escritorio, tableta y móvil y corregir los defectos observados.
6. Ejecutar regresión ETL, linter y compilación. Publicar los commits únicamente en la rama del remoto confirmado.

## Seguimiento

Las seis fases del plan se han ejecutado. La rama de entrega es `codex/observatorio-universitario`.

| Revisión visual | Hallazgo | Cambio comprobado |
|---|---|---|
| Escritorio, 1280 px | La barra de herramientas competía con la identidad y la cabecera ocupaba demasiado alto. | Barra mínima, cabecera más compacta y evolución de matrícula integrada en el resumen. |
| Tableta, 980 px | Etiquetas truncadas y barras horizontales estrechas. Magnitudes muy dispares en el resumen de Chalmers. | Ajuste de tarjetas, gráficos apilados a anchuras intermedias y selector de serie histórica. |
| Móvil, 390 px | El acceso al menú era solo un símbolo. | Control «Explorar» y navegación verificada en las cinco secciones. |
| Regresión final, 1440 y 390 px | Cambiar de sección desde una tabla podía dejar al usuario a mitad de la página. | Restauración del inicio al navegar. La prueba comprueba la posición en las 40 combinaciones de sección, perfil y tamaño. |

## Resultado de QA

- Cuatro pruebas automáticas aprobadas. Cubren la regeneración de los CSV de KTH, los esquemas de las tablas publicadas, las fuentes ausentes o inválidas y la agregación de intercambios de Chalmers.
- Playwright recorrió los tres perfiles y la comparación en escritorio y móvil. Verificó la ausencia de excepciones, el contenido de cada sección y el ancho del documento.
- El recorrido seleccionó un curso y un centro de UPV, abrió el detalle, descargó el CSV y contrastó los registros con la fuente.
- Ruff y la compilación Python finalizaron correctamente. Las capturas finales se guardaron en [docs/capturas](docs/capturas/).

## Cobertura pendiente

La movilidad de las tres universidades cubre 2020-21 a 2024-25. Chalmers dispone de datos académicos y financieros anuales de 2015 a 2025. Una comparación longitudinal de empleo requiere cohortes equivalentes y una ventana de seguimiento común. Para UPV, el desglose presupuestario descargado por capítulo llega a 2019 y la liquidación institucional a 2024. [Series históricas y fuentes de Chalmers](data/processed/chalmers/README.md)

## Comparativa de gastos de 2019 a 2024

Se incorporaron los gastos consolidados de Chalmers y su conversión al cambio medio de cada año. Playwright verificó las tres series, los seis ejercicios y las leyendas en las gráficas de ingresos y gastos en escritorio y móvil. [Fuentes y criterio contable](data/processed/chalmers/README.md) · [Capturas](docs/capturas/README.md)

## Gráficas compartidas de las cinco secciones

Cada gráfica de Comparar reúne las tres instituciones. La matrícula conserva el curso original y se sitúa en el año de cierre. La movilidad saliente tiene un segundo eje para el porcentaje de la UPV. Las distribuciones de empleo por titulación y centro pueden consultarse desde el perfil UPV.

La serie doctoral de la UPV suma dedicación completa y parcial en matrícula y toma la columna Defensas para los títulos, con el año que publica la escuela. [Matrícula por dedicación](https://e.infogram.com/d54bb564-4160-42f1-b56d-55315ceef742) · [Defensas](https://e.infogram.com/0be6a9fb-24bc-4492-bead-c9a54bdaba33) · [Escuela de Doctorado](https://www.upv.es/entidades/edoctorado/la-escuela-en-cifras/)
