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

Auditoría y selección de fuentes completadas. Implementación y validación en curso.
