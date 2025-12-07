import streamlit as st
import polars as pl
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

st.set_page_config(page_title="Exploration", page_icon="🔍", layout="wide")

# Constantes de mapping
DEPARTMENTS = {
    "01": "Ain", "02": "Aisne", "03": "Allier", "04": "Alpes-de-Haute-Provence",
    "05": "Hautes-Alpes", "06": "Alpes-Maritimes", "07": "Ardèche", "08": "Ardennes",
    "09": "Ariège", "10": "Aube", "11": "Aude", "12": "Aveyron",
    "13": "Bouches-du-Rhône", "14": "Calvados", "15": "Cantal", "16": "Charente",
    "17": "Charente-Maritime", "18": "Cher", "19": "Corrèze", "21": "Côte-d'Or",
    "22": "Côtes-d'Armor", "23": "Creuse", "24": "Dordogne", "25": "Doubs",
    "26": "Drôme", "27": "Eure", "28": "Eure-et-Loir", "29": "Finistère",
    "2A": "Corse-du-Sud", "2B": "Haute-Corse", "30": "Gard", "31": "Haute-Garonne",
    "32": "Gers", "33": "Gironde", "34": "Hérault", "35": "Ille-et-Vilaine",
    "36": "Indre", "37": "Indre-et-Loire", "38": "Isère", "39": "Jura",
    "40": "Landes", "41": "Loir-et-Cher", "42": "Loire", "43": "Haute-Loire",
    "44": "Loire-Atlantique", "45": "Loiret", "46": "Lot", "47": "Lot-et-Garonne",
    "48": "Lozère", "49": "Maine-et-Loire", "50": "Manche", "51": "Marne",
    "52": "Haute-Marne", "53": "Mayenne", "54": "Meurthe-et-Moselle", "55": "Meuse",
    "56": "Morbihan", "57": "Moselle", "58": "Nièvre", "59": "Nord",
    "60": "Oise", "61": "Orne", "62": "Pas-de-Calais", "63": "Puy-de-Dôme",
    "64": "Pyrénées-Atlantiques", "65": "Hautes-Pyrénées", "66": "Pyrénées-Orientales",
    "67": "Bas-Rhin", "68": "Haut-Rhin", "69": "Rhône", "70": "Haute-Saône",
    "71": "Saône-et-Loire", "72": "Sarthe", "73": "Savoie", "74": "Haute-Savoie",
    "75": "Paris", "76": "Seine-Maritime", "77": "Seine-et-Marne", "78": "Yvelines",
    "79": "Deux-Sèvres", "80": "Somme", "81": "Tarn", "82": "Tarn-et-Garonne",
    "83": "Var", "84": "Vaucluse", "85": "Vendée", "86": "Vienne",
    "87": "Haute-Vienne", "88": "Vosges", "89": "Yonne", "90": "Territoire de Belfort",
    "91": "Essonne", "92": "Hauts-de-Seine", "93": "Seine-Saint-Denis",
    "94": "Val-de-Marne", "95": "Val-d'Oise", "971": "Guadeloupe",
    "972": "Martinique", "973": "Guyane", "974": "La Réunion",
    "975": "Saint-Pierre-et-Miquelon", "976": "Mayotte", "977": "Saint-Barthélemy",
    "978": "Saint-Martin", "986": "Wallis-et-Futuna", "987": "Polynésie française",
    "988": "Nouvelle-Calédonie", "989": "Île de Clipperton"
}

MONTHS = {
    1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril", 5: "Mai", 6: "Juin",
    7: "Juillet", 8: "Août", 9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
}

WEATHER = {
    -1: "Non renseigné", 1: "Normale", 2: "Pluie légère", 3: "Pluie forte",
    4: "Neige - grêle", 5: "Brouillard - fumée", 6: "Vent fort - tempête",
    7: "Temps éblouissant", 8: "Temps couvert", 9: "Autre"
}

