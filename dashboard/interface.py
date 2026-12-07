"""Navegación y presentación comunes del observatorio."""
from pathlib import Path

import streamlit as st

from dashboard.charts import PALETTES, academic_course

PROFILES = {
    "UPV": ("Universitat Politècnica de València", "València · España"),
    "KTH": ("KTH Royal Institute of Technology", "Estocolmo · Suecia"),
    "Chalmers": ("Chalmers University of Technology", "Gotemburgo · Suecia"),
    "Comparar": ("Comparación institucional", "UPV · KTH · Chalmers"),
}
SECTIONS = {
    "Resumen general": "Resumen general",
    "Internacionalización": "Movilidad internacional",
    "Recursos académicos": "Recursos académicos",
    "Presupuesto": "Financiación",
    "No desempleo": "Inserción laboral",
}


def navigation():
    st.set_page_config(page_title="GPR · Observatorio universitario", page_icon="◩", layout="wide")
    with st.sidebar:
        st.html('<div class="brand"><b>GPR</b><span>Observatorio<br>universitario</span></div>')
        mode = st.selectbox("Institución", PROFILES, key="institution", bind="query-params")
        page = st.radio("Explorar", list(SECTIONS), format_func=SECTIONS.get, key="section", bind="query-params")
    name, location = PROFILES[mode]
    styles = Path(__file__).with_name("styles.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{styles}\n:root {{ --profile-color: {PALETTES[mode][0]}; }}</style>", unsafe_allow_html=True)
    st.html(f'<header class="mast"><div class="mast-copy"><div class="location">{location}</div><h1>{name}</h1></div><div class="atlas-lines" aria-hidden="true"></div></header>')
    route = (mode, page)
    if st.session_state.get("last_route") != route:
        st.session_state.last_route = route
        st.html(
            """<script>requestAnimationFrame(() => {
                document.querySelector('[data-testid="stMain"]')?.scrollTo({top: 0, behavior: 'instant'});
            });</script>""",
            unsafe_allow_javascript=True,
        )
    st.header(SECTIONS[page])
    if page in ("Resumen general", "Recursos académicos", "Presupuesto"):
        st.caption("Curso académico de referencia: por ejemplo, 2020-21 reúne el curso 2020-21, el otoño de 2020 y los indicadores publicados para el año natural 2020. Los importes y recuentos anuales conservan su periodo de origen.")
    return mode, page


def records(data, filename):
    st.download_button("Descargar CSV", data.to_csv(index=False).encode("utf-8-sig"),
                       file_name=filename, mime="text/csv", key=filename, on_click="ignore")


def historical_mean(series):
    """Resume una serie de observaciones anuales indexadas por periodo."""
    valid = series.dropna().sort_index()
    if valid.empty:
        return "—", "Sin observaciones"
    value = f"{valid.mean():,.1f}".translate(str.maketrans(",.", ".,"))
    return value, f"{academic_course(valid.index[0])} — {academic_course(valid.index[-1])} · {len(valid)} periodos con dato"


def mean_metric(card, label, series, chart_type=None):
    value, coverage = historical_mean(series)
    options = {"chart_data": series.tolist(), "chart_type": chart_type} if chart_type else {}
    card.metric(f"{label} · media anual", value, **options)
    card.caption(coverage)


def plot(fig):
    title = fig.layout.title.text
    fig.update_layout(
        template="plotly_white", title=None, font={"family": "Arial, sans-serif", "size": 12, "color": "#344640"},
        margin={"l": 12, "r": 16, "t": 16, "b": 14}, height=310,
        legend={"orientation": "h", "y": -.24, "x": 0}, paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff", separators=",.", hoverlabel={"bgcolor": "#193e36", "font_color": "white"},
    )
    fig.update_xaxes(showgrid=False, automargin=True, zeroline=False)
    fig.update_yaxes(gridcolor="#e2e8e4", automargin=True, zeroline=False)
    if fig.data and fig.data[0].type == "bar" and fig.data[0].orientation == "h":
        labels = list(fig.data[0].y)
        fig.update_yaxes(tickmode="array", tickvals=labels, ticktext=[
            str(v).capitalize()[:23] + ("…" if len(str(v)) > 23 else "") for v in labels])
        fig.update_layout(height=max(300, len(labels) * 29 + 70))
    with st.container(border=True):
        st.markdown(f"**{title}**")
        st.plotly_chart(fig, width="stretch", theme=None,
                        config={"displaylogo": False, "responsive": True, "scrollZoom": False})
