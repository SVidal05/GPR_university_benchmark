"""Funciones Plotly reutilizables del dashboard."""
import plotly.express as px

PALETTES = {
    "UPV": ("#166650", "#ab6729", "#74213f", "#bc5560", "#d798a3"),
    "KTH": ("#176b98", "#509ac1", "#24477a", "#3c8098", "#87b8d2"),
    "Chalmers": ("#93511f", "#396680", "#58649a"),
    "Comparar": ("#4c586f", "#7c87a0", "#2c3548", "#566c81", "#a2aab8"),
}
UNIVERSITY_COLORS = {name: PALETTES[name][0] for name in ("UPV", "KTH", "Chalmers")}


def line(df, x, y, title, y_label, color=None, *, palette=PALETTES["UPV"], color_map=None):
    fig = px.line(
        df, x=x, y=y, color=color, markers=True,
        title=title, color_discrete_sequence=palette, color_discrete_map=color_map,
    )
    fig.update_layout(xaxis_title="", yaxis_title=y_label, legend_title_text="",
                      margin={"l": 10, "r": 10, "t": 55, "b": 15}, hovermode="x unified")
    if x == "AÑO":
        fig.update_xaxes(dtick=1, tickformat="d")
    return fig


def bar(df, x, y, title, x_label="", y_label="", orientation="v", color=None):
    fig = px.bar(
        df, x=x, y=y, orientation=orientation, color=color,
        title=title, color_discrete_sequence=PALETTES["UPV"],
    )
    fig.update_layout(xaxis_title=x_label, yaxis_title=y_label,
                      legend_title_text="", margin={"l": 10, "r": 10, "t": 55, "b": 15})
    return fig
