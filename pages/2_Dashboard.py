import streamlit as st
import polars as pl
import datetime as dt
import plotly.express as px
import altair as alt
import json
from typing import Dict, Tuple, Optional
from pathlib import Path

st.set_page_config(page_title="Carte des Accidents", page_icon="🗺️", layout="wide")

# Constantes
CURRENT_YEAR = 2024
DATE_RANGE = (dt.date(2024, 1, 1), dt.date(2024, 12, 31))
FRANCE_CENTER = {"lat": 46.232193, "lon": 2.209667}
GEOJSON_PATH = Path("data/géographie/france_departement.geojson")

SEXE_MAP = {1: "Masculin", 2: "Féminin"}
TRAJET_MAP = {
    1: "Domicile – travail",
    2: "Domicile – école",
    3: "Courses – achats",
    4: "Utilisation professionnelle",
    5: "Promenade – loisirs"
}

MOIS_MAP = {
    1: "Jan", 2: "Fév", 3: "Mar", 4: "Avr", 5: "Mai", 6: "Juin",
    7: "Juil", 8: "Août", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Déc"
}

COLORS = {
    "choropleth": "reds",
    "gender_palette": ["#4A90E2", "#E91E63", "#9E9E9E"],
    "age_bar": "#FF6B6B",
    "trajet_bar": "#4ECDC4",
    "monthly_line": "#FF1744"
}


@st.cache_data
def load_geojson(path: Path) -> dict:
    """Charge le fichier GeoJSON."""
    with open(path) as f:
        return json.load(f)


@st.cache_data
def load_and_preprocess_caract() -> pl.DataFrame:
    """Charge et prétraite les données de caractéristiques."""
    return (
        pl.read_csv("data/caract-2024.csv", separator=";")
        .drop_nulls()
        .rename({"dep": "code", "lat": "latitude", "long": "longitude"})
        .pipe(convert_coordinates_to_float)
        .pipe(add_datetime_column)
    )


@st.cache_data
def load_and_preprocess_usagers() -> pl.DataFrame:
    """Charge et prétraite les données des usagers."""
    return (
        pl.read_csv("data/usagers-2024.csv", separator=";")
        .drop_nulls()
        .pipe(add_gender_column)
        .pipe(add_age_column)
        .pipe(add_trajet_column)
    )


def convert_coordinates_to_float(df: pl.DataFrame) -> pl.DataFrame:
    """Convertit les coordonnées latitude/longitude en float."""
    return df.with_columns([
        pl.col("latitude")
            .str.strip_chars()
            .str.replace(",", ".")
            .cast(pl.Float64, strict=False),
        pl.col("longitude")
            .str.strip_chars()
            .str.replace(",", ".")
            .cast(pl.Float64, strict=False)
    ])


def add_datetime_column(df: pl.DataFrame) -> pl.DataFrame:
    """Ajoute une colonne datetime à partir des colonnes de date et heure."""
    return df.with_columns(
        pl.concat_str([
            pl.col("an").cast(pl.Utf8), pl.lit("-"),
            pl.col("mois").cast(pl.Utf8), pl.lit("-"),
            pl.col("jour").cast(pl.Utf8), pl.lit(" "),
            pl.col("hrmn").cast(pl.Utf8)
        ])
        .str.strptime(pl.Datetime, "%Y-%m-%d %H:%M")
        .alias("date")
    )


def map_column_with_join(df: pl.DataFrame, col: str, mapping: Dict, 
                         new_col: str, default: str = "Inconnu") -> pl.DataFrame:
    """Mappe une colonne en utilisant une jointure."""
    map_df = pl.DataFrame({col: list(mapping.keys()), new_col: list(mapping.values())})
    return (
        df.join(map_df, on=col, how="left")
        .with_columns(pl.col(new_col).fill_null(default))
    )


def add_gender_column(df: pl.DataFrame) -> pl.DataFrame:
    """Ajoute une colonne genre."""
    return map_column_with_join(df, "sexe", SEXE_MAP, "Genre")


def add_age_column(df: pl.DataFrame) -> pl.DataFrame:
    """Ajoute une colonne âge."""
    return df.with_columns((CURRENT_YEAR - pl.col("an_nais")).alias("Age"))


def add_trajet_column(df: pl.DataFrame) -> pl.DataFrame:
    """Ajoute une colonne trajet lisible."""
    return map_column_with_join(df, "trajet", TRAJET_MAP, "trajet_txt")


def filter_by_date_range(df: pl.DataFrame, start: dt.date, end: dt.date) -> pl.DataFrame:
    """Filtre le DataFrame par plage de dates."""
    return df.filter(
        (pl.col("date") >= start) & (pl.col("date") <= end)
    )


def aggregate_accidents_by_department(df: pl.DataFrame) -> pl.DataFrame:
    """Agrège les accidents par département."""
    return (
        df.select(["code", "latitude", "longitude"])
        .group_by("code")
        .len()
        .sort("len",descending=True)
        .rename({"len": "accidents"})

    )


def aggregate_by_column(df: pl.DataFrame, col: str, sort_by: str = None) -> pl.DataFrame:
    """Agrège les données par colonne et renomme len en accidents."""
    result = df.group_by(col).len().rename({"len": "accidents"})
    if sort_by:
        result = result.sort(sort_by)
    return result


