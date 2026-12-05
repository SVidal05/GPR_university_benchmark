# GPR University Benchmark

## Descripción del proyecto

**GPR University Benchmark** es un proyecto de ciencia de datos cuyo objetivo es analizar y comparar universidades tecnológicas europeas mediante indicadores de internacionalización, recursos académicos, financiación y actividad investigadora.

El proyecto busca identificar diferencias y similitudes entre instituciones, estudiando cómo distribuyen sus recursos y desarrollan sus actividades académicas e investigadoras, sin establecer rankings de calidad universitaria.

## Observatorio universitario

El dashboard ofrece perfiles de UPV, KTH y Chalmers y una vista de comparación. El selector lateral conserva la sección al cambiar de institución. Los registros de las tablas se pueden consultar y descargar como CSV con los filtros activos.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

[Capturas de escritorio y móvil](docs/capturas/) · [Auditoría y validación](ROADMAP.md)

## Exploración de no desempleo

El notebook `notebooks/DataXplorNoDesempleo.ipynb` contiene la exploración ejecutada
de los seis CSV de `data/raw/NoDesempleo`: calidad, descriptivos, evolución,
distribuciones, comparaciones por centro y titulación, panel común y cobertura.
Puede ejecutarse desde la raíz o desde `notebooks/` en un entorno Jupyter con
las dependencias de `requirements.txt` e IPython.

Para regenerar los CSV sin ejecutar Jupyter, desde la raíz:

```bash
python notebooks/scripts/build_no_desempleo.py
streamlit run app.py
```

El proceso exporta en `data/processed/`:

- `upv_no_desempleo.csv`: detalle con archivo de origen.
- `upv_no_desempleo_anual.csv`: descriptivos por curso.
- `upv_no_desempleo_fuentes.csv`: inventario de archivos y codificaciones.
- `upv_titulaciones_integrado.csv`: unión externa con la tabla existente de
  movilidad y matrícula, validada por curso, RUCT, titulación y centro. Completa
  matrícula desde `upv_matricula.csv` cuando existe correspondencia exacta.
- `cobertura_no_desempleo.csv`: disponibilidad sobre las claves de esa unión.

La sección **No desempleo** del dashboard ofrece filtros, evolución, distribución,
medias por centro y descarga. Los datos actuales incluyen 593 porcentajes y 897 filas en
la unión, de 2019-20 a 2024-25. Las otras 304 filas no tienen este indicador.
En 2019-20 el universo integrado solo contiene las claves de no desempleo.

Sin tamaños de muestra, las medias son simples entre titulaciones-centro y no
tasas globales de personas. No desempleo no equivale necesariamente a empleo.
Se conservan ceros y valores de 100%; no se imputan ausentes ni se pondera por
matrícula. La población encuestada y el momento de medición requieren consultar
la metodología de la fuente antes de interpretar estos valores como inserción laboral.

## Cobertura y fuentes

- **UPV.** Matrícula, PDI, movilidad, contribuciones por tesis y no desempleo proceden de las tablas del proyecto. La liquidación de gastos e ingresos se amplía con los totales oficiales de 2019–2024. Para 2019 la serie por capítulos original difiere en tres céntimos del total publicado. El gráfico de liquidación usa el total oficial y el detalle conserva el archivo original. [Cuentas anuales de 2024, liquidación de gastos, cuadro 1, e ingresos, cuadro 3](https://www.upv.es/entidades/ger/download/19353)
- **KTH.** Los CSV de UKÄ cubren estudiantes registrados, HST, PDI, movilidad, doctorandos, doctorados y financiación. El informe de carrera aporta una observación de titulados de 2016–2018 que han trabajado desde su graduación. [Diccionario de datos](data/processed/kth/README.md) · [Encuesta de KTH](https://www.kth.se/en/studies/explore-kth/future-and-career-1.598611)
- **Chalmers.** Las series institucionales reúnen docencia, recursos, actividad doctoral, intercambios e ingresos. UKÄ publica el establecimiento laboral de la cohorte doctoral de 2013–2018 tres años después de graduarse. [Diccionario y fuentes](data/processed/chalmers/README.md) · [Informe de UKÄ, figura 11](https://www.uka.se/download/18.653ab7301938b09fa4bbc/1733817225075/Doktorsexaminerades%20etablering%20p%C3%A5%20arbetsmarknaden%20-%20Examinerade%202013-2020.pdf#page=21)

## Reproducir la validación

```bash
python -m pip install -r requirements-kth.txt playwright ruff
python -m unittest discover -s notebooks/tests
ruff check app.py dashboard notebooks/scripts notebooks/tests qa
python -m compileall -q app.py dashboard notebooks/scripts qa
python -m streamlit run app.py --server.port 8543
```

Con la aplicación en ejecución y Edge instalado, ejecutar en otra terminal:

```bash
python qa/visual.py --output docs/capturas
python qa/visual.py --width 390 --output docs/capturas/movil
```

## Objetivos

### Objetivo general

Desarrollar un sistema de *benchmarking* basado en datos abiertos que permita caracterizar y comparar universidades tecnológicas europeas mediante indicadores académicos, económicos, de investigación e internacionalización.

### Objetivos específicos

- **Recopilar e integrar datos** procedentes de portales de transparencia, fuentes abiertas e informes institucionales.
- **Limpiar y homogeneizar la información** para garantizar la consistencia y comparabilidad de los datos.
- **Construir indicadores normalizados** que permitan analizar universidades de diferentes tamaños.
- **Analizar la evolución temporal** de los principales indicadores y estudiar las relaciones entre variables.
- **Aplicar técnicas de ciencia de datos**, como análisis de componentes principales (PCA) y clustering, para identificar perfiles institucionales.
- **Desarrollar visualizaciones interactivas** que faciliten la interpretación y comparación de resultados.

### Lectura simultánea de las tres universidades

Cada sección de Comparar abre con tres columnas institucionales. Cada columna identifica su unidad y cobertura temporal. En inserción laboral se muestra la media de no desempleo de UPV junto con el establecimiento laboral de doctores en tecnología de KTH y Chalmers. El gráfico permite consultar los grupos y periodos en el cursor. El desglose sueco corresponde a doctores titulados en 2013–2018, observados tres años después de la graduación. Las cuatro observaciones y los tamaños de grupo publicados se conservan en [uka_insercion_doctoral.csv](data/processed/uka_insercion_doctoral.csv). [UKÄ, tabla B2, página 53](https://www.uka.se/download/18.653ab7301938b09fa4bbc/1733817225075/Doktorsexaminerades%20etablering%20p%C3%A5%20arbetsmarknaden%20-%20Examinerade%202013-2020.pdf#page=53)
