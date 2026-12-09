# Observatorio universitario GPR

El Observatorio compara cómo han evolucionado la Universitat Politècnica de València (UPV), el KTH Royal Institute of Technology de Estocolmo y la Chalmers University of Technology de Gotemburgo. Permite explorar la trayectoria de cada institución y contrastar sus cifras de matrícula, movilidad, recursos académicos, financiación e inserción laboral. El análisis se centra en la evolución y en las diferencias de cobertura entre las fuentes.

## Instalación y arranque

Ejecuta estos comandos desde la raíz del repositorio:

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Qué se puede explorar

El selector lateral permite cambiar de universidad o elegir **Comparar** conservando la sección abierta. El botón **Descargar CSV** exporta los datos de detalle con los filtros activos.

| Sección | Qué muestra |
|---|---|
| Resumen general | Media anual de cada indicador durante los periodos con dato y evolución por año o curso. Cada tarjeta indica el intervalo y el número de observaciones que entran en la media. |
| Movilidad internacional | Intercambios entrantes y salientes por curso. La UPV permite filtrar por centro y titulación. KTH y Chalmers ofrecen series institucionales. Las tres cubren de 2020-21 a 2024-25. |
| Recursos académicos | Personal docente e investigador y actividad doctoral según la fuente. En la UPV se puede explorar el personal por categoría, departamento y sexo. |
| Financiación | Ingresos y gastos institucionales en euros nominales. La comparación reúne los ejercicios comunes de 2019 a 2024. El perfil de Chalmers incluye también la financiación de docencia e investigación de 2015 a 2025. |
| Inserción laboral | Distribución del porcentaje de no desempleo por titulación y centro de la UPV y seguimiento de cohortes de titulados y doctores en Suecia. |

## Trabajo realizado

Se integraron datos de distintas instituciones conservando su unidad, población y periodo original. Para la UPV se cruzaron los registros de matrícula, movilidad y no desempleo por curso, código de titulación y centro. Para KTH se seleccionaron los totales institucionales publicados por UKÄ. Para Chalmers se reconstruyeron las series académicas y financieras anuales de 2015 a 2025 a partir de sus memorias y se sumaron las participaciones de otoño y de la primavera siguiente para obtener cada curso de movilidad. Los importes suecos se convirtieron con el tipo de cambio medio de cada ejercicio.

La aplicación, desarrollada con Streamlit, pandas y Plotly, reúne los tres perfiles y la comparación en cinco secciones. Al cambiar de institución, la interfaz adopta su color. Los datos se consultan localmente.

## Cómo interpretar las diferencias

