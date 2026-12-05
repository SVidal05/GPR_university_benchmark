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
        st.info(f"Aún no hay un ejercicio con {measure} de las tres universidades y tipo de cambio disponible.")
        return
    if measure == "ingresos":
        latest = data.iloc[-1]
        labels = ("Ingresos reconocidos", "Ingresos de actividad", "Ingresos de explotación del grupo")
        cards = [card(name, label, f"{latest[name]:.1f}".replace(".", ",") + " M€",
                      int(latest["AÑO"]), "") for name, label in zip(CITY, labels)]
        st.html('<div class="comparison-board">' + "".join(cards) + "</div>")
    values = data.melt(id_vars="AÑO", value_vars=list(CITY), var_name="Universidad", value_name="Millones de euros")
    fig = line(values, "AÑO", "Millones de euros", f"Evolución de los {measure}", "Millones de euros",
               color="Universidad", color_map=UNIVERSITY_COLORS)
    fig.update_xaxes(title="Ejercicio", tickmode="array", tickvals=data["AÑO"])
    fig.update_traces(hovertemplate="%{y:.2f} M€<extra>%{fullData.name}</extra>")
    with st.container(key="common_income" if measure == "ingresos" else "common_expenses"):
        plot(fig)
        if measure == "gastos":
            st.caption("UPV recoge obligaciones presupuestarias reconocidas; KTH, gastos de actividad; y Chalmers, gastos de explotación del grupo consolidado.")
        st.caption("Chalmers se convierte de millones de coronas a millones de euros dividiendo por las coronas por euro de cada ejercicio. La tabla incluye el importe original y el cambio medio anual utilizado.")
        records(data.rename(columns={name: f"{name} (M€)" for name in CITY}), f"{measure}_ejercicios_comunes.csv")


def comparison_trends(page, get):
    heading, units = {
        "Resumen general": ("Evolución de la matrícula", ("Matrículas", "Estudiantes", "Equivalentes a tiempo completo")),
        "Recursos académicos": ("Evolución del personal académico", ("Personas · PDI", "Personas · PDI", "Docentes")),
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
