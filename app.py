"""Dashboard de comparación institucional de UPV, KTH y Chalmers.

Ejecutar desde la raíz del repositorio:
    streamlit run app.py
Los CSV se leen desde data/processed/; no se requiere ejecutar notebooks.
"""
import logging

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.charts import PALETTES, UNIVERSITY_COLORS, bar, line
from dashboard.comparison import (
    comparison_trends,
    finance_comparison,
    labor_snapshot,
    snapshot,
)
from dashboard.data_loader import FILES, course_order, load_table, numeric
from dashboard.interface import navigation, plot, records
from dashboard.nordic import careers, chalmers

logger = logging.getLogger(__name__)

def fmt_int(value):
    return "—" if pd.isna(value) else f"{value:,.0f}".replace(",", ".")


def fmt_pct(value):
    return "—" if pd.isna(value) else f"{value:.1f}%".replace(".", ",")


def fmt_eur(value):
    return "—" if pd.isna(value) else f"{value:,.0f} €".replace(",", "X").replace(".", ",").replace("X", ".")


def get(key):
    try:
        df = load_table(key)
    except (OSError, ValueError, pd.errors.ParserError, UnicodeError):
        logger.exception("No se puede utilizar %s", FILES[key])
        st.error(f"No se pudo leer {FILES[key]}. Comprueba el archivo de origen.")
        return None
    if df is None:
        logger.warning("No se encuentra data/processed/%s", FILES[key])
    if df is None or df.empty:
        st.info(f"Sin registros disponibles en {FILES[key]}.")
    return df


def university_line(period, title, label, series):
    """Representa los periodos y universidades con datos publicados."""
    frames = []
    for university, values, column in series:
        if values is None:
            continue
        frame = numeric(values[[period, column]], [column]).dropna()
        if not frame.empty:
            frames.append(frame.rename(columns={column: "Valor"}).assign(Universidad=university))

    if not frames:
        st.info("No hay datos locales para este indicador.")
        return

    data = pd.concat(frames, ignore_index=True).sort_values(period, kind="stable")
    fig = line(data, period, "Valor", title, label, color="Universidad",
               color_map=UNIVERSITY_COLORS)
    if period == "CURSO":
        fig.update_xaxes(categoryorder="array", categoryarray=course_order(data[period]))
    for trace in fig.data:
        trace.legendrank = list(UNIVERSITY_COLORS).index(trace.name)
    fig.update_layout(showlegend=len(frames) > 1)
    plot(fig)
    records(data, f"{period}_{title}.csv")


def show_kth_matricula():
    kth = get("kth_matricula")
    if kth is not None and not kth.empty:
        latest = numeric(kth, ["ALUMNOS_REGISTRADOS"]).sort_values("CURSO").iloc[-1]
        st.metric(f"KTH · estudiantes registrados · {latest['CURSO']}", fmt_int(latest["ALUMNOS_REGISTRADOS"]))
    university_line("CURSO", "Evolución de la matrícula", "Estudiantes registrados",
                    [("KTH", kth, "ALUMNOS_REGISTRADOS")])


def show_pdi(compare):
    if compare:
        comparison_trends("Recursos académicos", get)
    else:
        university_line("AÑO", "Personal docente e investigador", "Personas",
                        [("KTH", get("kth_pdi"), "PDI_TOTAL_PERSONAS")])


