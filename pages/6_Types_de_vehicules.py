import streamlit as st
import polars as pl
import altair as alt
from typing import Dict, List
from src.constants.mappings import CATV_MAP, MOTOR_MAP, OBS_MAP, GRAV_MAP, CHOC_MAP, MANV_MAP
from src.plots.figures import create_horizontal_bar_chart, create_pie_chart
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


def map_column_with_dict(df: pl.DataFrame, col: str, mapping: Dict, new_col: str) -> pl.DataFrame:
    """Mappe une colonne avec un dictionnaire en utilisant replace pour les types numériques."""
    if df.schema[col] in (pl.Int64, pl.Int32, pl.Int16, pl.Int8):
        # Pour les colonnes numériques, convertir en string puis utiliser replace
        return df.with_columns(
            pl.col(col)
            .cast(pl.Utf8)
            .replace({str(k): v for k, v in mapping.items()})
            .alias(new_col)
        )
    else:
        # Pour les autres types, utiliser map_elements
        return df.with_columns(
            pl.col(col).map_elements(lambda x: mapping.get(x), return_dtype=pl.Utf8).alias(new_col)
        )


def analyze_top_vehicles(df_vehicules: pl.DataFrame, top_n: int = 10) -> pl.DataFrame:
    """Analyse le top N des véhicules impliqués."""
    return (
        df_vehicules
        .group_by("catv")
        .agg(pl.count().alias("nombre"))
        .pipe(map_column_with_dict, "catv", CATV_MAP, "categorie")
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
        .pipe(map_column_with_dict, "motor", MOTOR_MAP, "type_motor")
    )


def analyze_obstacles(df_vehicules: pl.DataFrame, top_n: int = 8) -> pl.DataFrame:
    """Analyse les obstacles heurtés."""
    return (
        df_vehicules
        .filter(pl.col("obs").is_in(list(OBS_MAP.keys())))
        .group_by("obs")
        .agg(pl.count().alias("nombre"))
        .pipe(map_column_with_dict, "obs", OBS_MAP, "obstacle")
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
        .pipe(map_column_with_dict, "catv", CATV_MAP, "vehicule")
        .pipe(map_column_with_dict, "grav", GRAV_MAP, "gravite")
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
        .pipe(map_column_with_dict, "choc", CHOC_MAP, "point_choc")
        .sort("nombre", descending=True)
    )


def analyze_maneuvers(df_vehicules: pl.DataFrame, top_n: int = 10) -> pl.DataFrame:
    """Analyse les principales manœuvres avant l'accident."""
    return (
        df_vehicules
        .filter(pl.col("manv").is_in(list(MANV_MAP.keys())))
        .group_by("manv")
        .agg(pl.count().alias("nombre"))
        .pipe(map_column_with_dict, "manv", MANV_MAP, "manoeuvre")
        .sort("nombre", descending=True)
        .head(top_n)
    )


def create_stacked_bar_chart(data: pl.DataFrame, x: str, y: str, color: str, 
                             color_config: Dict, height: int = 400) -> alt.Chart:
    """Crée un graphique en barres empilées avec configuration de couleurs."""
    return alt.Chart(data.to_pandas()).mark_bar().encode(
        x=alt.X(f"{x}:N", title=x.replace("_", " ").title()),
        y=alt.Y(f"{y}:Q", title=y.replace("_", " ").title()),
        color=alt.Color(
            f"{color}:N",
            legend=alt.Legend(title=color.replace("_", " ").title()),
            scale=alt.Scale(**color_config)
        ),
        xOffset=f"{color}:N",
        tooltip=[x, color, y]
    ).properties(height=height)


def main():
    """Fonction principale de l'application."""
    df_vehicules, df_usagers = load_data()
    
    st.title("🚗 Analyse par Types de Véhicules")
    
    # Top 10 des véhicules
    st.subheader("Top 10 des véhicules impliqués")
    vehicules_cat = analyze_top_vehicles(df_vehicules)
    st.altair_chart(
        create_horizontal_bar_chart(vehicules_cat, "nombre", "categorie", COLORS["primary"],
                        x_title="Nombre", y_title="Type de véhicule"),
        use_container_width=True
    )
    
    # Motorisation et Obstacles
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Motorisation des véhicules")
        motorisation = analyze_motorization(df_vehicules)
        st.altair_chart(
            create_pie_chart(motorisation, "nombre", "type_motor"),
            use_container_width=True
        )
    
    with col2:
        st.subheader("Obstacles heurtés")
        obstacles = analyze_obstacles(df_vehicules)
        st.altair_chart(
            create_horizontal_bar_chart(obstacles, "nombre", "obstacle", COLORS["secondary"],
                           height=350, x_title="Nombre", y_title=""),
            use_container_width=True
        )
    
    # Victimes par type de véhicule
    st.subheader("Gravité des victimes selon le type de véhicule")
    veh_victimes = analyze_victims_by_vehicle(df_vehicules, df_usagers, PRIORITY_VEHICLES)
    st.altair_chart(
        create_stacked_bar_chart(veh_victimes, "vehicule", "nombre", "gravite", SEVERITY_COLORS),
        use_container_width=True
    )
    
    # Point de choc
    st.subheader("Point de choc initial")
    choc = analyze_collision_points(df_vehicules)
    st.altair_chart(
        create_horizontal_bar_chart(choc, "nombre", "point_choc", COLORS["tertiary"],
                        x_title="Nombre", y_title="Point de choc"),
        use_container_width=True
    )
    
    # Manœuvres
    st.subheader("Principales manœuvres avant l'accident")
    manoeuvres = analyze_maneuvers(df_vehicules)
    st.altair_chart(
        create_horizontal_bar_chart(manoeuvres, "nombre", "manoeuvre", COLORS["quaternary"],
                        x_title="Nombre", y_title="Manœuvre"),
        use_container_width=True
    )


if __name__ == "__main__":
    main()