- **Personal académico.** La comparación muestra los diez cursos comunes, de 2015-16 a 2024-25, en las tarjetas, la gráfica y su descarga. Las series individuales de KTH y Chalmers llegan a 2025-26. La UPV cuenta personas de todas las categorías en centros propios por curso. KTH cuenta al personal docente e investigador con y sin doctorado por año natural, que se representa en el curso que empieza ese año. Chalmers publica su propio recuento de docentes. [SIIU, personal de universidades públicas](https://estadisticas.ciencia.gob.es/jaxiPx/Tabla.htm?path=/Universitaria/RRHH/PDI/l0/&file=px_rrhh_pdi_pupr_sexo_edad_categoria_univ.px&L=0) · [UKÄ, indicador 8 de personal](https://statistik-api.uka.se/api/totals/8?university=30&year=2015).

- **Doctorado.** Las tres instituciones cubren 2015–2025. Para la UPV se usa la matrícula del SIIU por curso (avance en 2025-26), las tesis aprobadas de TESEO por año natural en 2015–2020 y las defensas de la Escuela de Doctorado en 2021–2025. KTH usa la serie revisada de doctorandos de otoño y el total anual de doctorados. [Matrícula SIIU](https://estadisticas.ciencia.gob.es/jaxiPx/Tabla.htm?path=/Universitaria/ESTU/DOC_MATRIC/l0/&file=px_estu_doc_matric_edad_rama_univ.px) · [TESEO](https://estadisticas.ciencia.gob.es/jaxiPx/Tabla.htm?path=/Universitaria/Tesis/2022/l0/&file=ETD302.px) · [UKÄ, doctorandos](https://statistik-api.uka.se/api/totals/137?university=30&year=HT2025) · [UKÄ, doctorados](https://statistik-api.uka.se/api/totals/141?university=30&year=2025).

- **Matrícula.** La UPV suma matrículas por titulación, KTH cuenta estudiantes registrados y Chalmers publica equivalentes a tiempo completo (HST). La comparación de matrícula usa los diez cursos comunes, de 2015-16 a 2024-25, tanto en las medias como en la gráfica. Los gráficos usan el curso académico como referencia. Las observaciones por año natural y semestre de otoño se sitúan en el curso que comienza ese año (2020 → 2020-21). Los valores siguen midiendo el periodo publicado por cada fuente.
- **Movilidad.** La UPV suma entradas en los registros disponibles. Para las salidas, la comparación usa el número institucional de estudiantes de grado y máster enviados por programa, ambos sexos y todos los destinos. El perfil por titulación conserva el porcentaje de titulados con movilidad. [SIIU, estudiantes salientes por universidad](https://estadisticas.ciencia.gob.es/jaxiPx/Tabla.htm?path=/Universitaria/INTERN/MOVIL/l0/&file=px_intern_movil_salientes_univ.px). KTH cuenta estudiantes enviados y recibidos. Chalmers suma participaciones semestrales, por lo que una persona puede aparecer en ambos semestres.
- **Financiación.** La UPV aporta su liquidación presupuestaria, KTH sus cuentas de actividad y Chalmers las cuentas consolidadas del grupo. En el perfil de Chalmers, docencia e investigación corresponden a la universidad. La tabla descargable incluye el cambio SEK/EUR aplicado.
- **Empleo.** La media de la UPV asigna el mismo peso a cada titulación-centro con dato. El indicador sueco de establecimiento laboral se refiere a doctores de la cohorte 2013–2018 observados tres años después de graduarse. Estas diferencias de población y seguimiento limitan la comparación directa.

## Fuentes

- UPV: tablas institucionales de matrícula, movilidad, personal, empleo y tesis, junto con las [cuentas anuales](https://www.upv.es/entidades/ger/download/19353) y las [estadísticas de la Escuela de Doctorado](https://www.upv.es/entidades/edoctorado/la-escuela-en-cifras/).
- KTH y Chalmers: estadísticas institucionales de [UKÄ](https://www.uka.se/), [informe de establecimiento laboral doctoral](https://www.uka.se/download/18.653ab7301938b09fa4bbc/1733817225075/Doktorsexaminerades%20etablering%20p%C3%A5%20arbetsmarknaden%20-%20Examinerade%202013-2020.pdf) y [seguimiento de titulados de KTH](https://www.kth.se/en/studies/explore-kth/future-and-career-1.598611).
- Chalmers: memorias institucionales, entre ellas las de [2016](https://chalmeriana.lib.chalmers.se/annual_report/Chalmers_arsb_2016/pdf/Chalmers-arsredovisning-2016.pdf), [2017](https://chalmeriana.lib.chalmers.se/annual_report/Chalmers_arsb_2017/pdf/Chalmers_Arsberattelse_2017.pdf), [2018](https://chalmeriana.lib.chalmers.se/annual_report/Chalmers_arsb_2018/pdf/Chalmers_Arsberattelse_2018.pdf), [2021](https://webbpublicering360.portal.chalmers.se/Extern/Home/Download?recordnor=850277%262022_03%261040273_1_1.PDF%26ex), [2022](https://webbpublicering360.portal.chalmers.se/Extern/Home/Download?recordnor=903234%262023_03%261114876_1_1.PDF%26ex), [2024](https://cms.www.chalmers.se/Media/okvnfvik/chalmers-ar-2024.pdf) y [2025](https://www.chalmers.se/om-chalmers/chalmers-i-siffror/aarsberattelse-och-hallbarhetsrapport/).
- Conversión monetaria: medias anuales de coronas suecas por euro. [Eurostat, tipos de cambio bilaterales](https://ec.europa.eu/eurostat/databrowser/view/ert_bil_eur_a/default/table?lang=en).

## Trabajo futuro

Una ampliación posible es estudiar perfiles institucionales mediante análisis de componentes principales (PCA) y agrupamiento (clustering). Para ello convendría ampliar el número de universidades y seleccionar indicadores con definiciones y coberturas comparables.

## Contenido de la entrega

| Archivo o carpeta | Contenido |
|---|---|
| [app.py](app.py) y [dashboard/](dashboard/) | Aplicación Streamlit, navegación, gráficos y carga de datos. |
| [data/processed/](data/processed/) | Las 31 tablas CSV que distribuye el observatorio. La aplicación lee estos archivos y detecta los cambios de contenido. |
| [data/observatorio.sqlite](data/observatorio.sqlite) | Base SQLite para consultar las mismas 31 tablas mediante SQL. Contiene 5.638 filas en total y corresponde a los CSV de esta entrega. |
| [requirements.txt](requirements.txt) y [.streamlit/](.streamlit/) | Dependencias y configuración visual de la aplicación. |
