"""Funciones Plotly reutilizables del dashboard."""
import plotly.express as px

PALETTES = {
    "UPV": ("#166650", "#ab6729", "#74213f", "#bc5560", "#d798a3"),
    "KTH": ("#176b98", "#509ac1", "#24477a", "#3c8098", "#87b8d2"),
    "Chalmers": ("#93511f", "#396680", "#58649a"),
    "Comparar": ("#4c586f", "#7c87a0", "#2c3548", "#566c81", "#a2aab8"),
}
UNIVERSITY_COLORS = {name: PALETTES[name][0] for name in ("UPV", "KTH", "Chalmers")}


def academic_course(period):
    """Usa el año inicial como referencia para años naturales y semestres de otoño."""
    value = str(period).removeprefix("HT")
    if "-" in value:
        return value
    year = int(float(value))
    return f"{year}-{(year + 1) % 100:02d}"


def line(df, x, y, title, y_label, color=None, *, palette=PALETTES["UPV"], color_map=None):
    temporal = x in ("AÑO", "SEMESTRE", "CURSO")
    original = x
    if temporal and x != "CURSO":
        df = df.dropna(subset=[x]).assign(CURSO=lambda rows: rows[x].map(academic_course))
        x = "CURSO"
    fig = px.line(
        df, x=x, y=y, color=color, markers=True,
        hover_data=[original] if original != x else None,
        title=title, color_discrete_sequence=palette, color_discrete_map=color_map,
    )
    fig.update_layout(xaxis_title="", yaxis_title=y_label, legend_title_text="",
                      margin={"l": 10, "r": 10, "t": 55, "b": 15}, hovermode="x unified")
    if temporal:
        fig.update_xaxes(title="Curso académico", type="category", categoryorder="array",
                         categoryarray=sorted(df[x].dropna().unique()))
    return fig


def bar(df, x, y, title, x_label="", y_label="", orientation="v", color=None):
    fig = px.bar(
        df, x=x, y=y, orientation=orientation, color=color,
        title=title, color_discrete_sequence=PALETTES["UPV"],
    )
    fig.update_layout(xaxis_title=x_label, yaxis_title=y_label,
                      legend_title_text="", margin={"l": 10, "r": 10, "t": 55, "b": 15})
    return fig
