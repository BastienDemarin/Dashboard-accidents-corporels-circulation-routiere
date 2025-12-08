import streamlit as st
import polars as pl
import altair as alt
from typing import Dict, List
from src.constants.mappings import CATV_MAP, MOTOR_MAP, OBS_MAP, GRAV_MAP, CHOC_MAP, MANV_MAP
from src.plots.figures import create_horizontal_bar_chart, create_pie_chart, create_grouped_bar_chart
from src.utilitary.utils import map_column_with_join
st.set_page_config(page_title="Types de Véhicules", page_icon="🚗", layout="wide")

# 
COLORS = {
    "primary": "#98D8C8",
    "secondary": "#F6A192",
    "tertiary": "#B4A7D6",
    "quaternary": "#E8A87C"
}

SEVERITY_COLORS = {
    "domain": ["Tué", "Hospitalisé", "Léger"],
    "range": ["#d62728", "#ff7f0e", "#2ca02c"]
}

PRIORITY_VEHICLES = ["Bicyclette", "VL seul", "Moto >125cm³", "Scooter <50cm³", "VAE", "EDP moteur"]


@st.cache_data
def load_data():
    """Charge et nettoie les données."""
    df_vehicules = pl.read_csv("data/vehicules-2024.csv", separator=";").drop_nulls()
    df_usagers = pl.read_csv("data/usagers-2024.csv", separator=";").drop_nulls()
    return df_vehicules, df_usagers

def analyze_top_vehicles(df_vehicules: pl.DataFrame, top_n: int = 10) -> pl.DataFrame:
    """Analyse le top N des véhicules impliqués."""
    return (
        df_vehicules
        .group_by("catv")
        .agg(pl.count().alias("nombre"))
        .pipe(map_column_with_join, "catv", CATV_MAP, "categorie")
        .sort("nombre", descending=True)
        .head(top_n)
    )


def analyze_motorization(df_vehicules: pl.DataFrame) -> pl.DataFrame:
    """Analyse la motorisation des véhicules."""
    return (
        df_vehicules
        .filter(pl.col("motor").is_in(list(MOTOR_MAP.keys())))
        .group_by("motor")
        .agg(pl.count().alias("nombre"))
        .pipe(map_column_with_join, "motor", MOTOR_MAP, "type_motor")
    )


def analyze_obstacles(df_vehicules: pl.DataFrame, top_n: int = 8) -> pl.DataFrame:
    """Analyse les obstacles heurtés."""
    return (
        df_vehicules
        .filter(pl.col("obs").is_in(list(OBS_MAP.keys())))
        .group_by("obs")
        .agg(pl.count().alias("nombre"))
        .pipe(map_column_with_join, "obs", OBS_MAP, "obstacle")
        .sort("nombre", descending=True)
        .head(top_n)
    )


def analyze_victims_by_vehicle(df_vehicules: pl.DataFrame, df_usagers: pl.DataFrame, 
                                vehicle_filter: List[str] = None) -> pl.DataFrame:
    """Analyse la gravité des victimes selon le type de véhicule."""
    result = (
        df_vehicules
        .join(df_usagers, on=["Num_Acc", "id_vehicule"])
        .filter(pl.col("grav").is_in(list(GRAV_MAP.keys())))
        .pipe(map_column_with_join, "catv", CATV_MAP, "vehicule")
        .pipe(map_column_with_join, "grav", GRAV_MAP, "gravite")
        .filter(pl.col("vehicule").is_not_null())
        .group_by(["vehicule", "gravite"])
        .agg(pl.count().alias("nombre"))
    )
    
    if vehicle_filter:
        result = result.filter(pl.col("vehicule").is_in(vehicle_filter))
    
    return result


def analyze_collision_points(df_vehicules: pl.DataFrame) -> pl.DataFrame:
    """Analyse les points de choc initial."""
    return (
        df_vehicules
        .filter(pl.col("choc").is_in(list(CHOC_MAP.keys())))
        .group_by("choc")
        .agg(pl.count().alias("nombre"))
        .pipe(map_column_with_join, "choc", CHOC_MAP, "point_choc")
        .sort("nombre", descending=True)
    )


def analyze_maneuvers(df_vehicules: pl.DataFrame, top_n: int = 10) -> pl.DataFrame:
    """Analyse les principales manœuvres avant l'accident."""
    return (
        df_vehicules
        .filter(pl.col("manv").is_in(list(MANV_MAP.keys())))
        .group_by("manv")
        .agg(pl.count().alias("nombre"))
        .pipe(map_column_with_join, "manv", MANV_MAP, "manoeuvre")
        .sort("nombre", descending=True)
        .head(top_n)
    )


def main():
    """Fonction principale de l'application."""
    df_vehicules, df_usagers = load_data()
    
    st.title("🚗 Analyse par Types de Véhicules")
    
    # Top 10 des véhicules
    st.subheader("Top 10 des véhicules impliqués",divider="gray")
    vehicules_cat = analyze_top_vehicles(df_vehicules)
    st.altair_chart(
        create_horizontal_bar_chart(vehicules_cat, "nombre", "categorie", COLORS["primary"],
                        x_title="Nombre", y_title="Type de véhicule"),
        use_container_width=True
    )
    
    # Motorisation et Obstacles
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Motorisation des véhicules",divider="gray")
        motorisation = analyze_motorization(df_vehicules)
        st.altair_chart(
            create_pie_chart(motorisation, "nombre", "type_motor"),
            use_container_width=True
        )
    
    with col2:
        # Victimes par type de véhicule
        st.subheader("Gravité des victimes selon le type de véhicule",divider="gray")
        veh_victimes = analyze_victims_by_vehicle(df_vehicules, df_usagers, PRIORITY_VEHICLES)
        st.altair_chart(
            create_grouped_bar_chart(veh_victimes, "vehicule", "nombre", "gravite"),
            use_container_width=True
        )
    
    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("Obstacles heurtés",divider="gray")
        obstacles = analyze_obstacles(df_vehicules)
        st.altair_chart(
            create_horizontal_bar_chart(obstacles, "nombre", "obstacle", color="darkred"
                                        , x_title="Nombre", y_title=""),
            use_container_width=True
        )
    with col2:
        # Point de choc
        st.subheader("Point de choc initial",divider="gray")
        choc = analyze_collision_points(df_vehicules)
        st.altair_chart(
            create_horizontal_bar_chart(choc, "nombre", "point_choc", color="darkgreen",
                            x_title="Nombre", y_title="Point de choc"),
            use_container_width=True
        )
    with col3:
        # Manoeuvres
        st.subheader("Principales manœuvres avant l'accident",divider="gray")
        manoeuvres = analyze_maneuvers(df_vehicules)
        st.altair_chart(
            create_horizontal_bar_chart(manoeuvres, "nombre", "manoeuvre", color="darkblue",
                            x_title="Nombre", y_title="Manœuvre"),
            use_container_width=True
        )


if __name__ == "__main__":
    main()