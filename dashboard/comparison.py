"""Panel de lectura simultánea. Cada columna conserva su unidad y población."""
from html import escape

import pandas as pd
import streamlit as st

from dashboard.charts import UNIVERSITY_COLORS, academic_course, line
from dashboard.interface import historical_mean, plot, records

# Tabla, periodo, columna de valores, etiqueta y divisor de unidad.
MEASURES = {
    "Resumen general": [
        ("matricula_anual", "CURSO", "ALUMNOS", "Matrículas por titulación", 1),
        ("kth_matricula", "CURSO", "ALUMNOS_REGISTRADOS", "Estudiantes registrados", 1),
        ("chalmers", "AÑO", "HST", "Estudiantes a tiempo completo equivalente", 1),
    ],
    "Recursos académicos": [
        ("pdi_anual", "AÑO", "PDI_TOTAL", "Personal docente e investigador", 1),
        ("kth_pdi", "AÑO", "PDI_TOTAL_PERSONAS", "Personal docente e investigador", 1),
        ("chalmers", "AÑO", "DOCENTES", "Docentes", 1),
    ],
    "Internacionalización": [
        ("movilidad", "CURSO", "MOVILIDAD_ENTRANTE", "Entrantes en los centros con dato", 1),
        ("kth_movilidad_entrante", "CURSO", "MOVILIDAD_ENTRANTE", "Estudiantes de intercambio recibidos", 1),
        ("chalmers_movilidad", "CURSO", "MOVILIDAD_ENTRANTE", "Participaciones entrantes por curso", 1),
    ],
}
CITY = {"UPV": "València", "KTH": "Estocolmo", "Chalmers": "Gotemburgo"}


def card(name, label, value, period, graphic):
    return f"""<article class="institution-readout" style="--series:{UNIVERSITY_COLORS[name]}">
        <header><strong>{name}</strong><span>{CITY[name]}</span></header>
        <div class="readout-number">{value}</div><div class="readout-label">{label}</div>
        {graphic}<footer>{escape(str(period))}</footer></article>"""


def measure_frames(page, get):
    measures = [(name, period, column, label, divisor, get(key))
                for name, (key, period, column, label, divisor) in zip(CITY, MEASURES[page])]
    if page not in ("Resumen general", "Recursos académicos"):
        return measures
    periods = [set(frame.dropna(subset=[period, column])[period].map(academic_course)) if frame is not None else set()
               for _, period, column, _, _, frame in measures]
    common = set.intersection(*periods)
    return [(name, period, column, label, divisor,
             frame[frame[period].map(academic_course, na_action="ignore").isin(common)] if frame is not None else None)
            for name, period, column, label, divisor, frame in measures]


def snapshot(page, get):
    cards = []
    for name, period, column, label, divisor, frame in measure_frames(page, get):
        series = pd.Series(dtype=float)
        if frame is not None:
            series = frame.groupby(period)[column].sum(min_count=1).dropna() / divisor
        if series.empty:
            cards.append(card(name, label, "—", "Sin observaciones", ""))
            continue
        if page == "Resumen general":
            number, coverage = historical_mean(series)
            cards.append(card(name, f"{label} · media por curso", number, coverage, ""))
        else:
            number = f"{series.iloc[-1]:,.0f}".replace(",", ".")
            cards.append(card(name, label, number, f"{academic_course(series.index[0])} — {academic_course(series.index[-1])}", ""))
    st.html('<div class="comparison-board">' + "".join(cards) + "</div>")


FINANCIAL_COLUMNS = {
    "ingresos": ("INGRESOS_RECONOCIDOS", "INGRESOS_TOTALES_EUR", "INGRESOS_GRUPO_MSEK"),
    "gastos": ("GASTO_EJECUTADO", "GASTO_TOTAL_EUR", "GASTOS_GRUPO_MSEK"),
}


def common_finances(upv, kth, chalmers, rates, measure):
    """Importes en millones de euros para ejercicios con tres observaciones y cambio válido."""
    if any(frame is None for frame in (upv, kth, chalmers, rates)):
        return pd.DataFrame()
    upv_col, kth_col, chalmers_col = FINANCIAL_COLUMNS[measure]
    rate = rates.set_index("AÑO")["SEK_POR_EUR"]
    sek = chalmers.set_index("AÑO")[chalmers_col]
    aligned = pd.concat({
        "UPV": upv.set_index("AÑO")[upv_col] / 1_000_000,
        "KTH": kth.set_index("AÑO")[kth_col] / 1_000_000,
        "Chalmers": sek / rate.where(rate.gt(0)),
        "Chalmers (MSEK)": sek,
        "SEK por EUR": rate,
    }, axis=1, join="inner")
    return aligned.dropna().sort_index().reset_index()