def show_movilidad(compare):
    detail = get("movilidad") if compare else None
    upv_incoming = None
    upv_outgoing = None
    coverage = ""
    if detail is not None and not detail.empty:
        detail = numeric(detail, ["MOVILIDAD_ENTRANTE", "PORC_MOVILIDAD_SALIENTE"])
        courses = detail.groupby("CURSO", sort=True)
        incoming = courses["MOVILIDAD_ENTRANTE"]
        upv_incoming = incoming.sum(min_count=1).reset_index()
        upv_outgoing = courses["PORC_MOVILIDAD_SALIENTE"].mean().reset_index()
        if not upv_incoming.empty:
            latest = upv_incoming["CURSO"].iloc[-1]
            coverage = f" ({incoming.count().loc[latest]} de {incoming.size().loc[latest]} en {latest})"

    university_line(
        "CURSO", "Movilidad entrante", "Estudiantes recibidos",
        [("UPV", upv_incoming, "MOVILIDAD_ENTRANTE"),
         ("KTH", get("kth_movilidad_entrante"), "MOVILIDAD_ENTRANTE"),
         ("Chalmers", get("chalmers_movilidad") if compare else None, "MOVILIDAD_ENTRANTE")],
    )
    kth_outgoing = [("KTH", get("kth_movilidad_saliente"), "MOVILIDAD_SALIENTE")]
    if compare:
        st.caption(f"UPV suma las filas de titulación y centro con dato{coverage}. KTH publica el recuento institucional.")
        kth_outgoing.append(("Chalmers", get("chalmers_movilidad"), "MOVILIDAD_SALIENTE"))
        st.caption("Chalmers suma participaciones semestrales de otoño y primavera.")
        st.subheader("Movilidad saliente")
        st.caption("UPV publica porcentajes de titulados. KTH cuenta estudiantes enviados durante el curso.")
        frames = []
        for name, frame, column in [("UPV", upv_outgoing, "PORC_MOVILIDAD_SALIENTE"), *kth_outgoing]:
            if frame is not None:
                rows = frame[["CURSO", column]].dropna().rename(columns={column: "Valor"})
                frames.append(rows.assign(Universidad=name, Unidad="%" if name == "UPV" else "Intercambios"))
        if len(frames) == 3 and all(not rows.empty for rows in frames):
            data = pd.concat(frames, ignore_index=True).sort_values("CURSO", kind="stable")
            fig = line(data, "CURSO", "Valor", "Intercambios salientes", "Intercambios", color="Universidad",
                       color_map=UNIVERSITY_COLORS)
            for trace in fig.data:
                trace.legendrank = ["UPV", "KTH", "Chalmers"].index(trace.name)
                if trace.name == "UPV":
                    trace.update(yaxis="y2", line_dash="dot", hovertemplate="%{y:.1f} %<extra>UPV</extra>")
                else:
                    trace.hovertemplate = "%{y:,.0f} intercambios<extra>%{fullData.name}</extra>"
            fig.update_layout(yaxis2={"overlaying": "y", "side": "right", "range": [0, 100],
                                          "ticksuffix": " %", "showgrid": False, "color": UNIVERSITY_COLORS["UPV"]})
            fig.update_xaxes(categoryorder="array", categoryarray=course_order(data["CURSO"]))
            plot(fig)
            st.caption("La línea punteada usa el eje derecho y muestra la media de porcentajes por titulación y centro de la UPV.")
            records(data, "comparar_movilidad_saliente.csv")
        else:
            st.info("Faltan datos de movilidad saliente para la comparación.")
    else:
        university_line("CURSO", "Movilidad saliente", "Estudiantes enviados", kth_outgoing)


def show_economia_kth():
    kth = get("kth_economia")
    if kth is None or kth.empty:
        st.info("No hay datos locales de la cuenta de resultados de KTH.")
    else:
        columns = {
            "GASTO_TOTAL_EUR": "Gastos de actividad",
            "INGRESOS_TOTALES_EUR": "Ingresos de actividad",
            "GASTO_PERSONAL_EUR": "Gastos de personal",
        }
        data = numeric(kth, list(columns)).sort_values("AÑO")
        latest = data.iloc[-1]
        for card, (column, label) in zip(st.columns(len(columns)), columns.items()):
            card.metric(f"{label} · {latest['AÑO']:.0f}", fmt_eur(latest[column]))
        series = data.rename(columns=columns).melt(id_vars="AÑO", value_vars=list(columns.values()),
                                                   var_name="Indicador", value_name="Euros")
        plot(line(series, "AÑO", "Euros", "Cuenta de resultados", "Euros", color="Indicador",
                  palette=PALETTES["KTH"]))
        records(data[["AÑO", *columns]].rename(columns=columns), "kth_economia.csv")
        st.caption("Importes nominales convertidos a euros con el tipo de cambio medio de cada año.")


def doctoral_comparison(students=False):
    column = "DOCTORANDOS" if students else "TITULOS_DOCTORADO"
    kth = get("kth_doctorandos" if students else "kth_doctorados")
    if students and kth is not None:
        kth = kth.assign(AÑO=kth["SEMESTRE"].str.removeprefix("HT").astype(int))
    university_line("AÑO", "Estudiantes de doctorado" if students else "Doctorados concedidos",
                    "Personas" if students else "Títulos", [
                        ("UPV", get("upv_doctorado"), column),
                        ("KTH", kth, "DOCTORANDOS_HT" if students else column),
                        ("Chalmers", get("chalmers"), column)])
    if students:
        st.caption("UPV incluye matrícula completa y parcial. KTH cuenta doctorandos de otoño y Chalmers doctorandos activos en el segundo semestre.")
    st.caption("[Escuela de Doctorado de la UPV · matrícula y defensas](https://www.upv.es/entidades/edoctorado/la-escuela-en-cifras/)")