LIGHT_CONDITIONS = {
    1: "Plein jour", 2: "Crépuscule ou aube", 3: "Nuit sans éclairage public",
    4: "Nuit avec éclairage public non allumé", 5: "Nuit avec éclairage public allumé"
}

LOCATION_TYPE = {
    1: "Hors agglomération", 2: "En agglomération"
}

INTERSECTION_TYPE = {
    1: "Hors intersection", 2: "Intersection en X", 3: "Intersection en T",
    4: "Intersection en Y", 5: "Intersection à plus de 4 branches",
    6: "Giratoire", 7: "Place", 8: "Passage à niveau", 9: "Autre intersection"
}

ROAD_CATEGORY = {
    1: "Autoroute", 2: "Route nationale", 3: "Route départementale",
    4: "Voie communale", 5: "Hors réseau public",
    6: "Parc de stationnement", 7: "Route de métropole urbaine", 9: "Autre"
}

SEVERITY = {
    1: "Indemne", 2: "Tué", 3: "Blessé hospitalisé", 4: "Blessé léger"
}

COLLISION_TYPE = {
    -1: "Non renseigné", 1: "Deux véhicules - frontale",
    2: "Deux véhicules - par l'arrière", 3: "Deux véhicules - par le côté",
    4: "Trois véhicules et plus - en chaîne",
    5: "Trois véhicules et plus - collisions multiples",
    6: "Autre collision", 7: "Sans collision"
}

# Configuration des couleurs
COLORS = {
    "primary": "#FF4B4B",
    "secondary": "#0068C9",
    "success": "#29B09D",
    "warning": "#FFA500"
}


@dataclass
class FilterConfig:
    """Configuration pour un filtre."""
    label: str
    column: str
    mapping: Dict
    default: Optional[List] = None


@st.cache_data
def load_data() -> Tuple[pl.DataFrame, pl.DataFrame, pl.DataFrame]:
    """Charge toutes les données nécessaires."""
    df_caract = pl.read_csv("data/caract-2024.csv", separator=";").drop_nulls()
    df_usagers = pl.read_csv("data/usagers-2024.csv", separator=";").drop_nulls()
    df_lieux = pl.read_csv("data/lieux-2024.csv", separator=";").drop_nulls()
    return df_caract, df_usagers, df_lieux


def get_reverse_mapping(mapping: Dict) -> Dict:
    """Inverse un dictionnaire de mapping."""
    return {v: k for k, v in mapping.items()}


def get_available_options(df: pl.DataFrame, column: str, mapping: Dict) -> Tuple[List, List]:
    """Retourne les options disponibles pour un filtre."""
    indices = df.select(column).unique().sort(column).to_series().to_list()
    options = [mapping.get(idx, f"Code {idx}") for idx in indices]
    return indices, options


def apply_multiselect_filter(df: pl.DataFrame, column: str, selected: List, 
                             mapping: Dict) -> pl.DataFrame:
    """Applique un filtre multiselect sur un DataFrame."""
    if not selected:
        return df
    reverse_mapping = get_reverse_mapping(mapping)
    indices = [reverse_mapping[option] for option in selected if option in reverse_mapping]
    return df.filter(pl.col(column).is_in(indices))


def custom_metric_card(label: str, value: str, icon: str, color: str):
    """Crée une carte de métrique stylisée."""
    st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, {color}15 0%, {color}05 100%);
            border-left: 5px solid {color};
            border-radius: 12px;
            padding: 20px;
            margin: 10px 0;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            transition: transform 0.2s;
        ">
            <div style="display: flex; align-items: center; gap: 15px;">
                <span style="font-size: 2.5em;">{icon}</span>
                <div style="flex: 1;">
                    <p style="margin: 0; color: #666; font-size: 0.9em; font-weight: 600; 
                              text-transform: uppercase; letter-spacing: 0.5px;">
                        {label}
                    </p>
                    <p style="margin: 5px 0 0 0; color: #1f1f1f; font-size: 2em; 
                              font-weight: 800; line-height: 1;">
                        {value}
                    </p>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)


