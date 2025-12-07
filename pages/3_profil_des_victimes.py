import streamlit as st
import polars as pl
import altair as alt
from typing import Dict, Tuple
from src.constants.mappings import GRAV_MAP, SEXE_MAP, CATU_MAP, TRAJET_MAP
from src.plots.figures import create_pie_chart, create_horizontal_bar_chart, create_pyramid_chart

st.set_page_config(page_title="Profil des Victimes", page_icon="👥", layout="wide")

# Configuration des couleurs
SEVERITY_CONFIG = {
    "domain": ["Léger", "Hospitalisé", "Tué"],
    "range": ["#2ca02c", "#ff7f0e", "#d62728"]
}

# Constantes pour les filtres
AGE_RANGE = (0, 100)
CURRENT_YEAR = 2024
AGE_GROUP_SIZE = 5


@st.cache_data
def load_data():
    """Charge et prépare les données des usagers."""
    df = pl.read_csv("data/usagers-2024.csv", separator=";").drop_nulls()
    
    # Calcul de l'âge et ajout des mappings
    df = (
        df
        .with_columns((CURRENT_YEAR - pl.col("an_nais")).alias("age"))
        .pipe(map_column_with_join, "grav", GRAV_MAP, "gravite", default="Inconnu")
        .pipe(map_column_with_join, "sexe", SEXE_MAP, "sexe_nom", default="Inconnu")
        .pipe(map_column_with_join, "catu", CATU_MAP, "categorie", default="Autre")
        .pipe(map_column_with_join, "trajet", TRAJET_MAP, "motif", default="Autre")
    )
    
    return df


def map_column_with_join(df: pl.DataFrame, col: str, mapping: Dict, 
                         new_col: str, default: str = None) -> pl.DataFrame:
    """Mappe une colonne en utilisant une jointure."""
    map_df = pl.DataFrame({
        col: list(mapping.keys()), 
        new_col: list(mapping.values())
    })
    df = df.join(map_df, on=col, how="left")
    
    if default is not None:
        df = df.with_columns(pl.col(new_col).fill_null(default))
    
    return df


def create_area_chart(data: pl.DataFrame, x: str, y: str, color: str,
                     color_config: Dict, height: int = 400, x_domain: Tuple = None) -> alt.Chart:
    """Crée un graphique en aires empilées."""
    chart = alt.Chart(data.to_pandas()).mark_area(opacity=0.7).encode(
        x=alt.X(f"{x}:Q", title=x.capitalize()),
        y=alt.Y(f"{y}:Q", title=y.replace("_", " ").title(), stack="zero"),
        color=alt.Color(f"{color}:N", 
                       legend=alt.Legend(title=color.capitalize()),
                       scale=alt.Scale(**color_config)),
        tooltip=[x, color, y]
    ).properties(height=height)
    
    if x_domain:
        chart = chart.encode(
            x=alt.X(f"{x}:Q", title=x.capitalize(), scale=alt.Scale(domain=list(x_domain)))
        )
    
    return chart


def create_grouped_bar_chart(data: pl.DataFrame, x: str, y: str, color: str,
                             height: int = 350) -> alt.Chart:
    """Crée un graphique en barres groupées."""
    return alt.Chart(data.to_pandas()).mark_bar().encode(
        x=alt.X(f"{x}:N", title=x.capitalize()),
        y=alt.Y(f"{y}:Q", title=y.capitalize()),
        color=alt.Color(f"{color}:N", legend=alt.Legend(title=color.replace("_", " ").title())),
        xOffset=f"{color}:N",
        tooltip=[color, x, y]
    ).properties(height=height)


def filter_victims(df: pl.DataFrame) -> pl.DataFrame:
    """Filtre pour ne garder que les victimes (blessés et tués)."""
    return df.filter(pl.col("grav").is_in(list(GRAV_MAP.keys())))


def analyze_victims_by_age(df: pl.DataFrame) -> pl.DataFrame:
    """Analyse les victimes par âge et gravité."""
    return (
        df
        .filter(pl.col("age").is_between(*AGE_RANGE))
        .group_by(["age", "gravite"])
        .len()
    )

def analyze_victims_by_sex(df: pl.DataFrame) -> pl.DataFrame:
    """Analyse les victimes par sexe et gravité."""
    return df.group_by(["sexe_nom", "gravite"]).len()


def analyze_deaths_by_category(df: pl.DataFrame) -> pl.DataFrame:
    """Analyse les décès par catégorie d'usager."""
    return (
        df
        .filter(pl.col("grav") == 2)  # Uniquement les tués
        .group_by("categorie")
        .len()
    )


def analyze_age_pyramid(df: pl.DataFrame) -> pl.DataFrame:
    """Crée les données pour la pyramide des âges."""
    return (
        df
        .filter(pl.col("age").is_between(*AGE_RANGE))
        .with_columns((pl.col("age") // AGE_GROUP_SIZE * AGE_GROUP_SIZE).alias("tranche_age"))
        .group_by(["tranche_age", "sexe_nom"])
        .len()
        .with_columns(
            pl.when(pl.col("sexe_nom") == "Homme")
            .then(-pl.col("len").cast(pl.Int32))
            .otherwise(pl.col("len").cast(pl.Int32))
            .alias("nombre_signed")
        )
        .sort("tranche_age")
    )


def analyze_travel_purpose(df: pl.DataFrame) -> pl.DataFrame:
    """Analyse les motifs de déplacement."""
    return (
        df
        .filter(pl.col("trajet") > 0)
        .group_by("motif")
        .len()
        .sort("len", descending=True)
    )


def main():
    """Fonction principale de l'application."""
    df_usagers = load_data()
    df_victimes = filter_victims(df_usagers)
    
    st.title("👥 Profil des Victimes")
    
    # Répartition par âge
    st.subheader("Répartition des victimes par âge", divider="violet")
    victimes_age = analyze_victims_by_age(df_victimes)
    st.altair_chart(
        create_area_chart(victimes_age, "age", "len", "gravite", 
                         SEVERITY_CONFIG, x_domain=AGE_RANGE),
        use_container_width=True
    )
    
    # Layout 2 colonnes
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Victimes par sexe et gravité", divider="violet")
        victimes_sexe = analyze_victims_by_sex(df_victimes)
        st.altair_chart(
            create_grouped_bar_chart(victimes_sexe, "gravite", "len", "sexe_nom"),
            use_container_width=True
        )
    
    with col2:
        st.subheader("Catégorie d'usagers tués", divider="violet")
        usagers_tues = analyze_deaths_by_category(df_usagers)
        st.altair_chart(
            create_pie_chart(usagers_tues, "len", "categorie"),
            use_container_width=True
        )
    
    # Pyramide des âges
    st.subheader("Pyramide des âges des victimes par sexe", divider="violet")
    pyramide_data = analyze_age_pyramid(df_victimes)
    st.altair_chart(
        create_pyramid_chart(pyramide_data, "nombre_signed", "tranche_age", "sexe_nom"),
        use_container_width=True
    )
    
    # Motifs de déplacement
    st.subheader("Motifs de déplacement des victimes", divider="violet")
    trajet_data = analyze_travel_purpose(df_victimes)
    st.altair_chart(
        create_horizontal_bar_chart(trajet_data, "len", "motif",color="#4C72B0"),
        use_container_width=True
    )


if __name__ == "__main__":
    main()