mode, page = navigation()
compare = mode == "Comparar"
palette = PALETTES["UPV"]
if compare:
    if page == "No desempleo":
        labor_snapshot(get)
        st.caption("UPV resume registros por titulación y centro. KTH y Chalmers comparten la definición de UKÄ, la cohorte doctoral y el seguimiento a tres años.")
    elif page == "Presupuesto":
        finance_comparison(get, "ingresos")
    else:
        snapshot(page, get)

if mode == "Chalmers":
    chalmers(page, get, fmt_int)

elif mode != "UPV" and page == "Resumen general":
    if compare:
        comparison_trends(page, get)
    else:
        show_kth_matricula()
    show_pdi(compare)
    if compare:
        doctoral_comparison()

elif mode != "UPV" and page == "Internacionalización":
    st.subheader("Movilidad estudiantil")
    show_movilidad(compare)

elif mode != "UPV" and page == "Recursos académicos":
    show_pdi(compare)
    if compare:
        doctoral_comparison(students=True)
        doctoral_comparison()
    if mode == "KTH":
        university_line("AÑO", "Doctorados concedidos", "Títulos", [("KTH", get("kth_doctorados"), "TITULOS_DOCTORADO")])
        university_line("SEMESTRE", "Doctorandos activos en otoño", "Doctorandos", [("KTH", get("kth_doctorandos"), "DOCTORANDOS_HT")])
        university_line("CURSO", "Estudiantes equivalentes a tiempo completo", "HST",
                        [("KTH", get("kth_hst"), "HST_OFICIAL")])

elif mode != "UPV" and page == "Presupuesto":
    if compare:
        finance_comparison(get, "gastos")
    else:
        st.subheader("Economía institucional")
        show_economia_kth()
        university_line("AÑO", "Financiación de investigación y doctorado", "Euros", [("KTH", get("kth_investigacion"), "INGRESOS_INVESTIGACION_EUR")])

elif mode in ("KTH", "Comparar") and page == "No desempleo":
    careers(mode, get)
    if compare:
        st.markdown("[Explorar titulaciones y centros de la UPV](?institution=UPV&section=Inserci%C3%B3n+laboral)")

elif page == "Resumen general":
    matricula = get("matricula_anual")
    pdi = get("pdi_anual")
    ratio = get("pdi_matricula")
    if matricula is not None and not matricula.empty:
        matricula = numeric(matricula, ["ALUMNOS", "TITULACIONES", "CENTROS"])
        matricula["CURSO"] = pd.Categorical(matricula["CURSO"], categories=course_order(matricula["CURSO"]), ordered=True)
        matricula = matricula.sort_values("CURSO")
        ultimo = matricula.iloc[-1]
        a, b, c = st.columns(3)
        a.metric(f"Matrículas · {ultimo['CURSO']}", fmt_int(ultimo["ALUMNOS"]), chart_data=matricula["ALUMNOS"].tolist(), chart_type="area")
        b.metric("Titulaciones", fmt_int(ultimo["TITULACIONES"]), chart_data=matricula["TITULACIONES"].tolist(), chart_type="line")
        c.metric("Centros", fmt_int(ultimo["CENTROS"]), chart_data=matricula["CENTROS"].tolist(), chart_type="line")
        plot(line(matricula, "CURSO", "ALUMNOS", "Evolución de matrículas", "Alumnos matriculados"))
        records(matricula, "upv_matricula_anual.csv")
        plot(line(matricula, "CURSO", "TITULACIONES", "Evolución de titulaciones", "Códigos de titulación diferentes"))
    if pdi is not None and not pdi.empty:
        pdi = numeric(pdi, ["PDI_TOTAL"])
        st.subheader("Personal docente e investigador")
        plot(line(pdi.sort_values("AÑO"), "AÑO", "PDI_TOTAL", "Evolución del PDI", "Personal PDI"))
    if ratio is not None and not ratio.empty:
        ratio = numeric(ratio, ["MATRICULAS_POR_PDI"])
        plot(line(ratio.sort_values("AÑO"), "AÑO", "MATRICULAS_POR_PDI", "Matrículas por PDI", "Matrículas / PDI"))

