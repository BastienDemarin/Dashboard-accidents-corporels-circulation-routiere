import streamlit as st
import polars as pl
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

st.set_page_config(page_title="Vue d'ensemble", page_icon="📊", layout="wide")

# Configuration des couleurs et styles
COLORS = {
    "primary": "#FF4B4B",
    "secondary": "#0068C9",
    "success": "#29B09D",
    "warning": "#FFA500",
    "danger": "#FF4B4B",
    "info": "#7DEFA1"
}

# Constantes
CURRENT_YEAR = 2024
SEVERITY_CODES = {"killed": 2, "serious": 3, "light": 4}
GENDER_CODES = {"male": 1, "female": 2}
USER_CATEGORY = {"driver": 1, "passenger": 2, "pedestrian": 3}
NIGHT_CONDITIONS = [3, 4, 5]
RAIN_CONDITIONS = [2, 3]
WET_SURFACE = [2, 3, 4]
CURVE_TYPES = [2, 3, 4]
SLOPE_TYPES = [2, 3, 4]


@dataclass
class MetricConfig:
    """Configuration pour une métrique personnalisée."""
    label: str
    value: str
    icon: str
    color: str = COLORS["primary"]
    delta: Optional[str] = None
    delta_color: str = "normal"


def custom_metric(label: str, value: str, icon: str, color: str = COLORS["primary"]):
    """Crée une métrique stylisée personnalisée."""
    st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, {color}15 0%, {color}05 100%);
            border-left: 4px solid {color};
            border-radius: 10px;
            padding: 20px;
            margin: 10px 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        ">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 2em;">{icon}</span>
                <div style="flex: 1;">
                    <p style="margin: 0; color: #666; font-size: 0.85em; font-weight: 500;">
                        {label}
                    </p>
                    <p style="margin: 5px 0 0 0; color: #1f1f1f; font-size: 1.8em; font-weight: 700;">
                        {value}
                    </p>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)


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


# Fonctions d'analyse - Statistiques générales
def get_total_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre total d'accidents."""
    return df.height


def get_casualties_by_severity(df: pl.DataFrame, severity: int) -> int:
    """Retourne le nombre de victimes par gravité."""
    return df.filter(pl.col("grav") == severity).height


def get_all_casualties(df: pl.DataFrame) -> Dict[str, int]:
    """Retourne toutes les statistiques de victimes."""
    return {
        "killed": get_casualties_by_severity(df, SEVERITY_CODES["killed"]),
        "serious": get_casualties_by_severity(df, SEVERITY_CODES["serious"]),
        "light": get_casualties_by_severity(df, SEVERITY_CODES["light"])
    }


# Fonctions d'analyse - Démographie
def get_casualties_by_gender_and_severity(df: pl.DataFrame, gender: int, severity: int) -> int:
    """Retourne le nombre de victimes par genre et gravité."""
    return df.filter((pl.col("sexe") == gender) & (pl.col("grav") == severity)).height


def get_average_age(df: pl.DataFrame) -> float:
    """Calcule l'âge moyen des usagers."""
    return df.with_columns(
        (CURRENT_YEAR - pl.col("an_nais")).alias("age")
    ).select("age").to_series().mean()


def get_killed_by_category(df: pl.DataFrame, category: int) -> int:
    """Retourne le nombre de tués par catégorie d'usager."""
    return df.filter(
        (pl.col("catu") == category) & (pl.col("grav") == SEVERITY_CODES["killed"])
    ).height


# Fonctions d'analyse - Temporel
def get_most_dangerous_month(df: pl.DataFrame) -> str:
    """Retourne le mois le plus accidentogène."""
    month_names = {
        1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril", 5: "Mai", 6: "Juin",
        7: "Juillet", 8: "Août", 9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
    }
    month_num = df.group_by("mois").len().sort("len", descending=True).head(1).select("mois").item()
    return month_names.get(month_num, str(month_num))


def get_most_dangerous_day(df: pl.DataFrame) -> str:
    """Retourne le jour le plus accidentogène."""
    return (
        df.group_by(["jour", "mois"])
        .len()
        .sort("len", descending=True)
        .head(1)
        .with_columns(
            (pl.col("jour").cast(pl.String) + "/" + pl.col("mois").cast(pl.String)).alias("date")
        )
        .select("date")
        .item()
    )


def get_night_accidents_percentage(df: pl.DataFrame, total: int) -> float:
    """Retourne le pourcentage d'accidents de nuit."""
    night_accidents = df.filter(pl.col("lum").is_in(NIGHT_CONDITIONS)).height
    return (night_accidents / total) * 100


