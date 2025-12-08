"""Application Streamlit - Vue d'ensemble des accidents 2024."""
import streamlit as st
import polars as pl
from typing import List, Tuple
from src.components.component import custom_metric
from src.calculations.analytics import (
    get_total_accidents,
    get_all_casualties,
    get_casualties_by_gender_and_severity,
    get_average_age,
    get_killed_by_category,
    get_most_dangerous_month,
    get_most_dangerous_day,
    get_night_accidents_percentage,
    get_weekend_accidents,
    get_rain_accidents,
    get_normal_conditions_percentage,
    get_wet_surface_accidents,
    get_fog_accidents,
    get_urban_accidents_percentage,
    get_intersection_accidents,
    get_departmental_road_accidents,
    get_roundabout_accidents,
    get_frontal_collisions,
    get_no_collision_accidents,
    get_pedestrian_casualties,
    get_multiple_collisions,
    get_mortality_rate,
    get_fatal_accidents,
    get_killed_outside_urban,
    get_one_way_accidents,
    get_separated_lanes_accidents,
    get_accidents_per_col_values,
    SEVERITY_CODES,
    GENDER_CODES,
    USER_CATEGORY,
    CURVE_TYPES,
    SLOPE_TYPES,
)

st.set_page_config(page_title="Vue d'ensemble", page_icon="📊", layout="wide")


@st.cache_data
def load_data() -> Tuple[pl.DataFrame, pl.DataFrame, pl.DataFrame]:
    """Charge toutes les données nécessaires."""
    df_caract = pl.read_csv("data/caract-2024.csv", separator=";").drop_nulls()
    df_usagers = pl.read_csv("data/usagers-2024.csv", separator=";").drop_nulls()
    df_lieux = pl.read_csv("data/lieux-2024.csv", separator=";").drop_nulls()
    return df_caract, df_usagers, df_lieux


def format_number(value: int) -> str:
    """Formate un nombre avec séparateur de milliers."""
    return f"{value:,}".replace(",", " ")


def format_percentage(value: float, decimals: int = 1) -> str:
    """Formate un pourcentage."""
    return f"{value:.{decimals}f}%"


def display_section(title: str, metrics: List[Tuple[str, str, str, str]]):
    """Affiche une section avec plusieurs métriques."""
    st.header(title)
    cols = st.columns(4)
    for idx, (label, value, icon, color) in enumerate(metrics):
        with cols[idx]:
            custom_metric(label, value, icon, color)