def safe_item(expr, default=0):
    """Retourne la valeur d'une expression ou une valeur par défaut."""
    try:
        return expr.item()
    except Exception:
        return default


def format_number(value: int) -> str:
    """Formate un nombre avec séparateur de milliers."""
    return f"{value:,}".replace(",", " ")


def create_filter_section(df: pl.DataFrame, config: FilterConfig) -> Optional[List]:
    """Crée une section de filtre et retourne les valeurs sélectionnées."""
    indices, options = get_available_options(df, config.column, config.mapping)
    if not options:
        return None
    
    selected = st.multiselect(
        label=config.label,
        options=options,
        default=config.default,
        key=f"filter_{config.column}"
    )
    return selected if selected else None


def calculate_key_metrics(df_caract: pl.DataFrame, df_usagers: pl.DataFrame) -> Dict:
    """Calcule les métriques clés."""
    joined = df_usagers.join(df_caract, how="inner", on="Num_Acc")
    result = joined.group_by("grav").len().sort("grav").rename({"len": "accidents"})
    
    return {
        "total_accidents": df_caract.height,
        "killed": safe_item(result.filter(pl.col("grav") == 2).select("accidents")),
        "serious": safe_item(result.filter(pl.col("grav") == 3).select("accidents")),
        "light": safe_item(result.filter(pl.col("grav") == 4).select("accidents"))
    }


def create_full_dataframe(df_caract: pl.DataFrame, df_lieux: pl.DataFrame, 
                         df_usagers: pl.DataFrame) -> pl.DataFrame:
    """Crée le DataFrame complet en joignant toutes les tables."""
    return (
        df_usagers
        .join(df_caract, on="Num_Acc", how="inner")
        .join(df_lieux, on="Num_Acc", how="left")
    )


def display_filters(df_caract: pl.DataFrame, df_lieux: pl.DataFrame) -> Tuple[pl.DataFrame, pl.DataFrame]:
    """Affiche les filtres et retourne les DataFrames filtrés."""
    st.title("🔍 Options d'Exploration")
    
    # Organisation en colonnes
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("📍 Filtres Géographiques")
        
        # Filtre département
        dept_selected = create_filter_section(
            df_caract,
            FilterConfig("Départements", "dep", DEPARTMENTS)
        )
        if dept_selected:
            df_caract = apply_multiselect_filter(df_caract, "dep", dept_selected, DEPARTMENTS)
        
        # Filtre agglomération
        loc_selected = create_filter_section(
            df_caract,
            FilterConfig("Type de localisation", "agg", LOCATION_TYPE)
        )
        if loc_selected:
            df_caract = apply_multiselect_filter(df_caract, "agg", loc_selected, LOCATION_TYPE)
        
        # Filtre type de route
        road_selected = create_filter_section(
            df_lieux,
            FilterConfig("Catégorie de route", "catr", ROAD_CATEGORY)
        )
        if road_selected:
            df_lieux = apply_multiselect_filter(df_lieux, "catr", road_selected, ROAD_CATEGORY)
    
    with col2:
        st.subheader("🕐 Filtres Temporels")
        
        # Filtre mois
        month_selected = create_filter_section(
            df_caract,
            FilterConfig("Mois", "mois", MONTHS)
        )
        if month_selected:
            df_caract = apply_multiselect_filter(df_caract, "mois", month_selected, MONTHS)
        
        # Filtre luminosité
        light_selected = create_filter_section(
            df_caract,
            FilterConfig("Conditions de luminosité", "lum", LIGHT_CONDITIONS)
        )
        if light_selected:
            df_caract = apply_multiselect_filter(df_caract, "lum", light_selected, LIGHT_CONDITIONS)
    
    with col3:
        st.subheader("🌦️ Filtres Environnementaux")
        
        # Filtre météo
        weather_selected = create_filter_section(
            df_caract,
            FilterConfig("Conditions météorologiques", "atm", WEATHER)
        )
        if weather_selected:
            df_caract = apply_multiselect_filter(df_caract, "atm", weather_selected, WEATHER)
        
        # Filtre type d'intersection
        inter_selected = create_filter_section(
            df_caract,
            FilterConfig("Type d'intersection", "int", INTERSECTION_TYPE)
        )
        if inter_selected:
            df_caract = apply_multiselect_filter(df_caract, "int", inter_selected, INTERSECTION_TYPE)
        
        # Filtre type de collision
        collision_selected = create_filter_section(
            df_caract,
            FilterConfig("Type de collision", "col", COLLISION_TYPE)
        )
        if collision_selected:
            df_caract = apply_multiselect_filter(df_caract, "col", collision_selected, COLLISION_TYPE)
    
    return df_caract, df_lieux


