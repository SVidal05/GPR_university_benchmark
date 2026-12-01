"""Dashboard de comparación institucional UPV y KTH.

Ejecutar desde la raíz del repositorio:
    streamlit run app.py
Los CSV se leen desde data/processed/; no se requiere ejecutar notebooks.
"""
import logging
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px

from dashboard.charts import PALETTES, UNIVERSITY_COLORS, bar, line
from dashboard.data_loader import FILES, course_order, load_table, numeric

logger = logging.getLogger(__name__)

SECTIONS = ["Resumen general", "Internacionalización", "Recursos académicos", "Presupuesto", "No desempleo"]
ACCENT_WASH = {"UPV": "#fff5f5", "KTH": "#f0f8fc", "Comparar": "#f4f6fb"}


def fmt_int(value):
    return "—" if pd.isna(value) else f"{value:,.0f}".replace(",", ".")


def fmt_pct(value):
    return "—" if pd.isna(value) else f"{value:.1f}%".replace(".", ",")


def fmt_eur(value):
    return "—" if pd.isna(value) else f"{value:,.0f} €".replace(",", "X").replace(".", ",").replace("X", ".")


def get(key):
    try:
        df = load_table(key)
    except (ValueError, pd.errors.ParserError, UnicodeError):
        logger.exception("No se puede utilizar %s", FILES[key])
        return None
    if df is None:
        logger.warning("No se encuentra data/processed/%s", FILES[key])
    return df


def plot(fig):
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False})


def download_csv(df, name):
    st.download_button("Descargar datos filtrados (CSV)",
                       df.to_csv(index=False).encode("utf-8-sig"),
                       file_name=name, mime="text/csv")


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
    fig.update_layout(showlegend=len(frames) > 1)
    plot(fig)


def show_matricula(compare):
    upv = get("matricula_anual") if compare else None
    kth = get("kth_matricula")
    series = [("UPV", upv, "ALUMNOS"), ("KTH", kth, "ALUMNOS_REGISTRADOS")]
    available = [(name, df, column) for name, df, column in series if df is not None and not df.empty]
    if available:
        cards = st.columns(2) if len(available) == 2 else [st.container()]
        for card, (name, df, column) in zip(cards, available):
            latest = numeric(df, [column]).sort_values("CURSO").iloc[-1]
            card.metric(f"{name} · {latest['CURSO']}", fmt_int(latest[column]))
    university_line("CURSO", "Evolución de la matrícula", "Recuento", series)
    if compare:
        st.caption("UPV suma matrículas por titulación. KTH cuenta estudiantes registrados de grado y máster.")


def show_pdi(compare):
    upv = get("pdi_anual") if compare else None
    university_line(
        "AÑO", "Personal docente e investigador", "Recuento",
        [("UPV", upv, "PDI_TOTAL"), ("KTH", get("kth_pdi"), "PDI_TOTAL_PERSONAS")],
    )
    if compare:
        st.caption("Los recuentos se publican según las categorías de personal de cada fuente.")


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
         ("KTH", get("kth_movilidad_entrante"), "MOVILIDAD_ENTRANTE")],
    )
    kth_outgoing = [("KTH", get("kth_movilidad_saliente"), "MOVILIDAD_SALIENTE")]
    if compare:
        st.caption(f"UPV suma las filas de titulación y centro con dato{coverage}. KTH publica el recuento institucional.")
        st.subheader("Movilidad saliente")
        st.caption("UPV publica porcentajes de titulados. KTH cuenta estudiantes enviados durante el curso.")
        left, right = st.columns(2)
        with left:
            university_line("CURSO", "UPV · Titulados que hicieron intercambio", "Media por titulación y centro (%)",
                            [("UPV", upv_outgoing, "PORC_MOVILIDAD_SALIENTE")])
        with right:
            university_line("CURSO", "KTH · Estudiantes enviados", "Estudiantes", kth_outgoing)
    else:
        university_line("CURSO", "Movilidad saliente", "Estudiantes enviados", kth_outgoing)


def show_economia(compare):
    kth = get("kth_economia")
    if compare:
        upv = get("presupuesto_anual")
        if upv is not None and kth is not None:
            years = set(upv["AÑO"].dropna()) & set(kth["AÑO"].dropna())
            upv = upv[upv["AÑO"].isin(years)]
            kth = kth[kth["AÑO"].isin(years)]
        st.caption(
            "UPV presenta obligaciones presupuestarias reconocidas. "
            "KTH presenta gastos contables de su cuenta de resultados."
        )
        left, right = st.columns(2)
        with left:
            university_line("AÑO", "UPV · Gasto ejecutado", "Euros", [("UPV", upv, "GASTO_EJECUTADO")])
        with right:
            university_line("AÑO", "KTH · Gasto contable de actividad", "Euros", [("KTH", kth, "GASTO_TOTAL_EUR")])
    elif kth is None or kth.empty:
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
        st.caption("Importes nominales convertidos a euros con el tipo de cambio medio de cada año.")