def main():
    """Fonction principale de l'application."""
    st.title("📊 Vue d'ensemble des accidents 2024")
    
    # Chargement des données
    df_caract, df_usagers, df_lieux = load_data()
    
    # Calculs préliminaires
    total_accidents = get_total_accidents(df_caract)
    casualties = get_all_casualties(df_usagers)
    
    # Statistiques générales
    display_section("📊 Statistiques Générales", [
        ("Nombre total d'accidents", format_number(total_accidents), "🚗", "#FF4B4B"),
        ("Personnes tuées", format_number(casualties["killed"]), "💀", "#FF4B4B"),
        ("Blessés graves", format_number(casualties["serious"]), "🚑", "#FF4B4B"),
        ("Blessés légers", format_number(casualties["light"]), "🩹", "#FF4B4B")
    ])
    
    # Analyse démographique
    women_killed = get_casualties_by_gender_and_severity(
        df_usagers, GENDER_CODES["female"], SEVERITY_CODES["killed"]
    )
    men_killed = get_casualties_by_gender_and_severity(
        df_usagers, GENDER_CODES["male"], SEVERITY_CODES["killed"]
    )
    avg_age = get_average_age(df_usagers)
    drivers_killed = get_killed_by_category(df_usagers, USER_CATEGORY["driver"])
    
    display_section("👥 Analyse Démographique", [
        ("Femmes tuées", format_number(women_killed), "👩", "#5300EC"),
        ("Hommes tués", format_number(men_killed), "👨", "#5300EC"),
        ("Âge moyen des usagers", f"{avg_age:.1f} ans", "📅", "#5300EC"),
        ("Conducteurs tués", format_number(drivers_killed), "🚘", "#5300EC")
    ])
    
    # Répartition temporelle
    most_dangerous_month = get_most_dangerous_month(df_caract)
    most_dangerous_day = get_most_dangerous_day(df_caract)
    night_pct = get_night_accidents_percentage(df_caract, total_accidents)
    weekend_accidents = get_weekend_accidents(df_caract)
    
    display_section("🕐 Répartition Temporelle", [
        ("Mois le plus accidentogène", most_dangerous_month, "📆", "#FBFF07FF"),
        ("Jour le plus accidentogène", most_dangerous_day, "📅", "#FBFF07FF"),
        ("Accidents de nuit", format_percentage(night_pct), "🌙", "#FBFF07FF"),
        ("Accidents le week-end", format_number(weekend_accidents), "🎉", "#FBFF07FF")
    ])
    
    # Conditions environnementales
    rain_accidents = get_rain_accidents(df_caract)
    normal_pct = get_normal_conditions_percentage(df_caract, total_accidents)
    wet_surface = get_wet_surface_accidents(df_lieux)
    fog_accidents = get_fog_accidents(df_caract)
    
    display_section("🌦️ Conditions Environnementales", [
        ("Accidents par temps de pluie", format_number(rain_accidents), "🌧️", "#0077FFFF"),
        ("Conditions normales", format_percentage(normal_pct), "☀️", "#0077FFFF"),
        ("Chaussée mouillée/glissante", format_number(wet_surface), "💧", "#0077FFFF"),
        ("Accidents avec brouillard", format_number(fog_accidents), "🌫️", "#0077FFFF")
    ])
    
    # Infrastructure & Circulation
    urban_pct = get_urban_accidents_percentage(df_caract, total_accidents)
    intersection_accidents = get_intersection_accidents(df_caract)
    dept_road = get_departmental_road_accidents(df_lieux)
    roundabout = get_roundabout_accidents(df_caract)
    
    display_section("🛣️ Infrastructure & Circulation", [
        ("En agglomération", format_percentage(urban_pct), "🏙️", "#008B1ED6"),
        ("Accidents en intersection", format_number(intersection_accidents), "🚦", "#008B1ED6"),
        ("Sur routes départementales", format_number(dept_road), "🛣️", "#008B1ED6"),
        ("Accidents sur giratoire", format_number(roundabout), "🔄", "#008B1ED6")
    ])
    
    # Facteurs dominants
    frontal = get_frontal_collisions(df_caract)
    no_collision = get_no_collision_accidents(df_caract)
    pedestrian = get_pedestrian_casualties(df_usagers)
    multiple = get_multiple_collisions(df_caract)
    
    display_section("⚠️ Facteurs Dominants", [
        ("Collisions frontales", format_number(frontal), "💥", "#FFA600D5"),
        ("Sans collision", format_number(no_collision), "🚗", "#FFA600D5"),
        ("Piétons victimes", format_number(pedestrian), "🚶", "#FFA600D5"),
        ("Collisions multiples (3+ véh.)", format_number(multiple), "🚙", "#FFA600D5")
    ])
    
    # Analyse de gravité
    mortality_rate = get_mortality_rate(casualties["killed"], df_usagers.height)
    fatal_accidents = get_fatal_accidents(df_caract, df_usagers)
    killed_outside = get_killed_outside_urban(df_caract, df_usagers)
    passengers_killed = get_killed_by_category(df_usagers, USER_CATEGORY["passenger"])
    
    display_section("🔴 Analyse de Gravité", [
        ("Taux de mortalité", format_percentage(mortality_rate, 2), "📉", "#FF0000D4"),
        ("Accidents mortels", format_number(fatal_accidents), "☠️", "#FF0000D4"),
        ("Tués hors agglomération", format_number(killed_outside), "🛣️", "#FF0000D4"),
        ("Passagers tués", format_number(passengers_killed), "🧑‍🤝‍🧑", "#FF0000D4")
    ])
    
    # Circulation et Conditions
    one_way = get_one_way_accidents(df_lieux)
    separated = get_separated_lanes_accidents(df_lieux)
    curves = get_accidents_per_col_values(df_lieux, "plan", CURVE_TYPES)
    slopes = get_accidents_per_col_values(df_lieux, "prof", SLOPE_TYPES)
    
    display_section("🚦 Circulation et Conditions", [
        ("Accidents à sens unique", format_number(one_way), "➡️", "#9B9B9BD3"),
        ("Chaussées séparées", format_number(separated), "↔️", "#9B9B9BD3"),
        ("Accidents en courbe/virage", format_number(curves), "🔃", "#9B9B9BD3"),
        ("Accidents en pente/dénivelé", format_number(slopes), "⛰️", "#9B9B9BD3")
    ])


if __name__ == "__main__":
    main()