"""Panel de lectura simultánea. Cada columna conserva su unidad y población."""
from html import escape

import pandas as pd
import streamlit as st

from dashboard.charts import UNIVERSITY_COLORS, line
from dashboard.interface import plot, records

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
    "Presupuesto": [
        ("liquidacion", "AÑO", "INGRESOS_RECONOCIDOS", "Ingresos reconocidos · M€", 1_000_000),
        ("kth_economia", "AÑO", "INGRESOS_TOTALES_EUR", "Ingresos de actividad · M€", 1_000_000),
        ("chalmers", "AÑO", "INGRESOS_GRUPO_MSEK", "Ingresos del grupo · MSEK", 1),
    ],
}
CITY = {"UPV": "València", "KTH": "Estocolmo", "Chalmers": "Gotemburgo"}


def card(name, label, value, period, graphic):
    return f"""<article class="institution-readout" style="--series:{UNIVERSITY_COLORS[name]}">
        <header><strong>{name}</strong><span>{CITY[name]}</span></header>
        <div class="readout-number">{value}</div><div class="readout-label">{label}</div>
        {graphic}<footer>{escape(str(period))}</footer></article>"""


def snapshot(page, get):
    cards = []
    for name, (key, period, column, label, divisor) in zip(CITY, MEASURES[page]):
        frame = get(key)
        series = pd.Series(dtype=float)
        if frame is not None:
            series = frame.groupby(period)[column].sum(min_count=1).dropna() / divisor
        if series.empty:
            cards.append(card(name, label, "—", "Sin observaciones", ""))
            continue
        maximum = series.max()
        bars = "".join(
            f'<i style="height:{100 * n / maximum if maximum else 0:.2f}%" title="{escape(str(year))} · {n:,.0f}"></i>'
            for year, n in series.items()
        )
        graphic = f'<div class="mini-history" aria-hidden="true">{bars}</div>'
        number = f"{series.iloc[-1]:,.0f}".replace(",", ".")
        cards.append(card(name, label, number, f"{series.index[0]} — {series.index[-1]}", graphic))
    st.html('<div class="comparison-board">' + "".join(cards) + "</div>")


def comparison_trends(page, get):
    heading, units = {
        "Resumen general": ("Evolución de la matrícula", ("Matrículas", "Estudiantes", "Equivalentes a tiempo completo")),
        "Recursos académicos": ("Evolución del personal académico", ("Personas · PDI", "Personas · PDI", "Docentes")),
        "Presupuesto": ("Evolución de los ingresos", ("Millones de euros", "Millones de euros", "Millones de SEK")),
    }[page]
    st.subheader(heading)
    with st.container(key="comparison_trends_" + MEASURES[page][0][2]):
        panels = st.columns(3)
        for panel, name, measure, unit in zip(panels, CITY, MEASURES[page], units):
            key, period, column, label, divisor = measure
            with panel:
                frame = get(key)
                if frame is None or frame.empty:
                    st.caption(f"{name} · Sin observaciones")
                    continue
                data = frame[[period, column]].dropna().sort_values(period).copy()
                if data.empty:
                    st.caption(f"{name} · Sin observaciones")
                    continue
                data[column] = data[column] / divisor
                fig = line(data, period, column, name, unit, palette=[UNIVERSITY_COLORS[name]])
                # Cursos y años discretos. Mantener el último periodo visible en paneles estrechos.
                ticks = data[period].unique().tolist()
                fig.update_xaxes(type="category", tickmode="array", tickvals=list(dict.fromkeys(
                    [ticks[0], ticks[len(ticks) // 2], ticks[-1]])),
                    title="Curso académico" if period == "CURSO" else "Año natural")
                fig.update_traces(hovertemplate="%{x}<br>%{y:,.2f} " + unit + "<extra>" + name + "</extra>")
                plot(fig)
                records(data.rename(columns={column: label}), f"{key}_{column}.csv")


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
            period = "Cohorte 2013–2018"
        mark = "" if value is None else f'<div class="rate-track"><i style="width:{value:.3f}%"></i></div>'
        number = "—" if value is None else f"{value:.1f}".replace(".", ",").removesuffix(",0") + " %"
        cards.append(card(name, label, number, period, mark))
    st.html('<div class="comparison-board">' + "".join(cards) + "</div>")