st.set_page_config(page_title="University Benchmark Explorer", page_icon="🎓", layout="wide")
with st.container(key="benchmark_navigation"):
    sections, universities = st.columns([3, 1], vertical_alignment="center")
    with sections:
        page = st.segmented_control("Secciones", SECTIONS, default=SECTIONS[0], required=True, wrap=True,
                                    key="section_navigation", label_visibility="collapsed")
    with universities:
        mode = st.segmented_control("Universidad", list(PALETTES), default="UPV", required=True, wrap=True,
                                    key="university_mode", label_visibility="collapsed", width="stretch")
accent = PALETTES[mode][0]
st.html(f"""<style>
:root {{
    --upv: {UNIVERSITY_COLORS['UPV']};
    --kth: {UNIVERSITY_COLORS['KTH']};
    --compare: {PALETTES['Comparar'][0]};
    --accent: {accent};
    --accent-border: {accent}48;
    --accent-wash: {ACCENT_WASH[mode]};
}}
</style>""")
st.html(Path(__file__).with_name("dashboard") / "styles.css")
st.title("University Benchmark Explorer")

compare = mode == "Comparar"
palette = PALETTES["UPV"]

if mode != "UPV" and page == "Resumen general":
    st.subheader("Evolución institucional")
    show_matricula(compare)
    show_pdi(compare)

elif mode != "UPV" and page == "Internacionalización":
    st.subheader("Movilidad estudiantil")
    show_movilidad(compare)

elif mode != "UPV" and page == "Recursos académicos":
    st.subheader("Recursos académicos")
    show_pdi(compare)
    if mode == "KTH":
        university_line("CURSO", "Estudiantes equivalentes a tiempo completo", "HST",
                        [("KTH", get("kth_hst"), "HST_OFICIAL")])

elif mode != "UPV" and page == "Presupuesto":
    st.subheader("Economía institucional")
    show_economia(compare)

elif mode == "KTH" and page == "No desempleo":
    st.subheader("No desempleo")
    st.info("Los datos locales de KTH no incluyen un indicador de no desempleo.")

elif page == "Resumen general":
    st.subheader("Evolución institucional")
    matricula = get("matricula_anual")
    pdi = get("pdi_anual")
    ratio = get("pdi_matricula")
    if matricula is not None and not matricula.empty:
        matricula = numeric(matricula, ["ALUMNOS", "TITULACIONES", "CENTROS"])
        matricula["CURSO"] = pd.Categorical(matricula["CURSO"], categories=course_order(matricula["CURSO"]), ordered=True)
        matricula = matricula.sort_values("CURSO")
        ultimo = matricula.iloc[-1]
        a, b, c = st.columns(3)
        a.metric(f"Matrículas · {ultimo['CURSO']}", fmt_int(ultimo["ALUMNOS"]))
        b.metric("Titulaciones (códigos únicos)", fmt_int(ultimo["TITULACIONES"]))
        c.metric("Centros", fmt_int(ultimo["CENTROS"]))
        plot(line(matricula, "CURSO", "ALUMNOS", "Evolución de matrículas", "Alumnos matriculados"))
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
        selected_centros = st.multiselect("Centros (vacío = todos)", centros)
        if selected_centros:
            d = d[d["CENTRO"].isin(selected_centros)]
        titulaciones = sorted(d["TITULACION"].dropna().astype(str).unique())
        selected_titles = st.multiselect("Titulaciones (vacío = todas)", titulaciones)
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
            download_csv(view[cols], f"upv_movilidad_{curso}.csv")

elif page == "Recursos académicos":
    st.subheader("Personal docente e investigador")
    df = get("pdi")
    if df is not None and not df.empty:
        df = numeric(df, ["CASOS"])
        years = sorted(df["AÑO"].dropna().unique().astype(int).tolist())
        year = st.selectbox("Año", years, index=len(years)-1)
        d = df[df["AÑO"] == year].copy()
        colectivos = sorted(d["COLECTIVO"].dropna().astype(str).unique())
        chosen = st.multiselect("Colectivo (vacío = todos)", colectivos)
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
        download_csv(d, f"upv_pdi_{year}.csv")

elif page == "Presupuesto":
    st.subheader("Presupuesto y ejecución del gasto")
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
    st.subheader("Porcentaje de no desempleados por titulación y centro")
    if compare:
        st.info("Esta sección muestra los resultados de UPV. Los datos locales de KTH no incluyen este indicador.")
    df = get("no_desempleo")
    if df is not None and not df.empty:
        df = numeric(df, ["P_NO_DESEMPLEADOS"])
        # Solo filas presentes en la fuente, incluso si en futuras entregas tienen nulos.
        df = df[df["ARCHIVO_NO_DESEMPLEO"].notna()].copy()
        centros = sorted(df["CENTRO"].dropna().unique())
        selected_centros = st.multiselect("Centros (vacío = todos)", centros)
        if selected_centros:
            df = df[df["CENTRO"].isin(selected_centros)]
        titles = sorted(df["TITULACION"].dropna().unique())
        selected_titles = st.multiselect("Titulaciones (vacío = todas)", titles)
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
            download_csv(d[columns], f"upv_no_desempleo_{curso}.csv")
