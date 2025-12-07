import streamlit as st
import polars as pl
import altair as alt
from typing import Dict, List
from src.constants.mappings import ATM_MAP, SURF_MAP, LUM_MAP, GRAV_MAP
from src.plots.figures import create_horizontal_bar_chart, create_pie_chart

st.set_page_config(page_title="Conditions Météo", page_icon="🌦️", layout="wide")


# Configuration des couleurs
COLORS = {
    "main": "#4C72B0",
    "alt": "#55A3D8",
    "palette": ["#4C72B0", "#55A3D8", "#88C6ED", "#A1D9F7"]
}

SEVERITY_CONFIG = {
    "domain": ["Tué", "Hospitalisé", "Léger"],
    "range": ["#d62728", "#ff7f0e", "#2ca02c"]
}

PRIORITY_WEATHER = ["Normale", "Pluie légère", "Pluie forte", "Brouillard", "Temps couvert"]


@st.cache_data
def load_data():
    """Charge et nettoie les données."""
    df_caract = pl.read_csv("data/caract-2024.csv", separator=";").drop_nulls()
    df_lieux = pl.read_csv("data/lieux-2024.csv", separator=";").drop_nulls()
    df_usagers = pl.read_csv("data/usagers-2024.csv", separator=";").drop_nulls()
    return df_caract, df_lieux, df_usagers


def map_column_with_join(df: pl.DataFrame, col: str, mapping: Dict, 
                         new_col: str, default: str = "Autres") -> pl.DataFrame:
    """
    Mappe une colonne en utilisant une jointure.
    Plus performant pour les grands DataFrames.
    """
    map_df = pl.DataFrame({
        col: list(mapping.keys()), 
        new_col: list(mapping.values())
    })
    return (
        df.join(map_df, on=col, how="left")
        .with_columns(pl.col(new_col).fill_null(default))
    )

def create_grouped_bar_chart(data: pl.DataFrame, x: str, y: str, color: str,
                             color_config: Dict = None, height: int = 400) -> alt.Chart:
    """Crée un graphique en barres groupées."""
    chart = alt.Chart(data.to_pandas()).mark_bar().encode(
        x=alt.X(f"{x}:N", title=x.replace("_", " ").title()),
        y=alt.Y(f"{y}:Q", title=y.replace("_", " ").title()),
        xOffset=f"{color}:N",
        tooltip=[x, color, y]
    ).properties(height=height)
    
    if color_config:
        chart = chart.encode(
            color=alt.Color(f"{color}:N", title=color.replace("_", " ").title(),
                          scale=alt.Scale(**color_config))
        )
    else:
        chart = chart.encode(
            color=alt.Color(f"{color}:N", title=color.replace("_", " ").title(),
                          scale=alt.Scale(range=COLORS["palette"]))
        )
    
    return chart


def analyze_atmospheric_conditions(df_caract: pl.DataFrame) -> pl.DataFrame:
    """Analyse les conditions atmosphériques."""
    return (
        df_caract
        .filter(pl.col("atm") != -1)
        .group_by("atm")
        .agg(pl.count().alias("nombre"))
        .pipe(map_column_with_join, "atm", ATM_MAP, "condition")
        .sort("nombre", descending=True)
    )


def analyze_surface_conditions(df_lieux: pl.DataFrame) -> pl.DataFrame:
    """Analyse l'état de la surface."""
    return (
        df_lieux
        .filter(pl.col("surf") != -1)
        .group_by("surf")
        .agg(pl.count().alias("nombre"))
        .pipe(map_column_with_join, "surf", SURF_MAP, "etat_surf")
    )


def analyze_weather_mortality(df_caract: pl.DataFrame, df_usagers: pl.DataFrame,
                              top_n: int = 5) -> pl.DataFrame:
    """Analyse l'impact météo sur la mortalité."""
    return (
        df_caract
        .join(df_usagers, on="Num_Acc", how="left")
        .filter((pl.col("atm") != -1) & (pl.col("grav").is_in(list(GRAV_MAP.keys()))))
        .pipe(map_column_with_join, "atm", ATM_MAP, "meteo")
        .group_by("meteo")
        .agg((pl.col("grav") == 2).sum().alias("tues"))
        .sort("tues", descending=True)
        .head(top_n)
    )


def analyze_weather_by_light(df_caract: pl.DataFrame,
                             weather_filter: List[str] = None) -> pl.DataFrame:
    """Analyse les conditions atmosphériques selon la luminosité."""
    result = (
        df_caract
        .filter((pl.col("atm") != -1) & (pl.col("lum").is_in([1, 2, 3, 5])))
        .group_by(["atm", "lum"])
        .agg(pl.count().alias("nombre"))
        .pipe(map_column_with_join, "atm", ATM_MAP, "meteo")
        .pipe(map_column_with_join, "lum", LUM_MAP, "luminosite")
    )
    
    if weather_filter:
        result = result.filter(pl.col("meteo").is_in(weather_filter))
    
    return result


def analyze_severity_by_surface(df_lieux: pl.DataFrame, 
                                df_usagers: pl.DataFrame) -> pl.DataFrame:
    """Analyse la gravité des accidents selon l'état de la surface."""
    return (
        df_lieux
        .join(df_usagers, on="Num_Acc", how="left")
        .group_by(["surf", "grav"])
        .agg(pl.count().alias("nombre"))
        .pipe(map_column_with_join, "surf", SURF_MAP, "surface")
        .pipe(map_column_with_join, "grav", GRAV_MAP, "gravite", default="Inconnu")
    )


def main():
    """Fonction principale de l'application."""
    df_caract, df_lieux, df_usagers = load_data()
    
    st.title("🌦️ Conditions Météorologiques")
    
    # Conditions atmosphériques
    st.subheader("Répartition par conditions atmosphériques")
    conditions = analyze_atmospheric_conditions(df_caract)
    st.altair_chart(
        create_horizontal_bar_chart(conditions, "nombre", "condition", COLORS["main"],
                        x_title="Nombre d'accidents", y_title="Condition"),
        use_container_width=True
    )
    
    # Layout 2 colonnes
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("État de la surface")
        surface = analyze_surface_conditions(df_lieux)
        st.altair_chart(
            create_pie_chart(surface, "nombre", "etat_surf"),
            use_container_width=True
        )
    
    with col2:
        st.subheader("Impact météo sur la mortalité")
        meteo_gravite = analyze_weather_mortality(df_caract, df_usagers)
        st.altair_chart(
            create_horizontal_bar_chart(meteo_gravite, "tues", "meteo", COLORS["alt"],
                           height=350, x_title="Nombre de tués", y_title="Condition"),
            use_container_width=True
        )
    
    # Météo vs Luminosité
    st.subheader("Conditions atmosphériques selon la luminosité")
    meteo_lum = analyze_weather_by_light(df_caract, PRIORITY_WEATHER)
    st.altair_chart(
        create_grouped_bar_chart(meteo_lum, "luminosite", "nombre", "meteo"),
        use_container_width=True
    )
    
    # Gravité selon surface
    st.subheader("Gravité des accidents selon l'état de la surface")
    surf_gravite = analyze_severity_by_surface(df_lieux, df_usagers)
    st.altair_chart(
        create_grouped_bar_chart(surf_gravite, "surface", "nombre", "gravite", SEVERITY_CONFIG),
        use_container_width=True
    )


if __name__ == "__main__":
    main()