def finance_comparison(get, measure):
    data = common_finances(get("liquidacion"), get("kth_economia"), get("chalmers"), get("cambio_anual"), measure)
    if data.empty:
        st.info(f"Aún no hay un curso de referencia con {measure} de las tres universidades y tipo de cambio disponible.")
        return
    if measure == "ingresos":
        latest = data.iloc[-1]
        labels = ("Ingresos reconocidos", "Ingresos de actividad", "Ingresos de explotación del grupo")
        cards = [card(name, label, f"{latest[name]:.1f}".replace(".", ",") + " M€",
                      academic_course(latest["AÑO"]), "") for name, label in zip(CITY, labels)]
        st.html('<div class="comparison-board">' + "".join(cards) + "</div>")
    values = data.melt(id_vars="AÑO", value_vars=list(CITY), var_name="Universidad", value_name="Millones de euros")
    fig = line(values, "AÑO", "Millones de euros", f"Evolución de los {measure}", "Millones de euros",
               color="Universidad", color_map=UNIVERSITY_COLORS)
    fig.update_traces(hovertemplate="Curso académico %{x}<br>%{y:.2f} M€<extra>%{fullData.name}</extra>")
    with st.container(key="common_income" if measure == "ingresos" else "common_expenses"):
        plot(fig)
        if measure == "gastos":
            st.caption("UPV recoge obligaciones presupuestarias reconocidas; KTH, gastos de actividad; y Chalmers, gastos de explotación del grupo consolidado.")
        st.caption("Los importes de Chalmers se expresan en millones de euros. La descarga incluye el importe en coronas suecas y el tipo de cambio aplicado.")
        records(data.rename(columns={name: f"{name} (M€)" for name in CITY}), f"{measure}_ejercicios_comunes.csv")


def comparison_trends(page, get):
    enrollment = page == "Resumen general"
    title = "Evolución de la matrícula" if enrollment else "Evolución del personal académico"
    frames = []
    for name, period, column, label, divisor, source in measure_frames(page, get):
        if source is None:
            continue
        data = source[[period, column]].dropna().copy()
        data.columns = ["Periodo", "Valor"]
        data["Periodo"] = data["Periodo"].astype(str)
        data["CURSO"] = data["Periodo"].map(academic_course)
        data["Valor"] /= divisor
        frames.append(data.assign(Universidad=name, Indicador=label))
    if not frames or any(frame.empty for frame in frames) or len(frames) != len(CITY):
        st.info("Faltan datos para comparar las tres universidades.")
        return
    data = pd.concat(frames, ignore_index=True).sort_values(["Universidad", "CURSO"])
    fig = line(data, "CURSO", "Valor", title, "Volumen de matrícula" if enrollment else "Personas",
               color="Universidad", color_map=UNIVERSITY_COLORS)
    for trace in fig.data:
        values = data[data["Universidad"] == trace.name]
        trace.customdata = values[["Periodo", "Indicador"]].to_numpy()
        trace.legendrank = list(CITY).index(trace.name)
        trace.hovertemplate = "%{x} · %{customdata[1]}<br>%{y:,.0f}<extra>%{fullData.name}</extra>"
    plot(fig)
    if enrollment:
        st.caption("UPV cuenta matrículas por titulación, KTH estudiantes registrados y Chalmers estudiantes equivalentes a tiempo completo.")
    else:
        st.caption("La comparación incluye los cursos académicos con datos de las tres universidades. La UPV cuenta al personal docente e investigador de sus centros propios, KTH al personal docente e investigador y Chalmers al personal docente.")
    records(data, "comparar_" + MEASURES[page][0][0] + ".csv")


def labor_snapshot(get):
    summary = get("labor_anual")
    sweden = get("uka_labor")
    cards = []
    for name in CITY:
        if name == "UPV":
            label = "Media de no desempleo por titulación y centro"
            data = summary.dropna(subset=["MEDIA"]).sort_values("CURSO") if summary is not None else None
            value = data.iloc[-1]["MEDIA"] if data is not None and not data.empty else None
            period = data.iloc[-1]["CURSO"] if value is not None else "Sin observaciones"
        else:
            label = "Doctores en tecnología establecidos a los tres años"
            rows = sweden[(sweden["Universidad"] == name) & (sweden["Área"] == "Tecnología")] if sweden is not None else None
            value = rows.iloc[0]["Establecidos (%)"] if rows is not None and not rows.empty else None
            period = "Cursos de referencia 2013-14 a 2018-19"
        mark = "" if value is None else f'<div class="rate-track"><i style="width:{value:.3f}%"></i></div>'
        number = "—" if value is None else f"{value:.1f}".replace(".", ",").removesuffix(",0") + " %"
        cards.append(card(name, label, number, period, mark))
    st.html('<div class="comparison-board">' + "".join(cards) + "</div>")