def get_weekend_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents le week-end."""
    return df.with_columns(pl.col("jour").cast(pl.Int32)).filter(
        pl.col("jour").is_in([6, 7])
    ).height


# Fonctions d'analyse - Conditions environnementales
def get_rain_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents par temps de pluie."""
    return df.filter(pl.col("atm").is_in(RAIN_CONDITIONS)).height


def get_normal_conditions_percentage(df: pl.DataFrame, total: int) -> float:
    """Retourne le pourcentage d'accidents en conditions normales."""
    normal = df.filter(pl.col("atm") == 1).height
    return (normal / total) * 100


def get_wet_surface_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents sur chaussée mouillée."""
    return df.filter(pl.col("surf").is_in(WET_SURFACE)).height


def get_fog_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents avec brouillard."""
    return df.filter(pl.col("atm") == 5).height


# Fonctions d'analyse - Infrastructure
def get_urban_accidents_percentage(df: pl.DataFrame, total: int) -> float:
    """Retourne le pourcentage d'accidents en agglomération."""
    urban = df.filter(pl.col("agg") == 2).height
    return (urban / total) * 100


def get_intersection_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents en intersection."""
    return df.filter(pl.col("int") != 1).height


def get_departmental_road_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents sur routes départementales."""
    return df.filter(pl.col("catr") == 3).height


def get_roundabout_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents sur giratoires."""
    return df.filter(pl.col("int") == 6).height


# Fonctions d'analyse - Facteurs dominants
def get_frontal_collisions(df: pl.DataFrame) -> int:
    """Retourne le nombre de collisions frontales."""
    return df.filter(pl.col("col") == 1).height


def get_no_collision_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents sans collision."""
    return df.filter(pl.col("col") == 7).height


def get_pedestrian_casualties(df: pl.DataFrame) -> int:
    """Retourne le nombre de piétons victimes."""
    return df.filter(
        (pl.col("catu") == USER_CATEGORY["pedestrian"]) & 
        (pl.col("grav").is_in(list(SEVERITY_CODES.values())))
    ).height


def get_multiple_collisions(df: pl.DataFrame) -> int:
    """Retourne le nombre de collisions multiples."""
    return df.filter(pl.col("col") == 5).height


# Fonctions d'analyse - Gravité
def get_mortality_rate(killed: int, total_users: int) -> float:
    """Calcule le taux de mortalité."""
    return (killed / total_users) * 100