def create_choropleth_map(data: pl.DataFrame, geojson: dict) -> px.choropleth:
    """Crée une carte choroplèthe des accidents par département."""
    # Convertir en pandas pour Plotly
    df_pandas = data.to_pandas()
    
    fig = px.choropleth_map(df_pandas, 
                        geojson=geojson, 
                        locations='code', 
                        featureidkey="properties.code",
                        color='accidents',
                        color_continuous_scale="Reds",
                        range_color=(df_pandas["accidents"].min(), df_pandas["accidents"].max()),
                        map_style="carto-positron",
                        zoom=4, 
                        center = {"lat": 46.232193, "lon": 2.209667},
                        opacity=0.5,
                        labels={'accidents':'accidents'},
)

    fig.update_layout(margin={"r":0,"t":0,"l":0,"b":0})
    return fig


def create_gender_pie_chart(data: pl.DataFrame) -> alt.Chart:
    """Crée un graphique en camembert pour la répartition par genre."""
    return alt.Chart(data.to_pandas()).mark_arc(innerRadius=50).encode(
        theta=alt.Theta("accidents:Q", title="Nombre"),
        color=alt.Color("Genre:N", 
                       scale=alt.Scale(range=COLORS["gender_palette"]),
                       legend=alt.Legend(title="Genre")),
        tooltip=["Genre", alt.Tooltip("accidents:Q", title="Nombre")]
    ).properties(
        title="Répartition par genre",
        height=300
    )


def create_age_bar_chart(data: pl.DataFrame) -> alt.Chart:
    """Crée un graphique en barres pour la répartition par âge."""
    return alt.Chart(data.to_pandas()).mark_bar(color=COLORS["age_bar"]).encode(
        x=alt.X("Age:Q", title="Âge", scale=alt.Scale(domain=[0, 100])),
        y=alt.Y("accidents:Q", title="Nombre d'accidents"),
        tooltip=["Age", alt.Tooltip("accidents:Q", title="Nombre")]
    ).properties(
        title="Répartition par âge",
        height=300
    )


def create_trajet_bar_chart(data: pl.DataFrame) -> alt.Chart:
    """Crée un graphique en barres pour les types de trajet."""
    return alt.Chart(data.to_pandas()).mark_bar(color=COLORS["trajet_bar"]).encode(
        y=alt.Y("trajet_txt:N", title="Type de trajet", sort="-x"),
        x=alt.X("accidents:Q", title="Nombre d'accidents"),
        tooltip=["trajet_txt", alt.Tooltip("accidents:Q", title="Nombre")]
    ).properties(
        title="Types de trajet",
        height=300
    )


def create_monthly_line_chart(data: pl.DataFrame) -> alt.Chart:
    """Crée un graphique en ligne pour l'évolution mensuelle."""
    # Ajouter les noms de mois
    data = map_column_with_join(data, "mois", MOIS_MAP, "mois_nom")
    
    return alt.Chart(data.to_pandas()).mark_line(
        point=True,
        color=COLORS["monthly_line"],
        strokeWidth=3
    ).encode(
        x=alt.X("mois:O", title="Mois", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("accidents:Q", title="Nombre d'accidents"),
        tooltip=["mois_nom", alt.Tooltip("accidents:Q", title="Nombre")]
    ).properties(
        title="Évolution mensuelle des accidents",
        height=400
    )


def create_sidebar_filters(min_date: dt.date, max_date: dt.date) -> Tuple[dt.date, dt.date]:
    """Crée les filtres dans la sidebar."""
    with st.sidebar:
        st.header("📅 Filtres")
        date_range = st.date_input(
            "Période d'analyse",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            format="DD/MM/YYYY"
        )
        
        # Validation de la plage de dates
        if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
            start, end = date_range
            if start and end and start <= end:
                return start, end
        
        # Retour par défaut si invalide
        return min_date, max_date


def main():
    """Fonction principale de l'application."""
    st.header("🗺️ Carte des accidents de la route en 2024", divider="red")
    
    # Chargement des données
    df_caract = load_and_preprocess_caract()
    df_usagers = load_and_preprocess_usagers()
    geojson = load_geojson(GEOJSON_PATH)
    
    # Filtres sidebar
    start_date, end_date = create_sidebar_filters(*DATE_RANGE)
    df_caract_filtered = filter_by_date_range(df_caract, start_date, end_date)
    
    # Affichage des métriques clés
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("📊 Total accidents", f"{len(df_caract_filtered):,}")
    with col2:
        st.metric("📅 Période", f"{start_date.strftime('%d/%m')} - {end_date.strftime('%d/%m')}")
    with col3:
        avg_per_day = len(df_caract_filtered) / max((end_date - start_date).days, 1)
        st.metric("📈 Moyenne/jour", f"{avg_per_day:.1f}")
    
    # Carte choroplèthe
    st.subheader("Répartition géographique des accidents")
    dept_data = aggregate_accidents_by_department(df_caract_filtered)
    fig_map = create_choropleth_map(dept_data, geojson)
    st.plotly_chart(fig_map)
    
    # Analyses statistiques
    st.subheader("Analyses statistiques")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        gender_data = aggregate_by_column(df_usagers, "Genre", sort_by="Genre")
        st.altair_chart(create_gender_pie_chart(gender_data), use_container_width=True)
    
    with col2:
        age_data = aggregate_by_column(df_usagers, "Age", sort_by="Age")
        st.altair_chart(create_age_bar_chart(age_data), use_container_width=True)
    
    with col3:
        trajet_data = aggregate_by_column(df_usagers, "trajet_txt")
        st.altair_chart(create_trajet_bar_chart(trajet_data), use_container_width=True)
    
    # Évolution mensuelle
    st.subheader("Évolution temporelle")
    monthly_data = aggregate_by_column(df_caract_filtered, "mois", sort_by="mois")
    st.altair_chart(create_monthly_line_chart(monthly_data), use_container_width=True)


if __name__ == "__main__":
    main()