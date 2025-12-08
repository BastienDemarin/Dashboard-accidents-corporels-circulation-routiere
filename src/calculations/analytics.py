"""Module d'analyse des données d'accidents."""
import polars as pl
from typing import Dict, List, Optional, Any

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

MONTH_NAMES = {
    1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril", 5: "Mai", 6: "Juin",
    7: "Juillet", 8: "Août", 9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
}


# ============================================================================
# FONCTIONS GÉNÉRIQUES DE BASE
# ============================================================================

def count_rows(df: pl.DataFrame) -> int:
    """Compte le nombre de lignes dans un DataFrame."""
    return df.height


def filter_and_count(df: pl.DataFrame, condition: pl.Expr) -> int:
    """Filtre un DataFrame selon une condition et retourne le nombre de lignes."""
    return df.filter(condition).height


def filter_by_value(df: pl.DataFrame, col: str, value: Any) -> int:
    """Compte les lignes où une colonne a une valeur spécifique."""
    return filter_and_count(df, pl.col(col) == value)


def filter_by_values(df: pl.DataFrame, col: str, values: List[Any]) -> int:
    """Compte les lignes où une colonne a une des valeurs spécifiées."""
    return filter_and_count(df, pl.col(col).is_in(values))


def filter_by_multiple_conditions(df: pl.DataFrame, conditions: Dict[str, Any]) -> int:
    """Filtre selon plusieurs conditions (col: valeur) et compte."""
    condition = pl.lit(True)
    for col, value in conditions.items():
        condition = condition & (pl.col(col) == value)
    return filter_and_count(df, condition)


def calculate_percentage(part: int, total: int) -> float:
    """Calcule un pourcentage."""
    return (part / total) * 100 if total > 0 else 0.0


def get_most_frequent_value(df: pl.DataFrame, col: str) -> Any:
    """Retourne la valeur la plus fréquente d'une colonne."""
    return (
        df.group_by(col)
        .len()
        .sort("len", descending=True)
        .head(1)
        .select(col)
        .item()
    )


# ============================================================================
# STATISTIQUES GÉNÉRALES
# ============================================================================

def get_total_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre total d'accidents."""
    return count_rows(df)


def get_casualties_by_severity(df: pl.DataFrame, severity: int) -> int:
    """Retourne le nombre de victimes par gravité."""
    return filter_by_value(df, "grav", severity)


def get_all_casualties(df: pl.DataFrame) -> Dict[str, int]:
    """Retourne toutes les statistiques de victimes."""
    return {
        "killed": get_casualties_by_severity(df, SEVERITY_CODES["killed"]),
        "serious": get_casualties_by_severity(df, SEVERITY_CODES["serious"]),
        "light": get_casualties_by_severity(df, SEVERITY_CODES["light"])
    }


# ============================================================================
# ANALYSE DÉMOGRAPHIQUE
# ============================================================================

def get_casualties_by_gender_and_severity(df: pl.DataFrame, gender: int, severity: int) -> int:
    """Retourne le nombre de victimes par genre et gravité."""
    return filter_by_multiple_conditions(df, {"sexe": gender, "grav": severity})


def get_average_age(df: pl.DataFrame) -> float:
    """Calcule l'âge moyen des usagers."""
    return df.with_columns(
        (CURRENT_YEAR - pl.col("an_nais")).alias("age")
    ).select("age").to_series().mean()


def get_killed_by_category(df: pl.DataFrame, category: int) -> int:
    """Retourne le nombre de tués par catégorie d'usager."""
    return filter_by_multiple_conditions(
        df, 
        {"catu": category, "grav": SEVERITY_CODES["killed"]}
    )


# ============================================================================
# ANALYSE TEMPORELLE
# ============================================================================

def get_most_dangerous_month(df: pl.DataFrame) -> str:
    """Retourne le mois le plus accidentogène."""
    month_num = get_most_frequent_value(df, "mois")
    return MONTH_NAMES.get(month_num, str(month_num))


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
    night_accidents = filter_by_values(df, "lum", NIGHT_CONDITIONS)
    return calculate_percentage(night_accidents, total)


def get_weekend_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents le week-end."""
    return filter_and_count(
        df.with_columns(pl.col("jour").cast(pl.Int32)),
        pl.col("jour").is_in([6, 7])
    )


# ============================================================================
# CONDITIONS ENVIRONNEMENTALES
# ============================================================================

def get_rain_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents par temps de pluie."""
    return filter_by_values(df, "atm", RAIN_CONDITIONS)


def get_normal_conditions_percentage(df: pl.DataFrame, total: int) -> float:
    """Retourne le pourcentage d'accidents en conditions normales."""
    normal = filter_by_value(df, "atm", 1)
    return calculate_percentage(normal, total)


def get_wet_surface_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents sur chaussée mouillée."""
    return filter_by_values(df, "surf", WET_SURFACE)


def get_fog_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents avec brouillard."""
    return filter_by_value(df, "atm", 5)


# ============================================================================
# INFRASTRUCTURE
# ============================================================================

def get_urban_accidents_percentage(df: pl.DataFrame, total: int) -> float:
    """Retourne le pourcentage d'accidents en agglomération."""
    urban = filter_by_value(df, "agg", 2)
    return calculate_percentage(urban, total)


def get_intersection_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents en intersection."""
    return filter_and_count(df, pl.col("int") != 1)


def get_departmental_road_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents sur routes départementales."""
    return filter_by_value(df, "catr", 3)


def get_roundabout_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents sur giratoires."""
    return filter_by_value(df, "int", 6)


# ============================================================================
# FACTEURS DOMINANTS
# ============================================================================

def get_collision_by_type(df: pl.DataFrame, collision_type: int) -> int:
    """Retourne le nombre de collisions d'un type donné."""
    return filter_by_value(df, "col", collision_type)


def get_frontal_collisions(df: pl.DataFrame) -> int:
    """Retourne le nombre de collisions frontales."""
    return get_collision_by_type(df, 1)


def get_no_collision_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents sans collision."""
    return get_collision_by_type(df, 7)


def get_multiple_collisions(df: pl.DataFrame) -> int:
    """Retourne le nombre de collisions multiples."""
    return get_collision_by_type(df, 5)


def get_pedestrian_casualties(df: pl.DataFrame) -> int:
    """Retourne le nombre de piétons victimes."""
    return filter_and_count(
        df,
        (pl.col("catu") == USER_CATEGORY["pedestrian"]) & 
        (pl.col("grav").is_in(list(SEVERITY_CODES.values())))
    )


# ============================================================================
# ANALYSE DE GRAVITÉ
# ============================================================================

def get_mortality_rate(killed: int, total_users: int) -> float:
    """Calcule le taux de mortalité."""
    return calculate_percentage(killed, total_users)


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


# ============================================================================
# CIRCULATION ET CONDITIONS
# ============================================================================

def get_accidents_by_circulation_type(df: pl.DataFrame, circ_type: str) -> int:
    """Retourne le nombre d'accidents selon le type de circulation."""
    return filter_by_value(df, "circ", circ_type)


def get_one_way_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents à sens unique."""
    return get_accidents_by_circulation_type(df, "1")


def get_separated_lanes_accidents(df: pl.DataFrame) -> int:
    """Retourne le nombre d'accidents sur chaussées séparées."""
    return get_accidents_by_circulation_type(df, "3")


def get_accidents_per_col_values(df: pl.DataFrame, col: str, values: List[Any]) -> int:
    """Retourne le nombre d'accidents pour des valeurs de colonne données."""
    return filter_by_values(df, col, values)