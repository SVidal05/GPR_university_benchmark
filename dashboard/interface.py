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


SECTION_DESCRIPTIONS = {
    "UPV": {
        "Resumen general": "Explora la evolución de la matrícula, las titulaciones y el personal docente e investigador de la UPV, así como el número de matrículas por docente.",
        "Internacionalización": "Consulta cuántos estudiantes de intercambio recibe cada centro y qué porcentaje de sus titulados ha participado en movilidad saliente. Puedes elegir el curso, el centro y la titulación.",
        "Recursos académicos": "Explora la distribución del personal docente e investigador por departamento, categoría y sexo, y consulta el promedio de contribuciones científicas por tesis en cada programa de doctorado.",
        "Presupuesto": "Consulta los ingresos y el presupuesto de la UPV, cuánto se ha gastado en cada capítulo y cómo ha evolucionado el gasto por matrícula.",
        "No desempleo": "Explora cómo varía el porcentaje de titulados que no están en desempleo según el curso, el centro y la titulación.",
    },
    "KTH": {
        "Resumen general": "Sigue la evolución del número de estudiantes registrados y del personal docente e investigador de KTH.",
        "Internacionalización": "Elige un curso para ver cuántos estudiantes de intercambio recibió y envió KTH y cómo han cambiado ambas cifras.",
        "Recursos académicos": "Consulta la evolución del personal académico, los doctorandos activos y los doctorados concedidos, junto con la matrícula equivalente a tiempo completo.",
        "Presupuesto": "Explora los ingresos y gastos de KTH, los costes de personal y la financiación de la investigación y el doctorado.",
        "No desempleo": "Consulta qué porcentaje de doctores se ha establecido en el mercado laboral sueco a los tres años y cuántos titulados declaran haber trabajado desde que terminaron sus estudios.",
    },
    "Chalmers": {
        "Resumen general": "Explora la evolución de la matrícula equivalente a tiempo completo, los doctorandos activos y los doctorados concedidos en Chalmers.",
        "Internacionalización": "Elige un curso para consultar la participación en intercambios entrantes y salientes de Chalmers y seguir su evolución.",
        "Recursos académicos": "Consulta cómo ha cambiado el número de docentes, de doctorandos activos y de doctorados concedidos en Chalmers.",
        "Presupuesto": "Consulta los ingresos y gastos del grupo Chalmers y la financiación de la docencia, la investigación y el doctorado en la universidad.",
        "No desempleo": "Explora qué porcentaje de los doctores de Chalmers se ha establecido en el mercado laboral sueco tres años después de doctorarse y cómo varía por área de investigación.",
    },
    "Comparar": {
        "Resumen general": "Compara cómo han evolucionado la matrícula, el personal académico y el número de doctorados concedidos en la UPV, KTH y Chalmers.",
        "Internacionalización": "Compara los intercambios entrantes y salientes de la UPV, KTH y Chalmers y sigue su evolución por curso.",
        "Recursos académicos": "Compara la evolución del personal académico, los estudiantes de doctorado y los doctorados concedidos en las tres universidades.",
        "Presupuesto": "Compara los ingresos y gastos de la UPV, KTH y Chalmers en los cursos de referencia con datos de las tres universidades.",
        "No desempleo": "Consulta el porcentaje de titulados de la UPV que no están en desempleo y la inserción laboral de los doctores de KTH y Chalmers a los tres años de doctorarse.",
    },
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
    st.caption(SECTION_DESCRIPTIONS[mode][page])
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
    return value, f"{academic_course(valid.index[0])} — {academic_course(valid.index[-1])} · {len(valid)} cursos con dato"


def mean_metric(card, label, series, chart_type=None):
    value, coverage = historical_mean(series)
    options = {"chart_data": series.tolist(), "chart_type": chart_type} if chart_type else {}
    card.metric(f"{label} · media por curso", value, **options)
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