elif page == "Internacionalización":
    st.subheader("Movilidad por titulación y centro")
    df = get("movilidad")
    if df is not None and not df.empty:
        df = numeric(df, ["MOVILIDAD_ENTRANTE", "PORC_MOVILIDAD_SALIENTE", "NUMERO_ALUMNOS_MATRICULADOS"])
        cursos = course_order(df["CURSO"])
        curso = st.selectbox("Curso académico", cursos, index=len(cursos)-1)
        d = df.loc[df["CURSO"] == curso].copy()
        centros = sorted(d["CENTRO"].dropna().astype(str).unique())
        selected_centros = st.multiselect("Centro", centros, placeholder="Todos los centros")
        if selected_centros:
            d = d[d["CENTRO"].isin(selected_centros)]
        titulaciones = sorted(d["TITULACION"].dropna().astype(str).unique())
        selected_titles = st.multiselect("Titulación", titulaciones, placeholder="Todas las titulaciones")
        if selected_titles:
            d = d[d["TITULACION"].isin(selected_titles)]
        valid = d.loc[
            d["MOVILIDAD_ENTRANTE"].notna()
            & d["NUMERO_ALUMNOS_MATRICULADOS"].notna()
            & (d["NUMERO_ALUMNOS_MATRICULADOS"] > 0)
        ].copy()
        incoming_total = d["MOVILIDAD_ENTRANTE"].sum(min_count=1)
        outgoing_valid = d["PORC_MOVILIDAD_SALIENTE"].dropna()
        weighted_ratio = (100 * valid["MOVILIDAD_ENTRANTE"].sum() /
                          valid["NUMERO_ALUMNOS_MATRICULADOS"].sum()) if len(valid) else float("nan")
        a, b, c, e = st.columns(4)
        a.metric("Movilidad entrante registrada", fmt_int(incoming_total))
        b.metric("Entrantes / matrícula en filas completas", fmt_pct(weighted_ratio))
        c.metric("Media de movilidad saliente", fmt_pct(outgoing_valid.mean()))
        e.metric("Con datos para ratio", f"{len(valid)}/{len(d)}")
        if not d.empty:
            left, right = st.columns(2)
            with left:
                incoming = d.dropna(subset=["MOVILIDAD_ENTRANTE"]).groupby("CENTRO", as_index=False)["MOVILIDAD_ENTRANTE"].sum().sort_values("MOVILIDAD_ENTRANTE", ascending=False).head(15)
                if not incoming.empty:
                    plot(bar(incoming.sort_values("MOVILIDAD_ENTRANTE"), "MOVILIDAD_ENTRANTE", "CENTRO", "Estudiantes recibidos por centro (registros disponibles)", "Estudiantes", "", "h"))
            with right:
                if not valid.empty:
                    by_center = valid.groupby("CENTRO", as_index=False).agg(entrantes=("MOVILIDAD_ENTRANTE", "sum"), matriculas=("NUMERO_ALUMNOS_MATRICULADOS", "sum"))
                    by_center["RATIO"] = 100 * by_center["entrantes"] / by_center["matriculas"]
                    by_center = by_center.sort_values("RATIO").tail(15)
                    plot(bar(by_center, "RATIO", "CENTRO", "Movilidad por 100 matriculados (filas completas)", "Porcentaje (%)", "", "h"))
            view = d.copy()
            view["RATIO_MOVILIDAD_ENTRANTE"] = pd.NA
            good = view["MOVILIDAD_ENTRANTE"].notna() & view["NUMERO_ALUMNOS_MATRICULADOS"].notna() & (view["NUMERO_ALUMNOS_MATRICULADOS"] > 0)
            view.loc[good, "RATIO_MOVILIDAD_ENTRANTE"] = 100 * view.loc[good, "MOVILIDAD_ENTRANTE"] / view.loc[good, "NUMERO_ALUMNOS_MATRICULADOS"]
            view["RATIO_MOVILIDAD_ENTRANTE"] = pd.to_numeric(view["RATIO_MOVILIDAD_ENTRANTE"], errors="coerce")
            cols = ["CURSO", "COD_RUCT", "TITULACION", "CENTRO", "MOVILIDAD_ENTRANTE", "PORC_MOVILIDAD_SALIENTE", "NUMERO_ALUMNOS_MATRICULADOS", "RATIO_MOVILIDAD_ENTRANTE"]
            records(view[cols], f"upv_movilidad_{curso}.csv")

