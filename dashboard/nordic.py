"""Indicadores complementarios con su población y periodo de referencia."""
import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.charts import PALETTES, UNIVERSITY_COLORS, academic_course, line
from dashboard.interface import mean_metric, plot, records

KTH_CAREER = "https://www.kth.se/en/studies/explore-kth/future-and-career-1.598611"
UKA_CAREER = "https://www.uka.se/download/18.653ab7301938b09fa4bbc/1733817225075/Doktorsexaminerades%20etablering%20p%C3%A5%20arbetsmarknaden%20-%20Examinerade%202013-2020.pdf#page=21"


def careers(mode, get):
    data = get("uka_labor")
    if data is not None and not data.empty:
        data = data if mode == "Comparar" else data[data["Universidad"] == mode]
        data = data.rename(columns={"Área": "Grupo", "Establecidos (%)": "Porcentaje"})
        data = data.assign(Indicador="Establecimiento a tres años", Periodo="2013–2018")
        title = "Establecimiento laboral por área doctoral"
        if mode == "Comparar":
            upv = get("labor_anual")
            if upv is not None and not upv.dropna(subset=["MEDIA"]).empty:
                row = upv.dropna(subset=["MEDIA"]).sort_values("CURSO").iloc[-1]
                observation = {"Universidad": "UPV", "Grupo": "Titulaciones UPV", "Porcentaje": row["MEDIA"],
                               "Indicador": "Media de no desempleo", "Periodo": row["CURSO"]}
                data = pd.concat([pd.DataFrame([observation]), data], ignore_index=True)
            title = "Resultados por población e indicador"
        display = data.assign(**{"Curso de referencia": data["Periodo"].replace({"2013–2018": "2013-14 a 2018-19"})})
        chart = px.bar(display, x="Grupo", y="Porcentaje", color="Universidad",
                       color_discrete_map=UNIVERSITY_COLORS, barmode="group",
                       text="Porcentaje", hover_data=["Indicador", "Curso de referencia"], title=title)
        chart.update_traces(texttemplate="%{y:.1f} %", textposition="outside", cliponaxis=False)
        chart.update_layout(bargap=.42, bargroupgap=.12, showlegend=mode == "Comparar",
                            legend_title_text="", xaxis_title=None)
        chart.update_yaxes(range=[0, 100], ticksuffix=" %", title=None)
        plot(chart)
        source = UKA_CAREER.split("#")[0] + "#page=53"
        st.caption(f"Doctores establecidos en Suecia tres años después de graduarse. Cursos de referencia de la cohorte: 2013-14 a 2018-19. [UKÄ · tabla B2]({source})")
        records(data, "insercion_doctoral_" + mode.lower() + ".csv")
    st.subheader("Otros resultados de seguimiento")
    if mode in ("KTH", "Comparar"):
        st.metric("KTH · titulados · cursos de referencia 2016-17 a 2018-19", "97 %")
        st.markdown(f"Titulados que han trabajado en algún momento desde que terminaron sus estudios. [Encuesta de KTH]({KTH_CAREER})")
    if mode in ("Chalmers", "Comparar"):
        st.metric("Chalmers · doctores · cursos de referencia 2013-14 a 2018-19", "88 %")
        st.markdown(f"Doctores establecidos en el mercado laboral sueco tres años después de doctorarse. [Informe de UKÄ, figura 11]({UKA_CAREER})")


def nordic_mobility(mode, get, fmt_int):
    st.subheader("Movilidad por curso académico")
    if mode == "Chalmers":
        frame = get("chalmers_movilidad")
        unit = "Participaciones"
        st.caption("Intercambios organizados. Cada curso suma las participaciones de otoño y de la primavera siguiente.")
    else:
        incoming = get("kth_movilidad_entrante")
        outgoing = get("kth_movilidad_saliente")
        tables = [table.set_index("CURSO").drop(columns="UNIVERSIDAD") for table in (incoming, outgoing)
                  if table is not None and not table.empty]
        frame = pd.concat(tables, axis=1).reset_index() if tables else None
        unit = "Estudiantes"
        st.caption("Estudiantes de intercambio recibidos y enviados por KTH durante el curso.")
    if frame is None or frame.empty:
        return
    labels = {"MOVILIDAD_ENTRANTE": "Movilidad entrante", "MOVILIDAD_SALIENTE": "Movilidad saliente"}
    frame = frame.set_index("CURSO").sort_index().reindex(columns=list(labels))
    course = st.selectbox("Curso académico", frame.index, index=len(frame)-1)
    selected = frame.loc[[course]]
    for card, (column, label) in zip(st.columns(2), labels.items()):
        card.metric(label, fmt_int(selected.iloc[0][column]))
    for panel, (column, label) in zip(st.columns(2), labels.items()):
        history = frame.loc[:course, [column]].reset_index()
        with panel:
            plot(line(history, "CURSO", column, f"{label} hasta {course}", unit, palette=PALETTES[mode]))
    records(selected.reset_index().rename(columns=labels), f"{mode.lower()}_movilidad_{course}.csv")


def chalmers(page, get, fmt_int):
    if page == "No desempleo":
        careers("Chalmers", get)
        return
    frame = get("chalmers")
    if frame is None or frame.empty:
        return
    period = "AÑO"
    measures = {
        "Resumen general": {"HST": "Estudiantes equivalentes a tiempo completo", "DOCTORANDOS": "Doctorandos activos",
                            "TITULOS_DOCTORADO": "Doctorados concedidos"},
        "Recursos académicos": {"DOCENTES": "Docentes", "DOCTORANDOS": "Doctorandos activos", "TITULOS_DOCTORADO": "Doctorados concedidos"},
        "Presupuesto": {"INGRESOS_GRUPO_MSEK": "Ingresos del grupo", "GASTOS_GRUPO_MSEK": "Gastos del grupo",
                        "DOCENCIA_MSEK": "Docencia", "INVESTIGACION_MSEK": "Investigación y doctorado"},
    }[page]
    data = frame.set_index(period)[list(measures)].sort_index().rename(columns=measures)
    unit = "Recuento"
    if page == "Presupuesto":
        rates = get("cambio_anual")
        if rates is None or rates.empty:
            st.info("Se necesita el tipo de cambio SEK/EUR para mostrar la financiación.")
            return
        rate = rates.set_index(period)["SEK_POR_EUR"].reindex(data.index)
        data = data.div(rate.where(rate.gt(0)), axis=0)
        unit = "Millones de euros"
        st.caption("Importes nominales en millones de euros (M€), convertidos al tipo de cambio medio correspondiente. Docencia e investigación corresponden a la universidad. Ingresos y gastos abarcan el grupo consolidado.")
    for card, label in zip(st.columns(len(measures)), measures.values()):
        if page == "Resumen general":
            mean_metric(card, label, data[label])
        else:
            value = data[label].iloc[-1]
            formatted = fmt_int(value)
            if page == "Presupuesto" and pd.notna(value):
                formatted = f"{value:.2f} M€".replace(".", ",")
            card.metric(f"{label} · {academic_course(data.index[-1])}", formatted)
    metric = st.selectbox("Serie histórica", list(measures.values()))
    plot(line(data.reset_index(), period, metric, metric, unit, palette=PALETTES["Chalmers"]))
    if page == "Presupuesto":
        data = data.add_suffix(" (M€)").join(rate)
    records(data.reset_index(), f"chalmers_{page}.csv")