def get_fatal_accidents(df_caract: pl.DataFrame, df_usagers: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents mortels."""
    return df_caract.join(
        df_usagers.filter(pl.col("grav") == SEVERITY_CODES["killed"])
        .select("Num_Acc").unique(),
        on="Num_Acc"
    ).height


def get_killed_outside_urban(df_caract: pl.DataFrame, df_usagers: pl.DataFrame) -> int:
    """Retourne le nombre de tués hors agglomération."""
    return df_caract.join(
        df_usagers.filter(pl.col("grav") == SEVERITY_CODES["killed"]),
        on="Num_Acc"
    ).filter(pl.col("agg") == 1).height


# Fonctions d'analyse - Circulation
def get_one_way_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents à sens unique."""
    return df.filter(pl.col("circ") == "1").height


def get_separated_lanes_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents sur chaussées séparées."""
    return df.filter(pl.col("circ") == "3").height


def get_curve_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents en courbe."""
    return df.filter(pl.col("plan").is_in(CURVE_TYPES)).height


def get_slope_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents en pente."""
    return df.filter(pl.col("prof").is_in(SLOPE_TYPES)).height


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
        ("Nombre total d'accidents", format_number(total_accidents), "🚗", COLORS["danger"]),
        ("Personnes tuées", format_number(casualties["killed"]), "💀", COLORS["danger"]),
        ("Blessés graves", format_number(casualties["serious"]), "🚑", COLORS["warning"]),
        ("Blessés légers", format_number(casualties["light"]), "🩹", COLORS["success"])
    ])
    
    # Analyse démographique
    women_killed = get_casualties_by_gender_and_severity(df_usagers, GENDER_CODES["female"], SEVERITY_CODES["killed"])
    men_killed = get_casualties_by_gender_and_severity(df_usagers, GENDER_CODES["male"], SEVERITY_CODES["killed"])
    avg_age = get_average_age(df_usagers)
    drivers_killed = get_killed_by_category(df_usagers, USER_CATEGORY["driver"])
    
    display_section("👥 Analyse Démographique", [
        ("Femmes tuées", format_number(women_killed), "👩", COLORS["info"]),
        ("Hommes tués", format_number(men_killed), "👨", COLORS["secondary"]),
        ("Âge moyen des usagers", f"{avg_age:.1f} ans", "📅", COLORS["primary"]),
        ("Conducteurs tués", format_number(drivers_killed), "🚘", COLORS["danger"])
    ])
    
    # Répartition temporelle
    most_dangerous_month = get_most_dangerous_month(df_caract)
    most_dangerous_day = get_most_dangerous_day(df_caract)
    night_pct = get_night_accidents_percentage(df_caract, total_accidents)
    weekend_accidents = get_weekend_accidents(df_caract)
    
    display_section("🕐 Répartition Temporelle", [
        ("Mois le plus accidentogène", most_dangerous_month, "📆", COLORS["warning"]),
        ("Jour le plus accidentogène", most_dangerous_day, "📅", COLORS["danger"]),
        ("Accidents de nuit", format_percentage(night_pct), "🌙", COLORS["secondary"]),
        ("Accidents le week-end", format_number(weekend_accidents), "🎉", COLORS["info"])
    ])
    
    # Conditions environnementales
    rain_accidents = get_rain_accidents(df_caract)
    normal_pct = get_normal_conditions_percentage(df_caract, total_accidents)
    wet_surface = get_wet_surface_accidents(df_lieux)
    fog_accidents = get_fog_accidents(df_caract)
    
    display_section("🌦️ Conditions Environnementales", [
        ("Accidents par temps de pluie", format_number(rain_accidents), "🌧️", COLORS["secondary"]),
        ("Conditions normales", format_percentage(normal_pct), "☀️", COLORS["success"]),
        ("Chaussée mouillée/glissante", format_number(wet_surface), "💧", COLORS["info"]),
        ("Accidents avec brouillard", format_number(fog_accidents), "🌫️", COLORS["warning"])
    ])
    
    # Infrastructure & Circulation
    urban_pct = get_urban_accidents_percentage(df_caract, total_accidents)
    intersection_accidents = get_intersection_accidents(df_caract)
    dept_road = get_departmental_road_accidents(df_lieux)
    roundabout = get_roundabout_accidents(df_caract)
    
    display_section("🛣️ Infrastructure & Circulation", [
        ("En agglomération", format_percentage(urban_pct), "🏙️", COLORS["primary"]),
        ("Accidents en intersection", format_number(intersection_accidents), "🚦", COLORS["warning"]),
        ("Sur routes départementales", format_number(dept_road), "🛣️", COLORS["secondary"]),
        ("Accidents sur giratoire", format_number(roundabout), "🔄", COLORS["info"])
    ])
    
    # Facteurs dominants
    frontal = get_frontal_collisions(df_caract)
    no_collision = get_no_collision_accidents(df_caract)
    pedestrian = get_pedestrian_casualties(df_usagers)
    multiple = get_multiple_collisions(df_caract)
    
    display_section("⚠️ Facteurs Dominants", [
        ("Collisions frontales", format_number(frontal), "💥", COLORS["danger"]),
        ("Sans collision", format_number(no_collision), "🚗", COLORS["success"]),
        ("Piétons victimes", format_number(pedestrian), "🚶", COLORS["warning"]),
        ("Collisions multiples (3+ véh.)", format_number(multiple), "🚙", COLORS["danger"])
    ])
    
    # Analyse de gravité
    mortality_rate = get_mortality_rate(casualties["killed"], df_usagers.height)
    fatal_accidents = get_fatal_accidents(df_caract, df_usagers)
    killed_outside = get_killed_outside_urban(df_caract, df_usagers)
    passengers_killed = get_killed_by_category(df_usagers, USER_CATEGORY["passenger"])
    
    display_section("🔴 Analyse de Gravité", [
        ("Taux de mortalité", format_percentage(mortality_rate, 2), "📉", COLORS["danger"]),
        ("Accidents mortels", format_number(fatal_accidents), "☠️", COLORS["danger"]),
        ("Tués hors agglomération", format_number(killed_outside), "🛣️", COLORS["warning"]),
        ("Passagers tués", format_number(passengers_killed), "🧑‍🤝‍🧑", COLORS["danger"])
    ])
    
    # Circulation et Conditions
    one_way = get_one_way_accidents(df_lieux)
    separated = get_separated_lanes_accidents(df_lieux)
    curves = get_curve_accidents(df_lieux)
    slopes = get_slope_accidents(df_lieux)
    
    display_section("🚦 Circulation et Conditions", [
        ("Accidents à sens unique", format_number(one_way), "➡️", COLORS["info"]),
        ("Chaussées séparées", format_number(separated), "↔️", COLORS["secondary"]),
        ("Accidents en courbe/virage", format_number(curves), "🔃", COLORS["warning"]),
        ("Accidents en pente/dénivelé", format_number(slopes), "⛰️", COLORS["primary"])
    ])


if __name__ == "__main__":
    main()