elif page == "Recursos académicos":
    st.subheader("Personal docente e investigador")
    df = get("pdi")
    if df is not None and not df.empty:
        df = numeric(df, ["CASOS"])
        years = sorted(df["AÑO"].dropna().unique().astype(int).tolist())
        year = st.selectbox("Año", years, index=len(years)-1)
        d = df[df["AÑO"] == year].copy()
        colectivos = sorted(d["COLECTIVO"].dropna().astype(str).unique())
        chosen = st.multiselect("Colectivo", colectivos, placeholder="Todos los colectivos")
        if chosen:
            d = d[d["COLECTIVO"].isin(chosen)]
        st.metric("PDI registrado en la selección", fmt_int(d["CASOS"].sum()))
        left, right = st.columns(2)
        with left:
            categories = d.groupby("CATEGORÍA", as_index=False)["CASOS"].sum().sort_values("CASOS", ascending=False).head(12)
            if not categories.empty:
                plot(bar(categories.sort_values("CASOS"), "CASOS", "CATEGORÍA", "PDI por categoría", "Personas", "", "h"))
        with right:
            sexes = d.groupby("SEXO", as_index=False)["CASOS"].sum()
            if not sexes.empty:
                fig = px.pie(sexes, values="CASOS", names="SEXO", color_discrete_sequence=palette, title="Distribución por sexo", hole=.45)
                plot(fig)
        departments = d.groupby("DEPARTAMENTO", as_index=False)["CASOS"].sum().sort_values("CASOS", ascending=False).head(15)
        if not departments.empty:
            plot(bar(departments.sort_values("CASOS"), "CASOS", "DEPARTAMENTO", "Departamentos con más PDI", "Personas", "", "h"))
        records(d, f"upv_pdi_{year}.csv")
    theses = get("tesis")
    if theses is not None and not theses.empty:
        st.subheader("Contribuciones científicas por tesis")
        st.caption("Promedio publicado por programa de doctorado y curso académico.")
        records(theses, "upv_contribuciones_por_tesis.csv")

elif page == "Presupuesto":
    accounts = get("liquidacion")
    if accounts is not None and not accounts.empty:
        latest = accounts.sort_values("AÑO").iloc[-1]
        left, right = st.columns(2)
        left.metric(f"Gasto liquidado · {int(latest['AÑO'])}", fmt_eur(latest["GASTO_EJECUTADO"]))
        right.metric(f"Ingresos reconocidos · {int(latest['AÑO'])}", fmt_eur(latest["INGRESOS_RECONOCIDOS"]))
        display = accounts.rename(columns={"GASTO_EJECUTADO": "Gasto liquidado", "INGRESOS_RECONOCIDOS": "Ingresos reconocidos"})
        series = display.melt(id_vars="AÑO", var_name="Indicador", value_name="Euros")
        plot(line(series, "AÑO", "Euros", "Liquidación del ejercicio", "Euros", color="Indicador"))
        records(display, "upv_liquidacion.csv")
        st.caption("Euros corrientes. [Cuentas anuales UPV 2024, cuadros de liquidación de gastos e ingresos](https://www.upv.es/entidades/ger/download/19353)")
    st.subheader("Detalle presupuestario por capítulo")
    annual = get("presupuesto_anual")
    detail = get("presupuesto")
    per_student = get("presupuesto_matricula")
    if annual is not None and not annual.empty:
        annual = numeric(annual, ["PRESUPUESTO_DEFINITIVO", "GASTO_EJECUTADO", "EJECUCION_PCT"])
        annual = annual.sort_values("AÑO")
        years = annual["AÑO"].dropna().astype(int).tolist()
        year = st.selectbox("Año presupuestario", years, index=len(years)-1)
        cur = annual.loc[annual["AÑO"] == year].iloc[0]
        a, b, c = st.columns(3)
        a.metric("Presupuesto definitivo", fmt_eur(cur["PRESUPUESTO_DEFINITIVO"]))
        b.metric("Gasto ejecutado", fmt_eur(cur["GASTO_EJECUTADO"]))
        c.metric("Ejecución presupuestaria", fmt_pct(cur["EJECUCION_PCT"]))
        series = annual.melt(id_vars="AÑO", value_vars=["PRESUPUESTO_DEFINITIVO", "GASTO_EJECUTADO"], var_name="Indicador", value_name="Euros")
        plot(line(series, "AÑO", "Euros", "Evolución de presupuesto y gasto", "Euros", color="Indicador"))
        records(annual, "upv_presupuesto_anual.csv")
        if detail is not None:
            detail = numeric(detail, ["OBLIGACIONES_RECONOCIDAS_NETAS_EUR", "PRESUPUESTO_DEFINITIVO_EUR"])
            d = detail[detail["AÑO"] == year]
            chapters = d.groupby("DESCRIPCION_CAPITULO", as_index=False)["OBLIGACIONES_RECONOCIDAS_NETAS_EUR"].sum().sort_values("OBLIGACIONES_RECONOCIDAS_NETAS_EUR")
            if not chapters.empty:
                plot(bar(chapters, "OBLIGACIONES_RECONOCIDAS_NETAS_EUR", "DESCRIPCION_CAPITULO", "Gasto por capítulo", "Euros", "", "h"))
        if per_student is not None:
            per_student = numeric(per_student, ["GASTO_POR_MATRICULA"])
            plot(line(per_student.sort_values("AÑO"), "AÑO", "GASTO_POR_MATRICULA", "Gasto ejecutado por matrícula", "Euros / matrícula"))