def main():
    """Fonction principale de l'application."""
    # Chargement des données
    df_caract, df_usagers, df_lieux = load_data()
    
    # Application des filtres
    df_caract_filtered, df_lieux_filtered = display_filters(df_caract, df_lieux)
    
    # Filtrer les usagers en fonction des accidents filtrés
    accident_ids = df_caract_filtered.select("Num_Acc").unique()
    df_usagers_filtered = df_usagers.join(accident_ids, on="Num_Acc", how="inner")
    
    # Séparateur visuel
    st.markdown("---")
    
    # Calcul et affichage des métriques
    st.title("📊 Indicateurs Clés")
    metrics = calculate_key_metrics(df_caract_filtered, df_usagers_filtered)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        custom_metric_card(
            "Nombre d'accidents",
            format_number(metrics["total_accidents"]),
            "🚗",
            COLORS["primary"]
        )
    
    with col2:
        custom_metric_card(
            "Personnes tuées",
            format_number(metrics["killed"]),
            "💀",
            COLORS["primary"]
        )
    
    with col3:
        custom_metric_card(
            "Blessés graves",
            format_number(metrics["serious"]),
            "🚑",
            COLORS["warning"]
        )
    
    with col4:
        custom_metric_card(
            "Blessés légers",
            format_number(metrics["light"]),
            "🩹",
            COLORS["success"]
        )
    
    # Séparateur
    st.markdown("---")
    
    # Tableau des données
    st.title("📋 Tableau des Données Détaillées")
    
    # Info sur le nombre de lignes
    st.info(f"📌 **{len(df_usagers_filtered):,} enregistrements** affichés (après application des filtres)")
    
    # Création du DataFrame complet
    full_df = create_full_dataframe(df_caract_filtered, df_lieux_filtered, df_usagers_filtered)
    
    # Options d'affichage
    col1, col2 = st.columns([3, 1])
    with col1:
        search = st.text_input("🔍 Rechercher dans les données", placeholder="Tapez pour filtrer...")
    with col2:
        rows_to_show = st.selectbox("Lignes à afficher", [10, 25, 50, 100, 500], index=2)
    
    # Affichage du tableau avec recherche
    if search:
        # Filtrage basique sur toutes les colonnes string
        mask = None
        for col in full_df.columns:
            if full_df[col].dtype == pl.Utf8:
                col_mask = full_df[col].str.contains(f"(?i){search}")
                mask = col_mask if mask is None else (mask | col_mask)
        if mask is not None:
            full_df = full_df.filter(mask)
    
    # Affichage
    st.dataframe(
        full_df.head(rows_to_show),
        use_container_width=True,
        height=600
    )
    
    # Bouton de téléchargement
    csv = full_df.write_csv()
    st.download_button(
        label="⬇️ Télécharger les données filtrées (CSV)",
        data=csv,
        file_name="accidents_filtres.csv",
        mime="text/csv",
        use_container_width=True
    )


if __name__ == "__main__":
    main()