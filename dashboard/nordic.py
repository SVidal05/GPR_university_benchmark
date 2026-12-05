"""Indicadores complementarios con su población y periodo de referencia."""
import streamlit as st

from dashboard.charts import PALETTES, line
from dashboard.interface import plot, records

KTH_CAREER = "https://www.kth.se/en/studies/explore-kth/future-and-career-1.598611"
UKA_CAREER = "https://www.uka.se/download/18.653ab7301938b09fa4bbc/1733817225075/Doktorsexaminerades%20etablering%20p%C3%A5%20arbetsmarknaden%20-%20Examinerade%202013-2020.pdf#page=21"


def careers(mode):
    if mode in ("KTH", "Comparar"):
        st.metric("KTH · titulados de 2016–2018", "97 %")
        st.markdown(f"Titulados que han trabajado en algún momento desde que terminaron sus estudios. [Encuesta de KTH]({KTH_CAREER})")
    if mode in ("Chalmers", "Comparar"):
        st.metric("Chalmers · doctores de 2013–2018", "88 %")
        st.markdown(f"Doctores establecidos en el mercado laboral sueco tres años después de doctorarse. [Informe de UKÄ, figura 11]({UKA_CAREER})")


def chalmers(page, get, fmt_int):
    if page == "No desempleo":
        careers("Chalmers")
        return
    mobility = page == "Internacionalización"
    frame = get("chalmers_movilidad" if mobility else "chalmers")
    if frame is None or frame.empty:
        return
    period = "CURSO" if mobility else "AÑO"
    measures = {
        "Resumen general": {"HST": "Estudiantes equivalentes a tiempo completo", "DOCTORANDOS": "Doctorandos activos",
                            "TITULOS_DOCTORADO": "Doctorados concedidos"},
        "Internacionalización": {"MOVILIDAD_ENTRANTE": "Intercambios entrantes", "MOVILIDAD_SALIENTE": "Intercambios salientes"},
        "Recursos académicos": {"DOCENTES": "Docentes", "DOCTORANDOS": "Doctorandos activos", "TITULOS_DOCTORADO": "Doctorados concedidos"},
        "Presupuesto": {"INGRESOS_GRUPO_MSEK": "Ingresos del grupo", "DOCENCIA_MSEK": "Docencia", "INVESTIGACION_MSEK": "Investigación y doctorado"},
    }[page]
    data = frame[[period, *measures]].rename(columns=measures)
    last = data.iloc[-1]
    latest_period = last[period] if mobility else int(last[period])
    unit = "Millones de SEK" if page == "Presupuesto" else "Recuento"
    if page == "Presupuesto":
        st.caption("Millones de coronas suecas. Docencia e investigación corresponden a la universidad. Los ingresos consolidados abarcan todo el grupo.")
    if mobility:
        st.caption("Participaciones en intercambio durante otoño y primavera del curso.")
    for card, label in zip(st.columns(len(measures)), measures.values()):
        card.metric(f"{label} · {latest_period}", fmt_int(last[label]))
    if mobility:
        series = data.melt(id_vars=period, var_name="Indicador", value_name="Valor").dropna()
        plot(line(series, period, "Valor", "Intercambios por curso", unit, color="Indicador", palette=PALETTES["Chalmers"]))
    else:
        metric = st.selectbox("Serie histórica", list(measures.values()))
        series = data.dropna(subset=[metric])
        chart = line(series, period, metric, metric, unit, palette=PALETTES["Chalmers"])
        plot(chart)
    records(data, f"chalmers_{page}.csv")
