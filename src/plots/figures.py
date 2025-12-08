import polars as pl
import altair as alt
from typing import Dict, Tuple

def create_horizontal_bar_chart(data: pl.DataFrame, x: str, y: str, color: str, 
                     height: int = 400, x_title: str = None, y_title: str = None) -> alt.Chart:
    """Crée un graphique en barres horizontal standardisé."""
    return alt.Chart(data.to_pandas()).mark_bar(color=color).encode(
        x=alt.X(f"{x}:Q", title=x_title or x),
        y=alt.Y(f"{y}:N", title=y_title or y, sort="-x"),
        tooltip=[y, x]
    ).properties(height=height)


def create_vertical_bar_chart(data: pl.DataFrame, x: str, y: str, color: str,
                     height: int = 400, x_title: str = None, y_title: str = None) -> alt.Chart:
    """Crée un graphique en barres vertical standardisé."""
    return alt.Chart(data.to_pandas()).mark_bar(color=color).encode(
        x=alt.X(f"{x}:N", title=x_title or x),
        y=alt.Y(f"{y}:Q", title=y_title or y),
        tooltip=[x, y]
    ).properties(height=height)


def create_pie_chart(data: pl.DataFrame, theta: str, color_col: str, height: int = 350) -> alt.Chart:
    """Crée un graphique en camembert standardisé."""
    return alt.Chart(data.to_pandas()).mark_arc(innerRadius=60).encode(
        theta=alt.Theta(f"{theta}:Q"),
        color=alt.Color(f"{color_col}:N", legend=alt.Legend(title=color_col.capitalize())),
        tooltip=[color_col, theta]
    ).properties(height=height)


def create_line_chart(data: pl.DataFrame, x: str, y: str, color: str,
                      height: int = 400, x_domain: list = None) -> alt.Chart:
    """Crée un graphique en ligne avec points."""
    chart = alt.Chart(data.to_pandas()).mark_line(
        point=True,
        color=color,
        strokeWidth=3
    ).encode(
        x=alt.X(f"{x}:Q", title=x.capitalize()),
        y=alt.Y(f"{y}:Q", title=y.replace("_", " ").title()),
        tooltip=[x, y]
    ).properties(height=height)
    
    if x_domain:
        chart = chart.encode(
            x=alt.X(f"{x}:Q", title=x.capitalize(), scale=alt.Scale(domain=x_domain))
        )
    
    return chart


def create_heatmap(data: pl.DataFrame, x: str, y: str, color: str,
                   height: int = 300, color_scheme: str = "reds") -> alt.Chart:
    """Crée une heatmap standardisée."""
    return alt.Chart(data.to_pandas()).mark_rect().encode(
        x=alt.X(f"{x}:O", title=x.capitalize()),
        y=alt.Y(f"{y}:N", title=y.capitalize()),
        color=alt.Color(f"{color}:Q", title=color.capitalize(),
                       scale=alt.Scale(scheme=color_scheme)),
        tooltip=[y, x, color]
    ).properties(height=height)


def create_pyramid_chart(data: pl.DataFrame, x: str, y: str, color: str, height: int = 500) -> alt.Chart:
    """Crée une pyramide des âges."""
    return alt.Chart(data.to_pandas()).mark_bar().encode(
        x=alt.X(f"{x}:Q", title="Nombre de victimes"),
        y=alt.Y(f"{y}:O", title="Tranche d'âge"),
        color=alt.Color(f"{color}:N", legend=alt.Legend(title="Sexe")),
        tooltip=[y, color, "len"]
    ).properties(height=height)


def create_area_chart(data: pl.DataFrame, x: str, y: str, color: str,
                     color_config: Dict, height: int = 400, x_domain: Tuple = None) -> alt.Chart:
    """Crée un graphique en aires empilées."""
    chart = alt.Chart(data.to_pandas()).mark_area(opacity=0.7).encode(
        x=alt.X(f"{x}:Q", title=x.capitalize()),
        y=alt.Y(f"{y}:Q", title=y.replace("_", " ").title(), stack="zero"),
        color=alt.Color(f"{color}:N", 
                       legend=alt.Legend(title=color.capitalize()),
                       scale=alt.Scale(**color_config)),
        tooltip=[x, color, y]
    ).properties(height=height)
    
    if x_domain:
        chart = chart.encode(
            x=alt.X(f"{x}:Q", title=x.capitalize(), scale=alt.Scale(domain=list(x_domain)))
        )
    
    return chart


def create_grouped_bar_chart(data: pl.DataFrame, x: str, y: str, color: str,
                             height: int = 350) -> alt.Chart:
    """Crée un graphique en barres groupées."""
    return alt.Chart(data.to_pandas()).mark_bar().encode(
        x=alt.X(f"{x}:N", title=x.capitalize()),
        y=alt.Y(f"{y}:Q", title=y.capitalize()),
        color=alt.Color(f"{color}:N", legend=alt.Legend(title=color.replace("_", " ").title())),
        xOffset=f"{color}:N",
        tooltip=[color, x, y]
    ).properties(height=height)