elif page == "No desempleo":
    st.caption("UPV publica porcentajes de no desempleo por titulación y centro. La media asigna el mismo peso a cada registro.")
    df = get("no_desempleo")
    if df is not None and not df.empty:
        df = numeric(df, ["P_NO_DESEMPLEADOS"])
        # Solo filas presentes en la fuente, incluso si en futuras entregas tienen nulos.
        df = df[df["ARCHIVO_NO_DESEMPLEO"].notna()].copy()
        centros = sorted(df["CENTRO"].dropna().unique())
        selected_centros = st.multiselect("Centro", centros, placeholder="Todos los centros")
        if selected_centros:
            df = df[df["CENTRO"].isin(selected_centros)]
        titles = sorted(df["TITULACION"].dropna().unique())
        selected_titles = st.multiselect("Titulación", titles, placeholder="Todas las titulaciones")
        if selected_titles:
            df = df[df["TITULACION"].isin(selected_titles)]
        cursos = course_order(df["CURSO"])
        if cursos:
            curso = st.selectbox("Curso académico", cursos, index=len(cursos)-1)
            d = df[df["CURSO"] == curso].copy()
            a, b, c = st.columns(3)
            a.metric("Media simple", fmt_pct(d["P_NO_DESEMPLEADOS"].mean()))
            b.metric("Mediana", fmt_pct(d["P_NO_DESEMPLEADOS"].median()))
            c.metric("Registros con dato / publicados", f"{d['P_NO_DESEMPLEADOS'].count()} / {len(d)}")
            annual = df.groupby("CURSO", as_index=False).agg(MEDIA=("P_NO_DESEMPLEADOS", "mean"), MEDIANA=("P_NO_DESEMPLEADOS", "median"))
            series = annual.melt(id_vars="CURSO", var_name="Estadístico", value_name="Porcentaje")
            fig = line(series, "CURSO", "Porcentaje", "Evolución entre registros disponibles", "Porcentaje (%)", color="Estadístico")
            fig.update_yaxes(range=[0, 100])
            plot(fig)
            valid = d.dropna(subset=["P_NO_DESEMPLEADOS"])
            if not valid.empty:
                left, right = st.columns(2)
                with left:
                    centers = valid.groupby("CENTRO", as_index=False).agg(MEDIA=("P_NO_DESEMPLEADOS", "mean"), REGISTROS=("P_NO_DESEMPLEADOS", "count"))
                    fig = px.bar(centers.sort_values("MEDIA"), x="MEDIA", y="CENTRO", orientation="h", hover_data=["REGISTROS"], color_discrete_sequence=palette, title="Media simple por centro")
                    fig.update_xaxes(title="Porcentaje (%)", range=[0, 100])
                    plot(fig)
                with right:
                    fig = px.histogram(valid, x="P_NO_DESEMPLEADOS", nbins=20, color_discrete_sequence=palette, title="Distribución entre titulaciones-centro")
                    fig.update_xaxes(title="Porcentaje (%)", range=[0, 100])
                    fig.update_yaxes(title="Registros")
                    plot(fig)
            columns = ["CURSO", "COD_RUCT", "TITULACION", "CENTRO", "P_NO_DESEMPLEADOS", "ARCHIVO_NO_DESEMPLEO"]
            records(d[columns], f"upv_no_desempleo_{curso}.csv")
