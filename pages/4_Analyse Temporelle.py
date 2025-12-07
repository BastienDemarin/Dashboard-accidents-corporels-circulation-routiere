import streamlit as st
import polars as pl
import altair as alt
from typing import Dict
from src.constants.mappings import MOIS_MAP, JOUR_MAP, SHORT_JOUR_MAP, LUM_MAP
from src.plots.figures import create_vertical_bar_chart, create_pie_chart, create_line_chart, create_heatmap

st.set_page_config(page_title="Analyse Temporelle", page_icon="📅", layout="wide")

# Configuration des couleurs
COLORS = {
    "primary": "#FF1919",
    "secondary": "#E02C2C",
    "tertiary": "#FF6B6B",
    "line": "#FF6B6B"
}

COLOR_SCHEMES = {
    "luminosity": "redblue",
    "heatmap": "reds"
}


@st.cache_data
def load_data():
    """Charge et nettoie les données."""
    return pl.read_csv("data/caract-2024.csv", separator=";").drop_nulls()


def map_column_with_join(df: pl.DataFrame, col: str, mapping: Dict, 
                         new_col: str, default: str = "Inconnu") -> pl.DataFrame:
    """Mappe une colonne en utilisant une jointure."""
    map_df = pl.DataFrame({
        col: list(mapping.keys()), 
        new_col: list(mapping.values())
    })
    return (
        df.join(map_df, on=col, how="left")
        .with_columns(pl.col(new_col).fill_null(default))
    )


def add_date_column(df: pl.DataFrame) -> pl.DataFrame:
    """Ajoute une colonne date à partir de an, mois, jour."""
    return df.with_columns(
        pl.date(
            pl.col("an").cast(pl.Int32),
            pl.col("mois").cast(pl.Int32),
            pl.col("jour").cast(pl.Int32)
        ).alias("date_accident")
    )


def extract_hour(df: pl.DataFrame) -> pl.DataFrame:
    """Extrait l'heure à partir de la colonne hrmn."""
    return df.with_columns(
        pl.col("hrmn").str.slice(0, 2).cast(pl.Int32).alias("heure")
    )


def analyze_accidents_by_month(df: pl.DataFrame) -> pl.DataFrame:
    """Analyse les accidents par mois."""
    return (
        df
        .group_by("mois")
        .agg(pl.count().alias("nombre"))
        .sort("mois")
        .pipe(map_column_with_join, "mois", MOIS_MAP, "mois_nom")
    )


def analyze_accidents_by_weekday(df: pl.DataFrame) -> pl.DataFrame:
    """Analyse les accidents par jour de la semaine."""
    return (
        df
        .pipe(add_date_column)
        .with_columns(pl.col("date_accident").dt.weekday().alias("jour_semaine"))
        .group_by("jour_semaine")
        .agg(pl.count().alias("nombre"))
        .sort("jour_semaine")
        .pipe(map_column_with_join, "jour_semaine", JOUR_MAP, "jour_nom")
    )


def analyze_accidents_by_light(df: pl.DataFrame) -> pl.DataFrame:
    """Analyse les accidents par conditions de luminosité."""
    return (
        df
        .group_by("lum")
        .agg(pl.count().alias("nombre"))
        .pipe(map_column_with_join, "lum", LUM_MAP, "luminosite", default="Autres")
    )


def analyze_accidents_by_hour(df: pl.DataFrame) -> pl.DataFrame:
    """Analyse les accidents par heure."""
    return (
        df
        .pipe(extract_hour)
        .filter(pl.col("heure").is_between(0, 23))
        .group_by("heure")
        .agg(pl.count().alias("nombre"))
        .sort("heure")
    )


def analyze_heatmap_data(df: pl.DataFrame) -> pl.DataFrame:
    """Crée les données pour la heatmap jour × heure."""
    return (
        df
        .pipe(add_date_column)
        .pipe(extract_hour)
        .with_columns(pl.col("date_accident").dt.weekday().alias("jour_semaine"))
        .filter(
            pl.col("jour_semaine").is_between(1, 7) &
            pl.col("heure").is_between(0, 23)
        )
        .group_by(["jour_semaine", "heure"])
        .agg(pl.count().alias("nombre"))
        .pipe(map_column_with_join, "jour_semaine", SHORT_JOUR_MAP, "jour_nom", default="??")
    )


def main():
    """Fonction principale de l'application."""
    df_caract = load_data()
    
    st.title("📅 Analyse Temporelle des Accidents")
    
    # Accidents par mois
    st.subheader("Répartition des accidents par mois")
    accidents_mois = analyze_accidents_by_month(df_caract)
    st.altair_chart(
        create_vertical_bar_chart(accidents_mois, "mois_nom", "nombre", COLORS["primary"],
                        x_title="Mois", y_title="Nombre d'accidents"),
        use_container_width=True
    )
    
    # Layout 2 colonnes
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Accidents par jour de la semaine")
        accidents_jour = analyze_accidents_by_weekday(df_caract)
        st.altair_chart(
            create_vertical_bar_chart(accidents_jour, "jour_nom", "nombre", COLORS["secondary"],
                           height=350, x_title="Jour", y_title="Nombre"),
            use_container_width=True
        )
    
    with col2:
        st.subheader("Conditions de luminosité")
        accidents_lum = analyze_accidents_by_light(df_caract)
        st.altair_chart(
            create_pie_chart(accidents_lum, "nombre", "luminosite"),
            use_container_width=True
        )
    
    # Accidents par heure
    st.subheader("Répartition des accidents par tranche horaire")
    accidents_heure = analyze_accidents_by_hour(df_caract)
    st.altair_chart(
        create_line_chart(accidents_heure, "heure", "nombre", COLORS["line"],
                         x_domain=[0, 23]),
        use_container_width=True
    )
    
    # Heatmap
    st.subheader("Heatmap : Jour de la semaine × Heure")
    heatmap_data = analyze_heatmap_data(df_caract)
    st.altair_chart(
        create_heatmap(heatmap_data, "heure", "jour_nom", "nombre",
                      color_scheme=COLOR_SCHEMES["heatmap"]),
        use_container_width=True
    )


if __name__ == "__main__":
    main()