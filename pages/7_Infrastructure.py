import streamlit as st
import polars as pl
import altair as alt
from typing import Dict
from src.constants.mappings import ROAD_TYPES, INTERSECTION_TYPES, PROFILE_TYPES, TRACE_TYPES, CIRCULATION_TYPES, INFRASTRUCTURE_TYPES
from src.plots.figures import create_horizontal_bar_chart, create_pie_chart

st.set_page_config(page_title="Infrastructure", page_icon="🛣️", layout="wide")

# 
COLORS = {
    "primary": "#95E1D3",
    "secondary": "#F38181",
    "tertiary": "#AA96DA",
    "quaternary": "#FCBAD3",
    "quinary": "#6C5B7B",
    "senary": "#C06C84"
}


@st.cache_data
def load_data():
    """Charge et nettoie les données."""
    df_caract = pl.read_csv("data/caract-2024.csv", separator=";").drop_nulls()
    df_lieux = pl.read_csv("data/lieux-2024.csv", separator=";").drop_nulls()
    return df_caract, df_lieux


def map_categories(df: pl.DataFrame, col: str, mapping: Dict, new_col: str, default: str = "Autre") -> pl.DataFrame:
    """Applique un mapping de catégories à une colonne."""
    expr = None
    for key, value in mapping.items():
        if expr is None:
            expr = pl.when(pl.col(col) == key).then(pl.lit(value))
        else:
            expr = expr.when(pl.col(col) == key).then(pl.lit(value))
    expr = expr.otherwise(pl.lit(default))
    return df.with_columns(expr.alias(new_col))

def analyze_road_types(df_lieux: pl.DataFrame) -> pl.DataFrame:
    """Analyse les types de routes."""
    return (
        df_lieux
        .group_by("catr")
        .agg(pl.count().alias("nombre"))
        .pipe(map_categories, "catr", ROAD_TYPES, "type_route")
        .sort("nombre", descending=True)
    )


def analyze_intersections(df_caract: pl.DataFrame) -> pl.DataFrame:
    """Analyse les types d'intersections."""
    return (
        df_caract
        .filter(pl.col("int") != 1)
        .group_by("int")
        .agg(pl.count().alias("nombre"))
        .pipe(map_categories, "int", INTERSECTION_TYPES, "type_inter")
    )


def analyze_agglomeration(df_caract: pl.DataFrame) -> pl.DataFrame:
    """Analyse la répartition agglomération/hors agglomération."""
    return (
        df_caract
        .group_by("agg")
        .agg(pl.count().alias("nombre"))
        .with_columns(
            pl.when(pl.col("agg") == 1)
            .then(pl.lit("Hors agglomération"))
            .otherwise(pl.lit("En agglomération"))
            .alias("localisation")
        )
    )


def analyze_profile(df_lieux: pl.DataFrame) -> pl.DataFrame:
    """Analyse le profil en long."""
    return (
        df_lieux
        .filter(pl.col("prof") != -1)
        .group_by("prof")
        .agg(pl.count().alias("nombre"))
        .pipe(map_categories, "prof", PROFILE_TYPES, "profil")
    )


def analyze_trace(df_lieux: pl.DataFrame) -> pl.DataFrame:
    """Analyse le tracé en plan."""
    return (
        df_lieux
        .filter(pl.col("plan") != -1)
        .group_by("plan")
        .agg(pl.count().alias("nombre"))
        .pipe(map_categories, "plan", TRACE_TYPES, "trace")
    )


def analyze_circulation(df_lieux: pl.DataFrame) -> pl.DataFrame:
    """Analyse le régime de circulation."""
    return (
        df_lieux
        .filter(pl.col("circ") != "-1")
        .group_by("circ")
        .agg(pl.count().alias("nombre"))
        .pipe(map_categories, "circ", CIRCULATION_TYPES, "regime")
    )


def analyze_infrastructure(df_lieux: pl.DataFrame) -> pl.DataFrame:
    """Analyse les infrastructures spéciales."""
    return (
        df_lieux
        .with_columns(pl.col("infra").cast(pl.Int32, strict=False))
        .filter(pl.col("infra").is_between(1, 9))
        .group_by("infra")
        .agg(pl.count().alias("nombre"))
        .pipe(map_categories, "infra", INFRASTRUCTURE_TYPES, "infrastructure")
        .sort("nombre", descending=True)
    )


def main():
    """Fonction principale de l'application."""
    df_caract, df_lieux = load_data()
    
    st.title("🛣️ Analyse de l'Infrastructure")
    
    # Types de routes
    st.subheader("Accidents par type de route")
    routes = analyze_road_types(df_lieux)
    st.altair_chart(
        create_horizontal_bar_chart(routes, "nombre", "type_route", COLORS["primary"], 
                        x_title="Nombre d'accidents", y_title="Type de route"),
        use_container_width=True
    )
    
    # Intersections et agglomération
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Types d'intersections")
        intersections = analyze_intersections(df_caract)
        st.altair_chart(
            create_horizontal_bar_chart(intersections, "nombre", "type_inter", COLORS["secondary"], 
                           height=350, x_title="Nombre", y_title="Type"),
            use_container_width=True
        )
    
    with col2:
        st.subheader("Agglomération vs Hors agglomération")
        agglo = analyze_agglomeration(df_caract)
        chart_agglo = alt.Chart(agglo.to_pandas()).mark_bar(color=COLORS["tertiary"]).encode(
            x=alt.X("localisation:N", title=""),
            y=alt.Y("nombre:Q", title="Nombre d'accidents"),
            color=alt.Color("localisation:N", legend=None,
                          scale=alt.Scale(range=[COLORS["tertiary"], COLORS["quaternary"]])),
            tooltip=["localisation", "nombre"]
        ).properties(height=350)
        st.altair_chart(chart_agglo, use_container_width=True)
    
    # Configuration de la route
    st.subheader("Configuration de la route")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Profil en long (dénivelé)**")
        profil = analyze_profile(df_lieux)
        st.altair_chart(create_pie_chart(profil, "nombre", "profil"), use_container_width=True)
    
    with col2:
        st.markdown("**Tracé en plan (courbe)**")
        trace = analyze_trace(df_lieux)
        st.altair_chart(create_pie_chart(trace, "nombre", "trace"), use_container_width=True)
    
    # Régime de circulation
    st.subheader("Régime de circulation")
    circulation = analyze_circulation(df_lieux)
    st.altair_chart(
        create_horizontal_bar_chart(circulation, "nombre", "regime", COLORS["quinary"], 
                        height=300, x_title="Nombre d'accidents", y_title="Régime"),
        use_container_width=True
    )
    
    # Infrastructures spéciales
    st.subheader("Aménagements et infrastructures spéciales")
    infra = analyze_infrastructure(df_lieux)
    st.altair_chart(
        create_horizontal_bar_chart(infra, "nombre", "infrastructure", COLORS["senary"], 
                        height=350, x_title="Nombre d'accidents", y_title="Infrastructure"),
        use_container_width=True
    )


if __name__ == "__main__":
    main()